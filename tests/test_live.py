"""Live checks against Flint's public mainnet API. Read-only, no credentials.

    FLINT_LIVE=1 .venv/bin/python -m pytest tests/test_live.py -q
"""
import asyncio
import os
import time

import pytest

from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange

pytestmark = [
    pytest.mark.live,
    pytest.mark.skipif(os.environ.get("FLINT_LIVE") != "1", reason="set FLINT_LIVE=1 to hit Flint mainnet"),
]

PAIRS = ["USDT-USDC", "WIF-USDC", "GRASS-USDC", "RENDER-USDC"]


def top(levels, n=5):
    return [(round(p, 9), round(s, 9)) for p, s in levels[:n]]


@pytest.mark.asyncio
async def test_markets_and_rules_load_from_mainnet():
    exchange = FlintExchange(trading_pairs=PAIRS, trading_required=False)
    rules = await exchange._format_trading_rules(await exchange._make_trading_rules_request())
    by_pair = {r.trading_pair: r for r in rules}
    assert len(by_pair) > 50
    assert all(tp in by_pair for tp in PAIRS)
    assert await exchange.exchange_symbol_associated_to_pair("WSOL-USDC") == "WSOL/USDC"


@pytest.mark.asyncio
async def test_streamed_book_matches_a_fresh_snapshot_after_applying_deltas():
    """Runs Hummingbot's OrderBookTracker on the gRPC stream long enough to
    apply many deltas, then checks the result against GetBook. Books can move
    between the two reads, so each pair gets a few attempts."""
    exchange = FlintExchange(trading_pairs=PAIRS, trading_required=False)
    await exchange.start_network()
    try:
        start = time.time()
        while not exchange.order_book_tracker.ready:
            assert time.time() - start < 30, "order books never became ready"
            await asyncio.sleep(0.2)
        await asyncio.sleep(40)  # accumulate deltas

        catalog = await exchange.ensure_markets()
        for tp in PAIRS:
            for attempt in range(5):
                snap = await exchange.public_client.get_l2_book(catalog.market(tp).pair_proto)
                want_b = top([(float(lvl.price.value), float(lvl.size.value)) for lvl in snap.bids])
                want_a = top([(float(lvl.price.value), float(lvl.size.value)) for lvl in snap.asks])
                book = exchange.order_books[tp]
                got_b = top([(e.price, e.amount) for e in book.bid_entries()])
                got_a = top([(e.price, e.amount) for e in book.ask_entries()])
                if (got_b, got_a) == (want_b, want_a):
                    break
                await asyncio.sleep(0.7)
            else:
                pytest.fail(f"{tp}: streamed book diverged from snapshot\n got {got_b} | {got_a}\n"
                            f"want {want_b} | {want_a}")
    finally:
        await exchange.stop_network()
