"""Thin async gRPC clients for Flint's public and authed listeners.

Only the unary/streaming calls the connector needs are wrapped. Every unary
call goes through the Hummingbot throttler so Flint's documented 50 req/s
budget is respected, and streams are exposed as async iterators that the data
sources wrap in reconnect loops.
"""
import asyncio
import os
from typing import AsyncIterator, Awaitable, Callable, List, Optional, Sequence

# gRPC's bundled c-ares resolver intermittently failed to resolve Flint's hosts
# on macOS ("Could not contact DNS servers") while the OS resolver worked.
# Prefer the OS resolver unless the operator chose otherwise. Read by gRPC
# when it first resolves, so it must be set before any channel is created.
os.environ.setdefault("GRPC_DNS_RESOLVER", "native")

import grpc  # noqa: E402

from hummingbot.connector.exchange.flint import flint_constants as CONSTANTS  # noqa: E402
from hummingbot.connector.exchange.flint.proto import flint_api_pb2 as pb, flint_api_pb2_grpc as rpc  # noqa: E402
from hummingbot.core.api_throttler.async_throttler_base import AsyncThrottlerBase  # noqa: E402

# Status codes Flint documents as retryable (docs: /overview/errors).
RETRYABLE_CODES = {grpc.StatusCode.UNAVAILABLE, grpc.StatusCode.RESOURCE_EXHAUSTED, grpc.StatusCode.INTERNAL}

_KEEPALIVE_OPTIONS = [
    ("grpc.keepalive_time_ms", 20_000),
    ("grpc.keepalive_timeout_ms", 10_000),
    ("grpc.keepalive_permit_without_calls", 1),
    ("grpc.max_receive_message_length", 32 * 1024 * 1024),
]


def make_channel(target: str) -> grpc.aio.Channel:
    return grpc.aio.secure_channel(target, grpc.ssl_channel_credentials(), options=_KEEPALIVE_OPTIONS)


class FlintPublicClient:
    def __init__(self, target: str, throttler: AsyncThrottlerBase):
        self._target = target
        self._throttler = throttler
        self._channel: Optional[grpc.aio.Channel] = None
        self._stub: Optional[rpc.MarketDataServiceStub] = None

    @property
    def market_data(self) -> rpc.MarketDataServiceStub:
        if self._stub is None:
            self._channel = make_channel(self._target)
            self._stub = rpc.MarketDataServiceStub(self._channel)
        return self._stub

    async def close(self):
        if self._channel is not None:
            await self._channel.close()
        self._channel, self._stub = None, None

    async def list_pairs(self) -> List[pb.ListedPair]:
        async with self._throttler.execute_task(CONSTANTS.UNARY_LIMIT_ID):
            resp = await self.market_data.ListPairs(pb.ListPairsRequest(), timeout=15)
        return list(resp.pairs)

    async def get_l2_book(self, pair: pb.Pair) -> pb.L2SnapshotEvent:
        async with self._throttler.execute_task(CONSTANTS.UNARY_LIMIT_ID):
            resp = await self.market_data.GetBook(
                pb.GetBookRequest(pair=pair, level=pb.FEED_LEVEL_L2), timeout=15)
        return resp.l2

    def subscribe_l2(self, pairs: Sequence[pb.Pair]) -> AsyncIterator[pb.MarketDataEvent]:
        request = pb.SubscribeRequest(pairs=[
            pb.PairSubscription(pair=p, level=pb.FEED_LEVEL_L2, snapshot_only=False) for p in pairs
        ])
        return self.market_data.Subscribe(request)

    def subscribe_fills(self, pairs: Sequence[pb.Pair]) -> AsyncIterator[pb.FillEvent]:
        return self.market_data.SubscribeFills(pb.SubscribeFillsRequest(pairs=list(pairs)))


class FlintMakerReadClient:
    """MakerService calls over the authed listener.

    Quoting itself goes through Flint's SDK (it builds and signs the Solana
    transactions). Everything read-only is plain gRPC against the published
    proto, so it does not depend on SDK internals.
    """

    def __init__(self, target: str, throttler: AsyncThrottlerBase,
                 token_provider: Callable[[], Awaitable[str]]):
        self._target = target
        self._throttler = throttler
        self._token_provider = token_provider
        self._channel: Optional[grpc.aio.Channel] = None
        self._stub: Optional[rpc.MakerServiceStub] = None

    @property
    def maker(self) -> rpc.MakerServiceStub:
        if self._stub is None:
            self._channel = make_channel(self._target)
            self._stub = rpc.MakerServiceStub(self._channel)
        return self._stub

    async def close(self):
        if self._channel is not None:
            await self._channel.close()
        self._channel, self._stub = None, None

    async def _metadata(self):
        return (("authorization", f"Bearer {await self._token_provider()}"),)

    async def get_balances(self) -> List[pb.MakerBalanceEvent]:
        async with self._throttler.execute_task(CONSTANTS.UNARY_LIMIT_ID):
            resp = await self.maker.GetBalance(pb.GetBalanceRequest(), metadata=await self._metadata(), timeout=15)
        return list(resp.balances)

    async def get_fills(self, pairs: Sequence[pb.Pair], start_micros: int,
                        limit: int = 1000) -> List[pb.MakerFillEvent]:
        req = pb.GetMakerFillsRequest(pairs=list(pairs), start=pb.Timestamp(micros=start_micros), limit=limit)
        async with self._throttler.execute_task(CONSTANTS.UNARY_LIMIT_ID):
            resp = await self.maker.GetFills(req, metadata=await self._metadata(), timeout=15)
        return list(resp.fills)

    async def decode_transaction(self, signature: str) -> pb.GetDecodedTransactionResponse:
        async with self._throttler.execute_task(CONSTANTS.UNARY_LIMIT_ID):
            return await self.maker.GetDecodedTransaction(
                pb.GetDecodedTransactionRequest(signature=signature), metadata=await self._metadata(), timeout=15)

    async def subscribe_fills(self) -> AsyncIterator[pb.MakerFillEvent]:
        return self.maker.SubscribeFills(pb.SubscribeMakerFillsRequest(), metadata=await self._metadata())

    async def subscribe_balances(self) -> AsyncIterator[pb.MakerBalanceEvent]:
        return self.maker.SubscribeBalance(pb.SubscribeBalanceRequest(), metadata=await self._metadata())


async def backoff_sleep(attempt: int):
    delay = min(CONSTANTS.STREAM_RECONNECT_MAX_SECONDS, CONSTANTS.STREAM_RECONNECT_MIN_SECONDS * (2 ** attempt))
    await asyncio.sleep(delay)
