"""Hummingbot spot connector for Flint (https://flint.trade), a Solana DEX that
merges private makers' quotes into a virtual order book.

How Hummingbot concepts map onto Flint:

* Hummingbot limit orders -> Flint's OrderList quoting model (submit /
  cancel_by_id). The other two Flint models (OracleOffset, LinearDistribution)
  have no per-order identity, so they do not fit Hummingbot's order tracker.
* LIMIT_MAKER -> post_only. Flint's post-only is *not* checked at submission;
  a crossing post-only quote is cancelled later by the permissionless
  CrossOrCancelMaker instruction. See NOTES.md.
* Order ids -> Flint client_order_id (u64, strictly increasing per maker).
* Fills -> MakerService.SubscribeFills, attributed to orders through
  GetDecodedTransaction (see flint_fill_attribution.py).
* Balances -> MakerService.SubscribeBalance / GetBalance. Flint does not lock
  funds for resting quotes (budgets are checked at swap time), so available
  balance is computed locally from open orders.
"""
import asyncio
import time
from collections import Counter, OrderedDict
from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

import grpc
from bidict import bidict

from hummingbot.connector.constants import s_decimal_NaN
from hummingbot.connector.exchange.flint import flint_constants as CONSTANTS
from hummingbot.connector.exchange.flint.flint_api_order_book_data_source import FlintAPIOrderBookDataSource
from hummingbot.connector.exchange.flint.flint_api_user_stream_data_source import FlintAPIUserStreamDataSource
from hummingbot.connector.exchange.flint.flint_fill_attribution import (
    DecodedMakerEvent,
    OpenOrderView,
    attribute_fill,
)
from hummingbot.connector.exchange.flint.flint_grpc import FlintMakerReadClient, FlintPublicClient
from hummingbot.connector.exchange.flint.flint_markets import MarketCatalog, parse_markets, to_decimal
from hummingbot.connector.exchange.flint.flint_order_ids import MonotonicOrderIdGenerator
from hummingbot.connector.exchange.flint.flint_quoting import (
    OpBatcher,
    OpKind,
    OrderOp,
    Outcome,
    QuotingBackend,
    SdkQuotingBackend,
)
from hummingbot.connector.exchange.flint.proto import flint_api_pb2 as pb
from hummingbot.connector.exchange_py_base import ExchangePyBase
from hummingbot.connector.trading_rule import TradingRule
from hummingbot.core.data_type.common import OrderType, TradeType
from hummingbot.core.data_type.in_flight_order import InFlightOrder, OrderState, OrderUpdate, TradeUpdate
from hummingbot.core.data_type.order_book_tracker_data_source import OrderBookTrackerDataSource
from hummingbot.core.data_type.trade_fee import TradeFeeBase
from hummingbot.core.data_type.user_stream_tracker_data_source import UserStreamTrackerDataSource
from hummingbot.core.network_iterator import NetworkStatus
from hummingbot.core.utils.async_utils import safe_ensure_future
from hummingbot.core.web_assistant.web_assistants_factory import WebAssistantsFactory


class FlintExchange(ExchangePyBase):
    SHORT_POLL_INTERVAL = 5.0
    LONG_POLL_INTERVAL = 60.0
    MARKETS_TTL_SECONDS = 60.0
    SEEN_FILLS_CAPACITY = 10_000

    web_utils = None

    def __init__(
        self,
        flint_quoter_keypair_path: Optional[str] = None,
        flint_maker_id: Optional[str] = None,
        flint_program_id: Optional[str] = None,
        balance_asset_limit: Optional[Dict[str, Dict[str, Decimal]]] = None,
        rate_limits_share_pct: Decimal = Decimal("100"),
        trading_pairs: Optional[List[str]] = None,
        trading_required: bool = True,
        domain: str = CONSTANTS.DEFAULT_DOMAIN,
        quoting_backend: Optional[QuotingBackend] = None,
        public_client: Optional[FlintPublicClient] = None,
        maker_client: Optional[FlintMakerReadClient] = None,
        order_ttl_slots: int = CONSTANTS.DEFAULT_ORDER_TTL_SLOTS,
        cancel_all_on_start: bool = True,
    ):
        self._domain = domain
        self._trading_pairs = trading_pairs or []
        self._trading_required = trading_required
        self._order_ttl_slots = order_ttl_slots
        self._cancel_all_on_start = cancel_all_on_start

        if quoting_backend is None and trading_required:
            quoting_backend = SdkQuotingBackend(
                keypair_path=flint_quoter_keypair_path,
                maker_id=int(flint_maker_id),
                program_id=flint_program_id,
                domain=domain,
            )
        self._backend = quoting_backend
        self._injected_public_client = public_client
        self._injected_maker_client = maker_client

        self._catalog = MarketCatalog()
        self._catalog_time = 0.0
        self._catalog_lock = asyncio.Lock()
        self._trading_ready = False
        self._trading_ready_lock = asyncio.Lock()
        self._order_ids = MonotonicOrderIdGenerator()
        self._expire_slots: Dict[str, int] = {}
        self._seen_fills: "OrderedDict[str, None]" = OrderedDict()
        self._unattributed_fills: List[pb.MakerFillEvent] = []
        # Counters for operators: how fills were matched, and how many
        # transactions ended with an unknown outcome.
        self.fill_attribution_counts: Counter = Counter()
        self.unknown_outcome_count = 0
        self.expired_order_count = 0
        self._total_balances: Dict[str, Decimal] = {}
        self._soft_max_warned: set = set()
        self._reconcile_requested = True
        self._last_fill_sync_micros = int(time.time() * 1e6)

        super().__init__(balance_asset_limit, rate_limits_share_pct)

        self._batcher = OpBatcher(self._backend, self._throttler) if self._backend else None

    # ------------------------------------------------------------------ props

    @property
    def name(self) -> str:
        return self._domain

    @property
    def authenticator(self):
        return None  # gRPC auth is a bearer session token, see FlintMakerReadClient

    @property
    def rate_limits_rules(self):
        return CONSTANTS.RATE_LIMITS

    @property
    def domain(self) -> str:
        return self._domain

    @property
    def client_order_id_max_length(self) -> int:
        return 20  # decimal digits of a u64

    @property
    def client_order_id_prefix(self) -> str:
        return ""

    @property
    def trading_rules_request_path(self) -> str:
        return ""

    @property
    def trading_pairs_request_path(self) -> str:
        return ""

    @property
    def check_network_request_path(self) -> str:
        return ""

    @property
    def trading_pairs(self) -> List[str]:
        return self._trading_pairs

    @property
    def is_cancel_request_in_exchange_synchronous(self) -> bool:
        # A cancel is confirmed once its transaction lands.
        return True

    @property
    def is_trading_required(self) -> bool:
        return self._trading_required

    @property
    def unattributed_fills(self) -> List[pb.MakerFillEvent]:
        return list(self._unattributed_fills)

    def supported_order_types(self) -> List[OrderType]:
        return [OrderType.LIMIT, OrderType.LIMIT_MAKER]

    # ---------------------------------------------------------- clients/setup

    @property
    def public_client(self) -> FlintPublicClient:
        if self._injected_public_client is None:
            self._injected_public_client = FlintPublicClient(
                CONSTANTS.PUBLIC_GRPC_TARGET[self._domain], self._throttler)
        return self._injected_public_client

    @property
    def maker_client(self) -> FlintMakerReadClient:
        if self._injected_maker_client is None:
            self._injected_maker_client = FlintMakerReadClient(
                CONSTANTS.AUTHED_GRPC_TARGET[self._domain], self._throttler, self._session_token)
        return self._injected_maker_client

    async def _session_token(self) -> str:
        if self._backend is None:
            raise RuntimeError("Flint maker endpoints need trading credentials (connector is read-only).")
        return await self._backend.session_token()

    def _create_web_assistants_factory(self) -> WebAssistantsFactory:
        # Unused: Flint is gRPC. Base class still expects a factory.
        return WebAssistantsFactory(throttler=self._throttler)

    def _create_order_book_data_source(self) -> OrderBookTrackerDataSource:
        return FlintAPIOrderBookDataSource(trading_pairs=self._trading_pairs, connector=self, client=self.public_client)

    def _create_user_stream_data_source(self) -> UserStreamTrackerDataSource:
        return FlintAPIUserStreamDataSource(connector=self, client=self.maker_client)

    async def ensure_markets(self) -> MarketCatalog:
        if len(self._catalog) == 0 or time.time() - self._catalog_time > self.MARKETS_TTL_SECONDS:
            await self.refresh_markets()
        return self._catalog

    async def refresh_markets(self) -> MarketCatalog:
        async with self._catalog_lock:
            self._catalog.replace(parse_markets(await self.public_client.list_pairs()))
            self._catalog_time = time.time()
        return self._catalog

    async def ensure_trading_ready(self):
        """Start the SDK session once, then clean up anything a previous run
        left resting. Flint orders that expire stop matching but keep their
        slot until cancelled, so a restart begins with cancel_all per market."""
        if self._trading_ready:
            return
        async with self._trading_ready_lock:
            if self._trading_ready:
                return
            await self._backend.start()
            catalog = await self.ensure_markets()
            if self._cancel_all_on_start:
                for tp in self._trading_pairs:
                    market = catalog.market(tp)
                    if not market.is_quoteable:
                        continue
                    result = await self._batcher.cancel_all(market.label)
                    if result.outcome is not Outcome.LANDED:
                        self.logger().warning(
                            f"Startup cancel_all on {market.label} did not confirm ({result.outcome.value}: "
                            f"{result.reason}); stale orders from a previous run may still rest on Flint.")
            self._trading_ready = True

    async def reauthenticate(self):
        reauth = getattr(self._backend, "reauthenticate", None)
        if reauth is not None:
            await reauth()

    def schedule_reconciliation(self):
        self._reconcile_requested = True

    async def start_network(self):
        if self.is_trading_required:
            await self.ensure_trading_ready()
        await super().start_network()

    async def stop_network(self):
        await super().stop_network()
        if self._batcher is not None:
            await self._batcher.stop()

    async def check_network(self) -> NetworkStatus:
        try:
            await self.public_client.list_pairs()
        except asyncio.CancelledError:
            raise
        except Exception:
            return NetworkStatus.NOT_CONNECTED
        return NetworkStatus.CONNECTED

    async def _update_time_synchronizer(self, pass_on_non_cancelled_error: bool = False):
        return  # orders are sequenced by slot and client_order_id, not wall-clock signatures

    # ----------------------------------------------------- rules and symbols

    async def _make_trading_rules_request(self) -> Any:
        return await self.refresh_markets()

    async def _make_trading_pairs_request(self) -> Any:
        return await self.ensure_markets()

    async def _format_trading_rules(self, exchange_info_dict: Any) -> List[TradingRule]:
        catalog: MarketCatalog = exchange_info_dict
        return [m.trading_rule() for m in catalog.by_pair.values()]

    def _initialize_trading_pair_symbols_from_exchange_info(self, exchange_info: Any):
        catalog: MarketCatalog = exchange_info
        mapping = bidict()
        for market in catalog.by_pair.values():
            if market.trading_pair not in mapping.inverse:
                mapping[market.label] = market.trading_pair
        self._set_trading_pair_symbol_map(mapping)

    async def _update_trading_fees(self):
        await self.ensure_markets()  # taker fees come with ListPairs

    def _get_fee(self, base_currency: str, quote_currency: str, order_type: OrderType, order_side: TradeType,
                 amount: Decimal, price: Decimal = s_decimal_NaN, is_maker: Optional[bool] = None) -> TradeFeeBase:
        is_maker = is_maker if is_maker is not None else order_type in (OrderType.LIMIT, OrderType.LIMIT_MAKER)
        percent = Decimal("0")
        if not is_maker:
            market = self._catalog.by_pair.get(f"{base_currency}-{quote_currency}")
            percent = market.taker_fee if market else self.trade_fee_schema().taker_percent_fee_decimal
        return TradeFeeBase.new_spot_fee(fee_schema=self.trade_fee_schema(), trade_type=order_side,
                                         percent=percent, percent_token=quote_currency)

    def _is_request_exception_related_to_time_synchronizer(self, request_exception: Exception) -> bool:
        return False

    def _is_order_not_found_during_status_update_error(self, status_update_exception: Exception) -> bool:
        return CONSTANTS.ORDER_NOT_FOUND_MESSAGE in str(status_update_exception)

    def _is_order_not_found_during_cancelation_error(self, cancelation_exception: Exception) -> bool:
        return CONSTANTS.ORDER_NOT_FOUND_MESSAGE in str(cancelation_exception)

    # ------------------------------------------------------------- ordering

    def buy(self, trading_pair: str, amount: Decimal, order_type=OrderType.LIMIT,
            price: Decimal = s_decimal_NaN, **kwargs) -> str:
        order_id = str(self._order_ids.next_id())
        safe_ensure_future(
            self._create_order(TradeType.BUY, order_id, trading_pair, amount, order_type, price, **kwargs))
        return order_id

    def sell(self, trading_pair: str, amount: Decimal, order_type=OrderType.LIMIT,
             price: Decimal = s_decimal_NaN, **kwargs) -> str:
        order_id = str(self._order_ids.next_id())
        safe_ensure_future(
            self._create_order(TradeType.SELL, order_id, trading_pair, amount, order_type, price, **kwargs))
        return order_id

    async def _place_order(self, order_id: str, trading_pair: str, amount: Decimal, trade_type: TradeType,
                           order_type: OrderType, price: Decimal, **kwargs) -> Tuple[str, float]:
        market = (await self.ensure_markets()).market(trading_pair)
        if not market.is_quoteable:
            raise ValueError(f"{trading_pair} is a cross pair on Flint (a join of two USDC books); "
                             "makers can only quote */USDC markets.")
        expire_slot = await self._backend.current_slot() + self._order_ttl_slots
        op = OrderOp(OpKind.PLACE, market.label, trade_type, int(order_id), price=price, size=amount,
                     post_only=order_type is OrderType.LIMIT_MAKER, expire_slot=expire_slot)
        result = await self._batcher.submit(op)
        if result.outcome is Outcome.FAILED:
            raise IOError(f"Flint rejected order {order_id}: {result.reason}")
        self._expire_slots[order_id] = expire_slot
        if result.outcome is Outcome.UNKNOWN:
            self.unknown_outcome_count += 1
            # The order may be live. Keep tracking it (so fills are not lost)
            # and cancel it straight away so it cannot rest untracked.
            self.logger().warning(f"Flint order {order_id} has an unknown outcome ({result.reason}); "
                                  "tracking it as open and cancelling it.")
            safe_ensure_future(self._cancel_unconfirmed(order_id))
        return order_id, self.current_timestamp

    async def _cancel_unconfirmed(self, order_id: str):
        await asyncio.sleep(0)  # let the tracker record the OPEN update first
        await self._execute_cancel(trading_pair="", order_id=order_id)

    async def _place_cancel(self, order_id: str, tracked_order: InFlightOrder) -> bool:
        market = (await self.ensure_markets()).market(tracked_order.trading_pair)
        op = OrderOp(OpKind.CANCEL, market.label, tracked_order.trade_type, int(order_id))
        result = await self._batcher.submit(op)
        if result.outcome is Outcome.LANDED:
            self._expire_slots.pop(order_id, None)
            return True
        if result.outcome is Outcome.FAILED:
            # The batcher retries ops alone after a batch reverts, so a single
            # cancel that still reverts almost always targets an order that no
            # longer exists (filled or expired). Report it as not found; the
            # order tracker retires it after repeated misses.
            raise IOError(f"{CONSTANTS.ORDER_NOT_FOUND_MESSAGE}: {order_id} ({result.reason})")
        return False  # unknown: the next cancel attempt or status poll decides

    # --------------------------------------------------- status and polling

    async def _status_polling_loop_fetch_updates(self):
        await self._update_balances()
        await self._expire_orders()
        if self._reconcile_requested:
            await self._reconcile_fills()

    async def _update_order_status(self):
        await self._expire_orders()

    async def _update_lost_orders_status(self):
        return

    async def _request_order_status(self, tracked_order: InFlightOrder) -> OrderUpdate:
        # Flint has no per-order status query; state is driven by our own
        # transactions, fills and expiry.
        return OrderUpdate(trading_pair=tracked_order.trading_pair, update_timestamp=self.current_timestamp,
                           new_state=tracked_order.current_state, client_order_id=tracked_order.client_order_id,
                           exchange_order_id=tracked_order.exchange_order_id)

    async def _all_trade_updates_for_order(self, order: InFlightOrder) -> List[TradeUpdate]:
        return []  # fills arrive on the maker stream and through _reconcile_fills

    async def _expire_orders(self):
        if not self._expire_slots:
            return
        slot = await self._backend.current_slot()
        for order_id, expire_slot in list(self._expire_slots.items()):
            order = self._order_tracker.fetch_tracked_order(order_id)
            if order is None or order.is_done:
                self._expire_slots.pop(order_id, None)
                continue
            if slot > expire_slot:
                # Expired orders stop matching but keep their slot until
                # cancelled: report the order as cancelled, then free the slot.
                self._expire_slots.pop(order_id, None)
                self.expired_order_count += 1
                self._order_tracker.process_order_update(OrderUpdate(
                    trading_pair=order.trading_pair, update_timestamp=self.current_timestamp,
                    new_state=OrderState.CANCELED, client_order_id=order_id,
                    exchange_order_id=order.exchange_order_id))
                market = self._catalog.market(order.trading_pair)
                safe_ensure_future(self._batcher.submit(
                    OrderOp(OpKind.CANCEL, market.label, order.trade_type, int(order_id))))

    # ----------------------------------------------------------- user events

    async def _user_stream_event_listener(self):
        async for message in self._iter_user_event_queue():
            try:
                if message["type"] == "fill":
                    await self._process_maker_fill(message["event"])
                elif message["type"] == "balance":
                    self._apply_balance(message["event"])
            except asyncio.CancelledError:
                raise
            except Exception:
                self.logger().exception("Unexpected error processing Flint maker event.")

    @staticmethod
    def _fill_key(fill: pb.MakerFillEvent) -> str:
        return f"{fill.signature}:{fill.side}:{fill.price.value}:{fill.size.value}"

    async def _decoded_maker_events(self, signature: str) -> List[DecodedMakerEvent]:
        try:
            decoded = await self.maker_client.decode_transaction(signature)
        except asyncio.CancelledError:
            raise
        except Exception as e:
            self.logger().debug(f"Could not decode Flint transaction {signature}: {e}")
            return []
        return [DecodedMakerEvent(
            maker_id=ev.maker_id.id if ev.HasField("maker_id") else None,
            order_id=ev.order_id if ev.HasField("order_id") else None,
            price=to_decimal(ev.price) if ev.HasField("price") else None,
            size=to_decimal(ev.size) if ev.HasField("size") else None,
        ) for ev in decoded.events]

    async def _process_maker_fill(self, fill: pb.MakerFillEvent):
        key = self._fill_key(fill)
        if key in self._seen_fills:
            return
        self._seen_fills[key] = None
        while len(self._seen_fills) > self.SEEN_FILLS_CAPACITY:
            self._seen_fills.popitem(last=False)

        market = (await self.ensure_markets()).market_for_pair_proto(fill.pair)
        if market is None:
            return
        maker_side = TradeType.BUY if fill.side == pb.SIDE_BUY else TradeType.SELL
        price, size = Decimal(fill.price.value), Decimal(fill.size.value)
        open_orders = [
            OpenOrderView(o.client_order_id, o.exchange_order_id or o.client_order_id, o.trading_pair,
                          o.trade_type, o.price, o.amount - o.executed_amount_base, o.creation_timestamp)
            for o in self._order_tracker.all_fillable_orders.values()
        ]
        attribution = attribute_fill(
            trading_pair=market.trading_pair, maker_side=maker_side, price=price,
            maker_id=self._backend.maker_id,
            decoded=await self._decoded_maker_events(fill.signature),
            open_orders=open_orders,
        )
        self.fill_attribution_counts[attribution.method] += 1
        if attribution.client_order_id is None:
            self._unattributed_fills.append(fill)
            self.logger().warning(
                f"Flint fill {maker_side.name} {size} {market.trading_pair} @ {price} (tx {fill.signature}) could not "
                f"be matched to an order: {attribution.reason}. Balances will be refreshed.")
            self.schedule_reconciliation()
            return

        order = self._order_tracker.all_fillable_orders[attribution.client_order_id]
        fee = self._get_fee(market.trading_pair.split("-")[0], market.trading_pair.split("-")[1],
                            order.order_type, order.trade_type, size, price, is_maker=True)
        ts = fill.ts.micros / 1e6 if fill.ts.micros else time.time()
        self._order_tracker.process_trade_update(TradeUpdate(
            trade_id=key, client_order_id=order.client_order_id, exchange_order_id=order.exchange_order_id,
            trading_pair=order.trading_pair, fill_timestamp=ts, fill_price=price,
            fill_base_amount=size, fill_quote_amount=price * size, fee=fee))
        self._order_tracker.process_order_update(OrderUpdate(
            trading_pair=order.trading_pair, update_timestamp=ts,
            new_state=OrderState.FILLED if order.is_filled else OrderState.PARTIALLY_FILLED,
            client_order_id=order.client_order_id, exchange_order_id=order.exchange_order_id))
        self._recompute_available_balances()

    async def _reconcile_fills(self):
        """After a stream gap, replay recent maker fills from GetFills. The
        seen-fill set makes this idempotent."""
        self._reconcile_requested = False
        catalog = await self.ensure_markets()
        pairs = [catalog.market(tp).pair_proto for tp in self._trading_pairs if tp in catalog.by_pair]
        start = self._last_fill_sync_micros
        self._last_fill_sync_micros = int(time.time() * 1e6)
        try:
            fills = await self.maker_client.get_fills(pairs, start_micros=start - 60_000_000)
        except grpc.aio.AioRpcError as e:
            self._reconcile_requested = True
            self.logger().warning(f"Flint fill reconciliation failed ({e.code().name}); will retry.")
            return
        for fill in sorted(fills, key=lambda f: f.ts.micros):
            await self._process_maker_fill(fill)

    # ------------------------------------------------------------- balances

    async def _update_balances(self):
        try:
            balances = await self.maker_client.get_balances()
        except grpc.aio.AioRpcError as e:
            if e.code() == grpc.StatusCode.NOT_FOUND:
                self.logger().warning("Flint reports no balances for this maker. Deposit with the admin key "
                                      "(dashboard > Onchain) before quoting.")
                return
            raise
        await self.ensure_markets()
        seen = set()
        for b in balances:
            seen.add(self._apply_balance(b, recompute=False))
        for asset in set(self._total_balances) - seen:
            self._total_balances.pop(asset, None)
        self._recompute_available_balances()

    def _apply_balance(self, event: pb.MakerBalanceEvent, recompute: bool = True) -> Optional[str]:
        asset = self._catalog.spot_names.get(event.spot_id.id)
        if asset is None:
            return None
        self._total_balances[asset] = Decimal(event.balance.value or "0")
        soft_max = Decimal(event.soft_max_balance.value or "0") if event.HasField("soft_max_balance") else None
        if soft_max is not None and soft_max == 0 and asset not in self._soft_max_warned and asset != "USDC" \
                and any(tp.startswith(f"{asset}-") for tp in self._trading_pairs):
            self._soft_max_warned.add(asset)
            self.logger().warning(
                f"Flint soft_max_balance for {asset} is 0, so the buy-side budget is 0 and bids on {asset} will "
                "never fill. Set caps on both sides with the admin key.")
        if recompute:
            self._recompute_available_balances()
        return asset

    def _recompute_available_balances(self):
        """Flint checks budgets at swap time and does not reserve funds for
        resting quotes, so reserve them here the way a CEX would, to stop
        strategies from over-committing inventory."""
        locked: Dict[str, Decimal] = {}
        for o in self._order_tracker.all_fillable_orders.values():
            base, quote = o.trading_pair.split("-")
            remaining = o.amount - o.executed_amount_base
            if o.trade_type is TradeType.SELL:
                locked[base] = locked.get(base, Decimal(0)) + remaining
            else:
                locked[quote] = locked.get(quote, Decimal(0)) + remaining * o.price
        self._account_balances.clear()
        self._account_balances.update(self._total_balances)
        self._account_available_balances.clear()
        self._account_available_balances.update({
            asset: max(Decimal(0), total - locked.get(asset, Decimal(0)))
            for asset, total in self._total_balances.items()
        })

    def start_tracking_order(self, *args, **kwargs):
        super().start_tracking_order(*args, **kwargs)
        self._recompute_available_balances()

    async def _get_last_traded_price(self, trading_pair: str) -> float:
        market = (await self.refresh_markets()).market(trading_pair)
        return float(market.last_price or 0)
