"""A simulated Flint maker account, for running the real connector end to end
without Flint credentials.

Everything in the connector runs for real: order ids, the op batcher, cancel
ordering, fill attribution through decoded transactions, balance streams,
expiry. Only two things are replaced:

* SimQuotingBackend stands in for Flint's SDK. It applies OrderList
  transactions the way the docs describe (atomic, strictly increasing
  client_order_id, cancelling an unknown id reverts the whole transaction).
* SimMakerService stands in for MakerService. It streams fills and balances
  and answers GetDecodedTransaction for the fills it produced.

Fills are decided from Flint's *live* public data: a resting bid fills when a
real taker sells at or below it, or when Flint's best ask moves through it
(and asks the other way round). Each fill is all of the order's remaining
size, or the taker's size if that is smaller.

Flint's mainnet taker flow is thin (7 public trades across all markets in a
150 s sample on 2026-11-27), so real-flow fills are rare. FillEngine can
optionally add a *synthetic* taker every N seconds that trades against one of
the resting orders; such fills are labelled as synthetic everywhere.
"""
import asyncio
import itertools
import random
import secrets
import time
from collections import Counter
from dataclasses import dataclass, field
from decimal import Decimal
from typing import Dict, List, Optional

from hummingbot.connector.exchange.flint.flint_quoting import OpKind, OpResult, OrderOp, Outcome, QuotingBackend
from hummingbot.connector.exchange.flint.proto import flint_api_pb2 as pb
from hummingbot.core.data_type.common import TradeType

SLOT_SECONDS = 0.4


@dataclass
class TxRecord:
    number: int
    ts: float
    market: str
    ops: List[OrderOp]
    outcome: Outcome
    reason: str = ""
    signature: str = ""


@dataclass
class FillRecord:
    ts: float
    market: str
    side: TradeType
    price: Decimal
    size: Decimal
    client_order_id: int
    signature: str
    cause: str


@dataclass
class _Resting:
    op: OrderOp
    remaining: Decimal


@dataclass
class SimState:
    maker_id: int = 4242
    balances: Dict[str, Decimal] = field(default_factory=dict)
    spot_ids: Dict[str, int] = field(default_factory=dict)
    resting: Dict[int, _Resting] = field(default_factory=dict)
    last_client_order_id: int = 0
    transactions: List[TxRecord] = field(default_factory=list)
    fills: List[FillRecord] = field(default_factory=list)
    decoded: Dict[str, List[pb.DecodedEvent]] = field(default_factory=dict)
    fill_events: List[pb.MakerFillEvent] = field(default_factory=list)
    stats: Counter = field(default_factory=Counter)


def _signature() -> str:
    return secrets.token_hex(32)


class SimQuotingBackend(QuotingBackend):
    def __init__(self, state: SimState):
        self.state = state
        self.maker_id = state.maker_id
        self._t0 = time.time()
        self._numbers = itertools.count(1)

    async def session_token(self) -> str:
        return "sim-session"

    async def current_slot(self) -> int:
        return 300_000_000 + int((time.time() - self._t0) / SLOT_SECONDS)

    def _record(self, market, ops, result: OpResult) -> OpResult:
        self.state.transactions.append(TxRecord(next(self._numbers), time.time(), market, list(ops),
                                                result.outcome, result.reason, result.signature or ""))
        self.state.stats["tx"] += 1
        self.state.stats["ops"] += len(ops)
        return result

    async def commit(self, market_label: str, ops: List[OrderOp]) -> OpResult:
        await asyncio.sleep(0.05)  # transaction latency
        st = self.state
        last_id = st.last_client_order_id
        for op in ops:
            if op.kind is OpKind.CANCEL and op.client_order_id not in st.resting:
                return self._record(market_label, ops, OpResult(Outcome.FAILED, "order not found (tx reverted)"))
            if op.kind is OpKind.PLACE:
                if op.client_order_id <= last_id:
                    return self._record(market_label, ops, OpResult(Outcome.FAILED, "OrderSequenceNotMonotonic"))
                last_id = op.client_order_id
        for op in ops:
            if op.kind is OpKind.CANCEL:
                st.resting.pop(op.client_order_id)
            else:
                st.resting[op.client_order_id] = _Resting(op, Decimal(op.size))
                st.last_client_order_id = op.client_order_id
        return self._record(market_label, ops, OpResult(Outcome.LANDED, signature=_signature()))

    async def cancel_all(self, market_label: str) -> OpResult:
        await asyncio.sleep(0.05)
        for oid in [k for k, r in self.state.resting.items() if r.op.market_label == market_label]:
            self.state.resting.pop(oid)
        return self._record(market_label, [], OpResult(Outcome.LANDED, signature=_signature()))


class SimMakerService:
    """Implements the FlintMakerReadClient surface the connector uses."""

    def __init__(self, state: SimState):
        self.state = state
        self._fill_queues: List[asyncio.Queue] = []
        self._balance_queues: List[asyncio.Queue] = []

    def _balance_event(self, asset: str) -> pb.MakerBalanceEvent:
        ev = pb.MakerBalanceEvent(maker_id=pb.MakerId(id=self.state.maker_id),
                                  spot_id=pb.SpotId(id=self.state.spot_ids[asset]),
                                  balance=pb.Decimal(value=str(self.state.balances[asset])))
        ev.soft_max_balance.value = "10000000"
        return ev

    async def get_balances(self):
        return [self._balance_event(a) for a in self.state.balances]

    async def get_fills(self, pairs, start_micros, limit=1000):
        return [f for f in self.state.fill_events if f.ts.micros >= start_micros][-limit:]

    async def decode_transaction(self, signature: str):
        return pb.GetDecodedTransactionResponse(signature=signature, events=self.state.decoded.get(signature, []))

    async def _stream(self, queues: List[asyncio.Queue]):
        q: asyncio.Queue = asyncio.Queue()
        queues.append(q)
        try:
            while True:
                yield await q.get()
        finally:
            queues.remove(q)

    async def subscribe_fills(self):
        return self._stream(self._fill_queues)

    async def subscribe_balances(self):
        return self._stream(self._balance_queues)

    def publish_fill(self, fill: pb.MakerFillEvent, assets: List[str]):
        for q in self._fill_queues:
            q.put_nowait(fill)
        for asset in assets:
            for q in self._balance_queues:
                q.put_nowait(self._balance_event(asset))


class FillEngine:
    """Fills resting simulated orders from Flint's live book and trades."""

    def __init__(self, state: SimState, service: SimMakerService, exchange, trading_pair: str,
                 synthetic_taker_every: float = 0.0):
        self.synthetic_taker_every = synthetic_taker_every
        self._next_synthetic = time.time() + synthetic_taker_every
        self.state = state
        self.service = service
        self.exchange = exchange
        self.trading_pair = trading_pair
        self.base, self.quote = trading_pair.split("-")
        self._pending_taker: List[tuple] = []

    def on_public_trade(self, ev):
        self._pending_taker.append((ev.type, Decimal(str(ev.price)), Decimal(str(ev.amount))))

    def step(self):
        book = self.exchange.order_books.get(self.trading_pair)
        if book is None:
            return
        best_bid = next(iter(book.bid_entries()), None)
        best_ask = next(iter(book.ask_entries()), None)
        takers, self._pending_taker = self._pending_taker, []
        if self.synthetic_taker_every and time.time() >= self._next_synthetic and self.state.resting:
            self._next_synthetic = time.time() + self.synthetic_taker_every
            oid, r = random.choice(list(self.state.resting.items()))
            size = (r.remaining * Decimal(random.choice(["0.4", "0.6", "1"]))).quantize(Decimal("1"))
            if size > 0:
                self._fill(oid, r, min(size, r.remaining), "synthetic taker (--synthetic-taker)")
        for oid, r in list(self.state.resting.items()):
            op = r.op
            price = Decimal(op.price)
            fill_size: Optional[Decimal] = None
            cause = ""
            for taker_side, t_price, t_size in takers:
                if op.side is TradeType.BUY and taker_side is TradeType.SELL and t_price <= price:
                    fill_size, cause = min(r.remaining, t_size), "real taker sold through your bid"
                if op.side is TradeType.SELL and taker_side is TradeType.BUY and t_price >= price:
                    fill_size, cause = min(r.remaining, t_size), "real taker bought through your ask"
            if fill_size is None:
                if op.side is TradeType.BUY and best_ask is not None and Decimal(str(best_ask.price)) <= price:
                    fill_size, cause = r.remaining, "Flint's best ask moved through your bid"
                if op.side is TradeType.SELL and best_bid is not None and Decimal(str(best_bid.price)) >= price:
                    fill_size, cause = r.remaining, "Flint's best bid moved through your ask"
            if fill_size:
                self._fill(oid, r, fill_size, cause)

    def _fill(self, oid: int, r: _Resting, size: Decimal, cause: str):
        st, op = self.state, r.op
        price = Decimal(op.price)
        signature = _signature()
        r.remaining -= size
        if r.remaining <= 0:
            st.resting.pop(oid, None)
        sign = 1 if op.side is TradeType.BUY else -1
        st.balances[self.base] += sign * size
        st.balances[self.quote] -= sign * size * price
        side = pb.SIDE_BUY if op.side is TradeType.BUY else pb.SIDE_SELL
        b, q = op.market_label.split("/")
        fill = pb.MakerFillEvent(
            pair=pb.Pair(base_id=st.spot_ids[self.base], base=b, quote_id=st.spot_ids[self.quote], quote=q,
                         label=op.market_label),
            maker_id=pb.MakerId(id=st.maker_id), side=side, price=pb.Decimal(value=str(price)),
            size=pb.Decimal(value=str(size)), slot=0, ts=pb.Timestamp(micros=int(time.time() * 1e6)),
            signature=signature)
        st.decoded[signature] = [pb.DecodedEvent(
            kind=pb.DECODED_EVENT_KIND_MATCH, maker_id=pb.MakerId(id=st.maker_id), side=side,
            price=pb.Decimal(value=str(price)), size=pb.Decimal(value=str(size)), order_id=str(oid))]
        st.fill_events.append(fill)
        st.fills.append(FillRecord(time.time(), op.market_label, op.side, price, size, oid, signature, cause))
        self.service.publish_fill(fill, [self.base, self.quote])
