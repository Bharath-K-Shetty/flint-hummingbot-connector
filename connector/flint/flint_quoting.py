"""Turning Hummingbot order actions into Flint OrderList transactions.

Layers:

* ``OrderOp`` / ``OpResult``: one place or cancel, and what happened to it.
* ``QuotingBackend``: commits a list of ops for one market as one transaction.
  ``SdkQuotingBackend`` implements it with Flint's Python SDK, which builds and
  signs the Solana transaction. Tests use an in-memory backend.
* ``OpBatcher``: coalesces ops that arrive within a short window into one
  transaction per market, cancels first, under Flint's tx rate limits.

Outcome handling is deliberately conservative. A transaction whose fate is not
known (timeout, disconnect, lag after signing) is reported as UNKNOWN, never as
FAILED: the order may be live on-chain, and treating it as failed would leave
an untracked quote resting on the book.
"""
import asyncio
import enum
import inspect
import logging
from collections import defaultdict
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Any, Awaitable, Callable, Dict, List, Optional

from hummingbot.connector.exchange.flint import flint_constants as CONSTANTS
from hummingbot.core.api_throttler.async_throttler_base import AsyncThrottlerBase
from hummingbot.core.data_type.common import TradeType

logger = logging.getLogger(__name__)


class OpKind(enum.Enum):
    PLACE = "place"
    CANCEL = "cancel"


class Outcome(enum.Enum):
    LANDED = "landed"
    FAILED = "failed"     # definitely not applied on-chain
    UNKNOWN = "unknown"   # may or may not have been applied


@dataclass
class OrderOp:
    kind: OpKind
    market_label: str
    side: TradeType
    client_order_id: int
    price: Optional[Decimal] = None
    size: Optional[Decimal] = None
    post_only: bool = False
    expire_slot: Optional[int] = None


@dataclass
class OpResult:
    outcome: Outcome
    reason: str = ""
    signature: Optional[str] = None


class QuotingBackend:
    maker_id: int = 0

    async def start(self):
        pass

    async def stop(self):
        pass

    async def session_token(self) -> str:
        raise NotImplementedError

    async def current_slot(self) -> int:
        raise NotImplementedError

    async def commit(self, market_label: str, ops: List[OrderOp]) -> OpResult:
        """Commit all ops for one market in one transaction. Solana transactions
        are atomic, so a single result covers every op in the batch."""
        raise NotImplementedError

    async def cancel_all(self, market_label: str) -> OpResult:
        raise NotImplementedError


@dataclass
class _Pending:
    op: OrderOp
    future: asyncio.Future = field(default_factory=lambda: asyncio.get_event_loop().create_future())


class OpBatcher:
    def __init__(self, backend: QuotingBackend, throttler: AsyncThrottlerBase,
                 window: float = CONSTANTS.BATCH_WINDOW_SECONDS, max_ops: int = CONSTANTS.MAX_OPS_PER_TX):
        self._backend = backend
        self._throttler = throttler
        self._window = window
        self._max_ops = max_ops
        self._queues: Dict[str, List[_Pending]] = defaultdict(list)
        self._flushers: Dict[str, asyncio.Task] = {}
        # Flint rejects out-of-order sequence numbers, so one market's
        # transactions must never be in flight concurrently.
        self._market_locks: Dict[str, asyncio.Lock] = defaultdict(asyncio.Lock)
        self.batches_committed = 0

    async def submit(self, op: OrderOp) -> OpResult:
        pending = _Pending(op)
        self._queues[op.market_label].append(pending)
        flusher = self._flushers.get(op.market_label)
        if flusher is None or flusher.done():
            self._flushers[op.market_label] = asyncio.ensure_future(self._flush_loop(op.market_label))
        return await pending.future

    async def cancel_all(self, market_label: str) -> OpResult:
        async with self._market_locks[market_label]:
            async with self._throttler.execute_task(CONSTANTS.TX_LIMIT_ID):
                return await self._guarded(self._backend.cancel_all(market_label))

    async def stop(self):
        for task in self._flushers.values():
            task.cancel()
        for queue in self._queues.values():
            for p in queue:
                if not p.future.done():
                    p.future.set_result(OpResult(Outcome.FAILED, "connector stopped before submission"))
            queue.clear()

    async def _flush_loop(self, market_label: str):
        await asyncio.sleep(self._window)
        while self._queues[market_label]:
            queue = self._queues[market_label]
            # Cancels first: Flint applies cancels before placements within a
            # batch, and freeing slots first keeps a replace from overflowing.
            queue.sort(key=lambda p: p.op.kind is not OpKind.CANCEL)
            batch, self._queues[market_label] = queue[:self._max_ops], queue[self._max_ops:]
            await self._commit_batch(market_label, batch)

    async def _commit_batch(self, market_label: str, batch: List[_Pending]):
        async with self._market_locks[market_label]:
            async with self._throttler.execute_task(CONSTANTS.TX_LIMIT_ID):
                result = await self._guarded(self._backend.commit(market_label, [p.op for p in batch]))
            self.batches_committed += 1

        if result.outcome is Outcome.FAILED and len(batch) > 1:
            # Atomic transaction: one bad op (say, cancelling an order that has
            # since filled) reverts the whole batch. Retry each op alone once so
            # a single bad op cannot take down a whole tick of quotes.
            logger.warning(f"Flint batch of {len(batch)} ops on {market_label} reverted ({result.reason}); "
                           "retrying ops individually.")
            for p in batch:
                await self._commit_batch(market_label, [p])
            return

        for p in batch:
            if not p.future.done():
                p.future.set_result(result)

    async def _guarded(self, coro: Awaitable[OpResult]) -> OpResult:
        try:
            return await coro
        except asyncio.CancelledError:
            raise
        except Exception as e:  # backend bugs must not hang callers
            logger.exception("Flint quoting backend raised unexpectedly")
            return OpResult(Outcome.UNKNOWN, f"{type(e).__name__}: {e}")


async def _maybe_await(value):
    return await value if inspect.isawaitable(value) else value


class SdkQuotingBackend(QuotingBackend):
    """Quoting through Flint's Python SDK (`flint-api-client`, import `flint`).

    The SDK is distributed from Flint's private package index to onboarded
    makers, so it is imported lazily and only when trading is enabled. Calls
    follow the documented API at /sdks/python and /sdks/quoting; the places we
    could not confirm without SDK access are marked UNVERIFIED.
    """

    def __init__(self, keypair_path: str, maker_id: int, program_id: str, domain: str,
                 landed_timeout: float = CONSTANTS.LANDED_TIMEOUT_SECONDS):
        self.maker_id = int(maker_id)
        self._keypair_path = keypair_path
        self._program_id = program_id
        self._domain = domain
        self._landed_timeout = landed_timeout
        self._client = None
        self._core = None
        self._markets: Dict[str, Any] = {}
        self._errors: Dict[str, type] = {}
        self._submit_accepts_expiry: Optional[bool] = None

    async def start(self):
        try:
            import flint
            from solders.keypair import Keypair
        except ImportError as e:
            raise RuntimeError(
                "Flint's Python SDK is not installed. Install `flint-api-client[quic]` from Flint's maker "
                "package index (token in the dashboard's Developer tab), see README.md.") from e

        with open(self._keypair_path) as f:
            keypair = Keypair.from_json(f.read())

        kwargs: Dict[str, Any] = {"keypair": keypair, "maker_id": self.maker_id}
        if self._domain != CONSTANTS.DEFAULT_DOMAIN:
            endpoints_cls = getattr(flint, "Endpoints", None)
            if endpoints_cls is None:
                raise RuntimeError("This SDK version does not export flint.Endpoints; cannot target devnet.")
            kwargs["endpoints"] = endpoints_cls(
                public_url=f"https://{CONSTANTS.PUBLIC_GRPC_TARGET[self._domain].rsplit(':', 1)[0]}",
                auth_url=f"https://{CONSTANTS.AUTHED_GRPC_TARGET[self._domain].rsplit(':', 1)[0]}",
            )
        self._client = flint.Client(**kwargs)
        await self._client.authenticate()
        # Pin the program id from config rather than trusting the API's value,
        # as Flint's onboarding docs recommend.
        self._core = await self._client.start_quoting_core(program_id=self._program_id)
        await self._client.wait_ready()

        for name in ("OnChainFailure", "CommitTimeout", "CommitDisconnected", "CommitLagged", "StrategySwitch"):
            exc = getattr(flint, name, None)
            if exc is None:
                exc = getattr(getattr(flint, "errors", None), name, None)
            if isinstance(exc, type):
                self._errors[name] = exc

    async def stop(self):
        if self._client is not None:
            try:
                await _maybe_await(self._client.close())
            finally:
                self._client, self._core = None, None

    async def session_token(self) -> str:
        token = await _maybe_await(self._client.token())
        return getattr(token, "session_token", token)

    async def current_slot(self) -> int:
        cached = getattr(self._client, "cached_current_slot", None)
        slot = cached() if cached else None
        if not slot:
            slot = await _maybe_await(self._client.current_slot())
        return int(slot)

    def _market(self, label: str):
        if label not in self._markets:
            self._markets[label] = self._core.market(label)
        return self._markets[label]

    def _submit(self, order_list, op: OrderOp):
        side = CONSTANTS.SDK_BUY if op.side is TradeType.BUY else CONSTANTS.SDK_SELL
        method = order_list.submit_post_only if op.post_only else order_list.submit
        kwargs = dict(price=str(op.price), size=str(op.size), client_order_id=op.client_order_id)
        if op.expire_slot is not None:
            # UNVERIFIED: the docs say OrderList orders take an absolute
            # expire_slot but do not show the Python keyword. Pass it only if
            # the installed SDK's signature has it.
            if self._submit_accepts_expiry is None:
                try:
                    self._submit_accepts_expiry = "expire_slot" in inspect.signature(method).parameters
                except (TypeError, ValueError):
                    self._submit_accepts_expiry = False
                if not self._submit_accepts_expiry:
                    logger.warning("Installed Flint SDK does not accept expire_slot; orders will not auto-expire.")
            if self._submit_accepts_expiry:
                kwargs["expire_slot"] = op.expire_slot
        return method(side, **kwargs)

    async def commit(self, market_label: str, ops: List[OrderOp]) -> OpResult:
        try:
            builder = self._core.builder()
            order_list = builder.order_list(self._market(market_label))
            for op in ops:
                if op.kind is OpKind.CANCEL:
                    side = CONSTANTS.SDK_BUY if op.side is TradeType.BUY else CONSTANTS.SDK_SELL
                    order_list = order_list.cancel_by_id(side, op.client_order_id)
                else:
                    order_list = self._submit(order_list, op)
        except Exception as e:
            # Nothing was signed or sent yet.
            return OpResult(Outcome.FAILED, f"could not build transaction: {e}")
        return await self._commit_and_wait(builder)

    async def cancel_all(self, market_label: str) -> OpResult:
        try:
            builder = self._core.builder()
            builder.order_list(self._market(market_label)).cancel_all()
        except Exception as e:
            return OpResult(Outcome.FAILED, f"could not build transaction: {e}")
        return await self._commit_and_wait(builder)

    def _is(self, e: Exception, *names: str) -> bool:
        return any(isinstance(e, self._errors[n]) for n in names if n in self._errors)

    async def _commit_and_wait(self, builder) -> OpResult:
        try:
            receipt = await self._core.commit(builder)
        except Exception as e:
            if self._is(e, "OnChainFailure"):
                return OpResult(Outcome.FAILED, f"on-chain failure: {getattr(e, 'reason', e)}")
            if self._is(e, "StrategySwitch"):
                return OpResult(Outcome.FAILED, "market is quoted with a different Flint model "
                                                "(OracleOffset/Linear); disable it before using this connector")
            if self._is(e, "CommitTimeout", "CommitDisconnected", "CommitLagged"):
                return OpResult(Outcome.UNKNOWN, f"{type(e).__name__}")
            # The SDK retries only transactions the server never accepted, so
            # an error here may be either. Assume the worst.
            return OpResult(Outcome.UNKNOWN, f"{type(e).__name__}: {e}")

        signature = getattr(receipt, "signature", None)
        try:
            landed = await receipt.landed_within(self._landed_timeout)
            settled = await _maybe_await(receipt.settled()) if hasattr(receipt, "settled") else None
        except Exception as e:
            if self._is(e, "OnChainFailure"):
                return OpResult(Outcome.FAILED, f"on-chain failure: {getattr(e, 'reason', e)}", signature)
            return OpResult(Outcome.UNKNOWN, f"{type(e).__name__}: {e}", signature)
        finally:
            close = getattr(receipt, "close", None)
            if close is not None:
                await _maybe_await(close())

        failed = list(getattr(settled, "failed_intents", None) or [])
        if failed:
            landed_intents = list(getattr(settled, "landed_intents", None) or [])
            outcome = Outcome.UNKNOWN if landed_intents else Outcome.FAILED
            return OpResult(outcome, f"failed intents: {failed}", signature)
        if landed is False:
            return OpResult(Outcome.UNKNOWN, "not landed within timeout", signature)
        return OpResult(Outcome.LANDED, "", signature)


TokenProvider = Callable[[], Awaitable[str]]
