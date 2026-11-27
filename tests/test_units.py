import asyncio
from decimal import Decimal

import pytest

from hummingbot.connector.exchange.flint.flint_fill_attribution import (
    DecodedMakerEvent,
    OpenOrderView,
    attribute_fill,
    normalize_order_id,
)
from hummingbot.connector.exchange.flint.flint_markets import parse_markets
from hummingbot.connector.exchange.flint.flint_order_ids import MonotonicOrderIdGenerator
from hummingbot.connector.exchange.flint.flint_quoting import OpBatcher, OpKind, OpResult, OrderOp, Outcome
from hummingbot.core.api_throttler.async_throttler import AsyncThrottler
from hummingbot.connector.exchange.flint import flint_constants as CONSTANTS
from hummingbot.core.data_type.common import TradeType

from tests.fakes import PAIRS, FakeBackend


# --- order ids ----------------------------------------------------------------

def test_order_ids_strictly_increase_even_if_clock_goes_backwards():
    clock = iter([100, 100, 50, 200])
    gen = MonotonicOrderIdGenerator(clock_ns=lambda: next(clock))
    assert [gen.next_id() for _ in range(4)] == [100, 101, 102, 200]


# --- markets --------------------------------------------------------------------

def test_markets_rules_fees_and_cross_pairs():
    markets = {m.trading_pair: m for m in parse_markets(PAIRS)}
    usdt = markets["USDT-USDC"]
    assert usdt.label == "USDT/USDC"
    assert usdt.base.lot_size == Decimal("1")          # 1_000_000 atoms, 6 decimals
    assert usdt.taker_fee == Decimal("0.000001")         # 1 hbps
    assert usdt.last_price == Decimal("0.998823")
    assert markets["WIF-USDC"].trading_rule().min_order_size == Decimal("0.1")
    assert markets["WIF-USDC"].is_quoteable
    assert not markets["WIF-BOME"].is_quoteable          # cross pair: virtual join


# --- fill attribution -----------------------------------------------------------

def _open(cid, side=TradeType.BUY, price="0.139", pair="WIF-USDC"):
    return OpenOrderView(cid, cid, pair, side, Decimal(price), Decimal("10"), 0)


def test_attribution_prefers_decoded_order_id_over_price():
    orders = [_open("111"), _open("222")]  # same side and price: ambiguous by price
    result = attribute_fill(trading_pair="WIF-USDC", maker_side=TradeType.BUY, price=Decimal("0.139"), maker_id=42,
                            decoded=[DecodedMakerEvent(42, "222", None, None)], open_orders=orders)
    assert (result.client_order_id, result.method) == ("222", "decoded")


def test_attribution_ignores_other_makers_decoded_events():
    orders = [_open("111")]
    result = attribute_fill(trading_pair="WIF-USDC", maker_side=TradeType.BUY, price=Decimal("0.139"), maker_id=42,
                            decoded=[DecodedMakerEvent(7, "999", None, None)], open_orders=orders)
    assert (result.client_order_id, result.method) == ("111", "price_match")


def test_attribution_refuses_to_guess_when_ambiguous():
    orders = [_open("111"), _open("222")]
    result = attribute_fill(trading_pair="WIF-USDC", maker_side=TradeType.BUY, price=Decimal("0.139"), maker_id=42,
                            decoded=[], open_orders=orders)
    assert result.client_order_id is None and "2 open orders" in result.reason


def test_attribution_requires_matching_side():
    result = attribute_fill(trading_pair="WIF-USDC", maker_side=TradeType.SELL, price=Decimal("0.139"), maker_id=42,
                            decoded=[], open_orders=[_open("111", side=TradeType.BUY)])
    assert result.client_order_id is None


@pytest.mark.parametrize("raw,expected", [("123", "123"), ("0x7b", "123"), ("maker:42:123", "123"), (" 123 ", "123")])
def test_normalize_order_id(raw, expected):
    assert normalize_order_id(raw) == expected


# --- batcher --------------------------------------------------------------------

def _place(cid, side=TradeType.BUY):
    return OrderOp(OpKind.PLACE, "WIF/USDC", side, cid, Decimal("0.139"), Decimal("10"))


def _cancel(cid, side=TradeType.BUY):
    return OrderOp(OpKind.CANCEL, "WIF/USDC", side, cid)


@pytest.mark.asyncio
async def test_batcher_coalesces_a_tick_into_one_transaction_with_cancels_first():
    backend = FakeBackend()
    batcher = OpBatcher(backend, AsyncThrottler(CONSTANTS.RATE_LIMITS))
    await batcher.submit(_place(1))
    results = await asyncio.gather(batcher.submit(_place(2)), batcher.submit(_cancel(1)), batcher.submit(_place(3)))
    assert all(r.outcome is Outcome.LANDED for r in results)
    assert len(backend.transactions) == 2
    assert [op.kind for op in backend.transactions[1]] == [OpKind.CANCEL, OpKind.PLACE, OpKind.PLACE]


@pytest.mark.asyncio
async def test_batcher_splits_large_ticks():
    backend = FakeBackend()
    batcher = OpBatcher(backend, AsyncThrottler(CONSTANTS.RATE_LIMITS), max_ops=4)
    await asyncio.gather(*(batcher.submit(_place(i)) for i in range(1, 11)))
    assert [len(t) for t in backend.transactions] == [4, 4, 2]


@pytest.mark.asyncio
async def test_one_bad_cancel_does_not_take_down_the_rest_of_the_tick():
    backend = FakeBackend()
    batcher = OpBatcher(backend, AsyncThrottler(CONSTANTS.RATE_LIMITS))
    bad_cancel, place = await asyncio.gather(batcher.submit(_cancel(999)), batcher.submit(_place(5)))
    assert bad_cancel.outcome is Outcome.FAILED
    assert place.outcome is Outcome.LANDED
    assert 5 in backend.resting


@pytest.mark.asyncio
async def test_backend_exception_is_unknown_not_failed():
    class Exploding(FakeBackend):
        async def commit(self, market_label, ops):
            raise ConnectionResetError("socket closed after send")
    batcher = OpBatcher(Exploding(), AsyncThrottler(CONSTANTS.RATE_LIMITS))
    result = await batcher.submit(_place(1))
    assert result.outcome is Outcome.UNKNOWN


@pytest.mark.asyncio
async def test_markets_never_have_two_transactions_in_flight():
    backend = FakeBackend()
    backend.commit_delay = 0.02
    in_flight, peak = 0, 0
    original = backend.commit

    async def tracking_commit(label, ops):
        nonlocal in_flight, peak
        in_flight += 1
        peak = max(peak, in_flight)
        try:
            return await original(label, ops)
        finally:
            in_flight -= 1
    backend.commit = tracking_commit
    batcher = OpBatcher(backend, AsyncThrottler(CONSTANTS.RATE_LIMITS), window=0.001, max_ops=1)
    await asyncio.gather(*(batcher.submit(_place(i)) for i in range(1, 6)))
    assert peak == 1


def test_op_result_defaults():
    assert OpResult(Outcome.LANDED).reason == ""
