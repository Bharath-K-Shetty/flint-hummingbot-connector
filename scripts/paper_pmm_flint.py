"""Hummingbot's stock pure_market_making strategy, unmodified, quoting against
live Flint order books in Hummingbot's paper-trade mode.

Market data is real (Flint mainnet, through this connector). Orders and fills
are simulated by Hummingbot's PaperTradeExchange, so this needs no Flint
credentials and sends nothing on-chain.

    .venv/bin/python scripts/paper_pmm_flint.py --pair WIF-USDC --seconds 120
"""
import os

os.environ.setdefault("GRPC_DNS_RESOLVER", "native")  # see connector/flint/__init__.py

import argparse
import asyncio
import logging
import time
from decimal import Decimal

from hummingbot.connector.exchange.paper_trade import create_paper_trade_market
from hummingbot.core.clock import Clock, ClockMode
from hummingbot.core.event.event_forwarder import SourceInfoEventForwarder
from hummingbot.core.event.events import MarketEvent
from hummingbot.strategy.market_trading_pair_tuple import MarketTradingPairTuple
from hummingbot.strategy.pure_market_making import PureMarketMakingStrategy


def log_event(label):
    def _log(event_tag, market, event):
        if label == "fill":
            print(f"  FILL   {event.trade_type.name:<4} {event.amount} @ {event.price}")
        elif label == "create":
            print(f"  NEW    {event.type.name:<4} {event.amount} @ {event.price}  id={event.order_id}")
    return _log


async def main(pair: str, seconds: float, spread_pct: Decimal, amount: Decimal):
    base, quote = pair.split("-")
    market = create_paper_trade_market("flint", [pair])
    market.set_balance(base, Decimal("100000"))
    market.set_balance(quote, Decimal("10000"))

    forwarders = []
    for tag, label in [(MarketEvent.OrderFilled, "fill"), (MarketEvent.BuyOrderCreated, "create"),
                       (MarketEvent.SellOrderCreated, "create")]:
        f = SourceInfoEventForwarder(log_event(label))
        market.add_listener(tag, f)
        forwarders.append(f)

    strategy = PureMarketMakingStrategy()
    strategy.init_params(
        market_info=MarketTradingPairTuple(market, pair, base, quote),
        bid_spread=spread_pct / 100,
        ask_spread=spread_pct / 100,
        order_amount=amount,
        order_refresh_time=10.0,
        order_levels=1,
        filled_order_delay=5.0,
    )

    clock = Clock(ClockMode.REALTIME, tick_size=1.0)
    clock.add_iterator(market)
    clock.add_iterator(strategy)

    print(f"pure_market_making on flint {pair} (paper), spread {spread_pct}% each side, size {amount} {base}")
    start = time.time()
    with clock:
        clock_task = asyncio.ensure_future(clock.run())
        last_status = 0.0
        while time.time() - start < seconds:
            await asyncio.sleep(1)
            if time.time() - last_status > 15 and market.ready:
                last_status = time.time()
                book = market.get_order_book(pair)
                bids, asks = list(book.bid_entries()), list(book.ask_entries())
                mid = f"{(bids[0].price + asks[0].price) / 2:.6f}" if bids and asks else "n/a (one side empty)"
                orders = ", ".join(f"{'BID' if o.is_buy else 'ASK'} {o.quantity}@{o.price:.6f}"
                                   for o in strategy.active_orders)
                print(f"[{time.time() - start:5.0f}s] flint mid {mid} | our open orders: {orders or '-'}")
        clock_task.cancel()
        try:
            await clock_task
        except (asyncio.CancelledError, TypeError):
            pass

    balances = market.get_all_balances()
    print(f"\nfinal paper balances: {base} {balances[base]:.4f}, {quote} {balances[quote]:.4f}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING)
    p = argparse.ArgumentParser()
    p.add_argument("--pair", default="WIF-USDC")
    p.add_argument("--seconds", type=float, default=60)
    p.add_argument("--spread-pct", type=Decimal, default=Decimal("0.2"))
    p.add_argument("--amount", type=Decimal, default=Decimal("500"))
    a = p.parse_args()
    asyncio.run(main(a.pair, a.seconds, a.spread_pct, a.amount))
