"""FlintExchange driven through Hummingbot's own order tracker and events,
with Flint's SDK and gRPC services replaced by in-memory fakes."""
import asyncio
import logging
from decimal import Decimal

import pytest
import pytest_asyncio

from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange
from hummingbot.connector.exchange.flint.flint_quoting import OpKind, OpResult, Outcome
from hummingbot.connector.exchange.flint.proto import flint_api_pb2 as pb
from hummingbot.core.data_type.common import OrderType, TradeType
from hummingbot.core.data_type.in_flight_order import OrderState
from hummingbot.core.event.event_logger import EventLogger
from hummingbot.core.event.events import MarketEvent

from tests.fakes import FakeBackend, FakeMakerClient, FakePublicClient, balance, decoded_match, maker_fill


async def settle(n=10):
    for _ in range(n):
        await asyncio.sleep(0.03)


@pytest_asyncio.fixture
async def ex():
    backend, maker = FakeBackend(), FakeMakerClient()
    exchange = FlintExchange(trading_pairs=["WIF-USDC", "USDT-USDC"], trading_required=True,
                             quoting_backend=backend, public_client=FakePublicClient(), maker_client=maker)
    exchange._set_current_timestamp(1_800_000_000)
    await exchange.ensure_trading_ready()
    await exchange._update_trading_rules()
    exchange.events = {e: EventLogger() for e in MarketEvent}
    for event, logger in exchange.events.items():
        exchange.add_listener(event, logger)
    yield exchange, backend, maker
    await exchange.stop_network()


def order(exchange, oid):
    return exchange.in_flight_orders.get(oid)


@pytest.mark.asyncio
async def test_startup_cancels_leftover_orders_on_quoted_markets_only(ex):
    exchange, backend, _ = ex
    assert backend.started
    assert sorted(backend.cancel_all_calls) == ["USDT/USDC", "WIF/USDC"]


@pytest.mark.asyncio
async def test_limit_maker_becomes_post_only_order_with_expiry(ex):
    exchange, backend, _ = ex
    oid = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT_MAKER, Decimal("0.139"))
    await settle()
    op = backend.resting[int(oid)]
    assert op.post_only and op.market_label == "WIF/USDC" and op.side is TradeType.BUY
    assert op.expire_slot == backend.slot + 9_000
    assert order(exchange, oid).current_state is OrderState.OPEN
    assert order(exchange, oid).exchange_order_id == oid


@pytest.mark.asyncio
async def test_strategy_tick_is_one_transaction(ex):
    exchange, backend, _ = ex
    old = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.138"))
    await settle()
    before = len(backend.transactions)
    exchange.cancel("WIF-USDC", old)
    exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))
    exchange.sell("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.141"))
    await settle()
    assert len(backend.transactions) == before + 1
    assert [op.kind for op in backend.transactions[-1]] == [OpKind.CANCEL, OpKind.PLACE, OpKind.PLACE]
    assert order(exchange, old) is None  # cancelled and no longer tracked
    assert len(exchange.events[MarketEvent.OrderCancelled].event_log) == 1


@pytest.mark.asyncio
async def test_rejected_order_is_marked_failed(ex):
    exchange, backend, _ = ex
    backend.next_outcome = OpResult(Outcome.FAILED, "InsufficientBalance")
    exchange.sell("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.141"))
    await settle()
    failures = exchange.events[MarketEvent.OrderFailure].event_log
    assert len(failures) == 1 and "InsufficientBalance" in failures[0].error_message


@pytest.mark.asyncio
async def test_unknown_outcome_is_tracked_then_cancelled(ex):
    exchange, backend, _ = ex
    backend.next_outcome = OpResult(Outcome.UNKNOWN, "CommitTimeout")
    backend.next_outcome_applies = True  # the tx did land despite the timeout
    oid = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))
    await settle()
    assert int(oid) not in backend.resting  # nothing left resting untracked
    assert not exchange.events[MarketEvent.OrderFailure].event_log
    assert len(exchange.events[MarketEvent.OrderCancelled].event_log) == 1


@pytest.mark.asyncio
async def test_fill_attributed_by_decoded_transaction_partial_then_full(ex):
    exchange, backend, maker = ex
    a = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))
    b = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))  # same price: ambiguous
    await settle()
    maker.decoded["tx1"] = [decoded_match(b, size="4")]
    maker.decoded["tx2"] = [decoded_match(b, size="6")]
    await exchange._process_maker_fill(maker_fill("WIF/USDC", pb.SIDE_BUY, "0.139", "4", "tx1"))
    await settle(1)
    assert order(exchange, b).executed_amount_base == Decimal("4")
    assert order(exchange, b).current_state is OrderState.PARTIALLY_FILLED
    await exchange._process_maker_fill(maker_fill("WIF/USDC", pb.SIDE_BUY, "0.139", "6", "tx2"))
    await settle(2)
    assert order(exchange, b) is None
    assert len(exchange.events[MarketEvent.BuyOrderCompleted].event_log) == 1
    assert order(exchange, a).executed_amount_base == 0
    fills = exchange.events[MarketEvent.OrderFilled].event_log
    assert [f.amount for f in fills] == [Decimal("4"), Decimal("6")]
    assert all(f.trade_fee.percent == 0 for f in fills)  # maker fills


@pytest.mark.asyncio
async def test_fill_falls_back_to_unique_price_match(ex):
    exchange, _, _ = ex
    oid = exchange.sell("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.141"))
    await settle()
    await exchange._process_maker_fill(maker_fill("WIF/USDC", pb.SIDE_SELL, "0.141", "3", "undecodable"))
    assert order(exchange, oid).executed_amount_base == Decimal("3")


@pytest.mark.asyncio
async def test_ambiguous_fill_is_reported_not_guessed(ex, caplog):
    exchange, _, _ = ex
    a = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))
    b = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))
    await settle()
    with caplog.at_level(logging.WARNING):
        await exchange._process_maker_fill(maker_fill("WIF/USDC", pb.SIDE_BUY, "0.139", "3", "undecodable"))
    assert order(exchange, a).executed_amount_base == 0 and order(exchange, b).executed_amount_base == 0
    assert len(exchange.unattributed_fills) == 1
    assert "could not be matched" in caplog.text


@pytest.mark.asyncio
async def test_same_fill_from_stream_and_reconciliation_counts_once(ex):
    exchange, _, maker = ex
    oid = exchange.sell("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.141"))
    await settle()
    fill = maker_fill("WIF/USDC", pb.SIDE_SELL, "0.141", "3", "txA")
    await exchange._process_maker_fill(fill)
    maker.history = [fill]
    await exchange._reconcile_fills()
    assert order(exchange, oid).executed_amount_base == Decimal("3")


@pytest.mark.asyncio
async def test_reconciliation_recovers_fills_missed_while_disconnected(ex):
    exchange, _, maker = ex
    oid = exchange.sell("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.141"))
    await settle()
    maker.history = [maker_fill("WIF/USDC", pb.SIDE_SELL, "0.141", "2", "missed")]
    exchange.schedule_reconciliation()
    await exchange._status_polling_loop_fetch_updates()
    assert order(exchange, oid).executed_amount_base == Decimal("2")


@pytest.mark.asyncio
async def test_available_balance_reserves_open_orders(ex):
    exchange, _, maker = ex
    maker.balances = [balance(7, "100", soft_max="500"), balance(0, "50")]
    await exchange._update_balances()
    exchange.sell("WIF-USDC", Decimal("30"), OrderType.LIMIT, Decimal("0.141"))
    exchange.buy("WIF-USDC", Decimal("100"), OrderType.LIMIT, Decimal("0.1"))
    await settle()
    assert exchange.get_balance("WIF") == Decimal("100")
    assert exchange.get_available_balance("WIF") == Decimal("70")
    assert exchange.get_available_balance("USDC") == Decimal("40")


@pytest.mark.asyncio
async def test_zero_soft_max_warns_that_bids_cannot_fill(ex, caplog):
    exchange, _, maker = ex
    maker.balances = [balance(7, "100", soft_max="0")]
    with caplog.at_level(logging.WARNING):
        await exchange._update_balances()
    assert "bids on WIF will never fill" in caplog.text


@pytest.mark.asyncio
async def test_expired_orders_are_cancelled_and_their_slot_freed(ex):
    exchange, backend, _ = ex
    oid = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))
    await settle()
    backend.slot += 9_001
    await exchange._expire_orders()
    await settle()
    assert order(exchange, oid) is None
    assert int(oid) not in backend.resting


@pytest.mark.asyncio
async def test_cancel_of_vanished_order_is_retired_as_not_found(ex):
    exchange, backend, _ = ex
    oid = exchange.buy("WIF-USDC", Decimal("10"), OrderType.LIMIT, Decimal("0.139"))
    await settle()
    backend.resting.pop(int(oid))  # e.g. filled while we were not looking
    for _ in range(5):
        await exchange._execute_cancel("WIF-USDC", oid)
        await settle(2)
    assert order(exchange, oid) is None or order(exchange, oid).is_done


@pytest.mark.asyncio
async def test_cross_pairs_are_rejected(ex):
    exchange, _, _ = ex
    exchange.buy("WIF-BOME", Decimal("10"), OrderType.LIMIT, Decimal("1"))
    await settle()
    failures = exchange.events[MarketEvent.OrderFailure].event_log
    assert len(failures) == 1 and "cross pair" in failures[0].error_message


@pytest.mark.asyncio
async def test_market_orders_are_not_supported(ex):
    exchange, _, _ = ex
    assert OrderType.MARKET not in exchange.supported_order_types()


@pytest.mark.asyncio
async def test_read_only_connector_needs_no_credentials():
    exchange = FlintExchange(trading_pairs=["WIF-USDC"], trading_required=False, public_client=FakePublicClient())
    rules = await exchange._format_trading_rules(await exchange._make_trading_rules_request())
    assert {r.trading_pair for r in rules} >= {"WIF-USDC", "USDT-USDC"}
    assert await exchange.exchange_symbol_associated_to_pair("WIF-USDC") == "WIF/USDC"
