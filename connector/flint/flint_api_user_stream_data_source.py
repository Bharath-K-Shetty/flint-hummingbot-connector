"""Private maker events from Flint's MakerService (gRPC, bearer session).

Two server streams feed the connector's user event queue:
* ``SubscribeFills``  -> {"type": "fill", "event": MakerFillEvent}
* ``SubscribeBalance`` -> {"type": "balance", "event": MakerBalanceEvent}
"""
import asyncio
import time
from typing import TYPE_CHECKING, Optional

import grpc

from hummingbot.connector.exchange.flint.flint_grpc import FlintMakerReadClient, backoff_sleep
from hummingbot.core.data_type.user_stream_tracker_data_source import UserStreamTrackerDataSource

if TYPE_CHECKING:
    from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange


class FlintAPIUserStreamDataSource(UserStreamTrackerDataSource):
    def __init__(self, connector: "FlintExchange", client: FlintMakerReadClient):
        super().__init__()
        self._connector = connector
        self._client = client
        self._last_recv_time: float = 0

    @property
    def last_recv_time(self) -> float:
        return self._last_recv_time

    async def listen_for_user_stream(self, output: asyncio.Queue):
        attempt = 0
        while True:
            tasks = []
            try:
                await self._connector.ensure_trading_ready()
                tasks = [
                    asyncio.ensure_future(self._pump("fill", self._client.subscribe_fills, output)),
                    asyncio.ensure_future(self._pump("balance", self._client.subscribe_balances, output)),
                ]
                # Streams are quiet when nothing trades; mark the connection as
                # live once both are open so the connector reports ready.
                self._last_recv_time = time.time()
                done, _ = await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
                for t in done:
                    if t.exception():
                        raise t.exception()
                attempt = 0
            except asyncio.CancelledError:
                raise
            except grpc.aio.AioRpcError as e:
                if e.code() == grpc.StatusCode.UNAUTHENTICATED:
                    self.logger().warning("Flint session rejected on maker stream; re-authenticating.")
                    await self._connector.reauthenticate()
                else:
                    self.logger().warning(f"Flint maker stream closed ({e.code().name}: {e.details()}); reconnecting.")
                await backoff_sleep(attempt)
                attempt += 1
            except Exception:
                self.logger().exception("Unexpected error in Flint maker stream; reconnecting.")
                await backoff_sleep(attempt)
                attempt += 1
            finally:
                for t in tasks:
                    t.cancel()
                # Anything may have happened while disconnected: reconcile
                # fills and balances from the unary endpoints before trusting
                # the stream again.
                self._connector.schedule_reconciliation()

    async def _pump(self, kind: str, opener, output: Optional[asyncio.Queue]):
        stream = await opener()
        async for event in stream:
            self._last_recv_time = time.time()
            output.put_nowait({"type": kind, "event": event})
