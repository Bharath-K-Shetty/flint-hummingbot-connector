"""Public order book and trades from Flint's MarketDataService (gRPC).

Observed stream semantics (recorded from mainnet, see NOTES.md):
* ``Subscribe`` with FEED_LEVEL_L2 sends one ``l2_snapshot`` per pair, then
  ``l2_update`` deltas.
* Delta levels carry the new absolute size; size "0" removes the level.
* ``metadata.update_id`` strictly increases per pair but is not contiguous, so
  gaps are not treated as data loss. A reconnect re-sends snapshots.
"""
import asyncio
import time
from typing import TYPE_CHECKING, Any, Dict, List, Optional

import grpc

from hummingbot.connector.exchange.flint.flint_grpc import FlintPublicClient, backoff_sleep
from hummingbot.connector.exchange.flint.proto import flint_api_pb2 as pb
from hummingbot.core.data_type.common import TradeType
from hummingbot.core.data_type.order_book_message import OrderBookMessage, OrderBookMessageType
from hummingbot.core.data_type.order_book_tracker_data_source import OrderBookTrackerDataSource

if TYPE_CHECKING:
    from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange


def _levels(levels) -> List[List[float]]:
    return [[float(lvl.price.value), float(lvl.size.value)] for lvl in levels]


def _seconds(ts: pb.Timestamp) -> float:
    return ts.micros / 1e6 if ts.micros else time.time()


class FlintAPIOrderBookDataSource(OrderBookTrackerDataSource):
    def __init__(self, trading_pairs: List[str], connector: "FlintExchange", client: FlintPublicClient):
        super().__init__(trading_pairs)
        self._connector = connector
        self._client = client
        self._resubscribe = asyncio.Event()
        self.last_status: Dict[str, str] = {}

    async def get_last_traded_prices(self, trading_pairs: List[str], domain: Optional[str] = None) -> Dict[str, float]:
        markets = await self._connector.refresh_markets()
        return {tp: float(markets.market(tp).last_price or 0) for tp in trading_pairs}

    # --- snapshots ---------------------------------------------------------

    async def _order_book_snapshot(self, trading_pair: str) -> OrderBookMessage:
        market = (await self._connector.ensure_markets()).market(trading_pair)
        snap = await self._client.get_l2_book(market.pair_proto)
        return self._book_message(OrderBookMessageType.SNAPSHOT, trading_pair, snap)

    @staticmethod
    def _book_message(kind: OrderBookMessageType, trading_pair: str, event) -> OrderBookMessage:
        return OrderBookMessage(kind, {
            "trading_pair": trading_pair,
            "update_id": event.metadata.update_id,
            "bids": _levels(event.bids),
            "asks": _levels(event.asks),
        }, timestamp=_seconds(event.metadata.ts))

    # --- streaming ---------------------------------------------------------

    async def listen_for_subscriptions(self):
        """Replaces the websocket loop of the base class with two gRPC streams
        (L2 book and public fills) and reconnects them with backoff."""
        attempt = 0
        while True:
            self._resubscribe.clear()
            pairs = list(self._trading_pairs)
            book_task = trade_task = None
            try:
                markets = await self._connector.ensure_markets()
                protos = {markets.market(tp).pair_proto.label: tp for tp in pairs}
                pair_protos = [markets.market(tp).pair_proto for tp in pairs]
                book_task = asyncio.ensure_future(self._pump_book(pair_protos, protos))
                trade_task = asyncio.ensure_future(self._pump_trades(pair_protos, protos))
                resub_task = asyncio.ensure_future(self._resubscribe.wait())
                done, _ = await asyncio.wait({book_task, trade_task, resub_task},
                                             return_when=asyncio.FIRST_COMPLETED)
                resub_task.cancel()
                for t in done:
                    if t is not resub_task and t.exception():
                        raise t.exception()
                attempt = 0
            except asyncio.CancelledError:
                raise
            except grpc.aio.AioRpcError as e:
                self.logger().warning(
                    f"Flint market data stream closed ({e.code().name}: {e.details()}); reconnecting.")
                await backoff_sleep(attempt)
                attempt += 1
            except Exception:
                self.logger().exception("Unexpected error in Flint market data stream; reconnecting.")
                await backoff_sleep(attempt)
                attempt += 1
            finally:
                for t in (book_task, trade_task):
                    if t is not None:
                        t.cancel()

    async def _pump_book(self, pair_protos: List[pb.Pair], label_to_pair: Dict[str, str]):
        async for event in self._client.subscribe_l2(pair_protos):
            kind = event.WhichOneof("kind")
            if kind == "status":
                self._on_status(event.status, label_to_pair)
                continue
            if kind not in ("l2_snapshot", "l2_update"):
                continue
            payload = getattr(event, kind)
            trading_pair = label_to_pair.get(payload.pair.label)
            if trading_pair is None:
                continue
            queue_key = self._snapshot_messages_queue_key if kind == "l2_snapshot" else self._diff_messages_queue_key
            self._message_queue[queue_key].put_nowait((trading_pair, payload))

    async def _pump_trades(self, pair_protos: List[pb.Pair], label_to_pair: Dict[str, str]):
        async for fill in self._client.subscribe_fills(pair_protos):
            trading_pair = label_to_pair.get(fill.pair.label)
            if trading_pair is not None:
                self._message_queue[self._trade_messages_queue_key].put_nowait((trading_pair, fill))

    def _on_status(self, status: pb.StatusEvent, label_to_pair: Dict[str, str]):
        state = pb.HealthState.Name(status.state)
        scope = label_to_pair.get(status.pair.label, "ALL") if status.HasField("pair") else "ALL"
        previous = self.last_status.get(scope)
        self.last_status[scope] = state
        if state != previous:
            log = self.logger().warning if state != "HEALTH_STATE_HEALTHY" else self.logger().info
            log(f"Flint market health for {scope}: {state} {status.reason}".strip())

    # --- parsing (called by the base class listeners) -----------------------

    async def _parse_order_book_snapshot_message(self, raw_message: Any, message_queue: asyncio.Queue):
        trading_pair, payload = raw_message
        message_queue.put_nowait(self._book_message(OrderBookMessageType.SNAPSHOT, trading_pair, payload))

    async def _parse_order_book_diff_message(self, raw_message: Any, message_queue: asyncio.Queue):
        trading_pair, payload = raw_message
        message_queue.put_nowait(self._book_message(OrderBookMessageType.DIFF, trading_pair, payload))

    async def _parse_trade_message(self, raw_message: Any, message_queue: asyncio.Queue):
        trading_pair, fill = raw_message
        trade_type = TradeType.BUY if fill.side == pb.SIDE_BUY else TradeType.SELL  # taker side
        ts = _seconds(fill.ts)
        message_queue.put_nowait(OrderBookMessage(OrderBookMessageType.TRADE, {
            "trading_pair": trading_pair,
            "trade_type": float(trade_type.value),
            "trade_id": f"{fill.signature}:{fill.price.value}:{fill.size.value}",
            "update_id": int(ts * 1e6),
            "price": fill.price.value,
            "amount": fill.size.value,
        }, timestamp=ts))

    # --- dynamic pairs -------------------------------------------------------

    async def subscribe_to_trading_pair(self, trading_pair: str) -> bool:
        self.add_trading_pair(trading_pair)
        self._resubscribe.set()
        return True

    async def unsubscribe_from_trading_pair(self, trading_pair: str) -> bool:
        self.remove_trading_pair(trading_pair)
        self._resubscribe.set()
        return True
