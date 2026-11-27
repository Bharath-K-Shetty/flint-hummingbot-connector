"""Run Hummingbot's stock strategies, unmodified, through the Flint connector.

Each strategy trades on Flint's live mainnet book through FlintExchange, with
only Flint's SDK and maker account simulated (scripts/flint_sim.py). For
cross-exchange market making, the hedge leg goes to Gate.io's live book in
Hummingbot's paper mode.

    .venv/bin/python scripts/verify_strategies.py --seconds 90
    .venv/bin/python scripts/verify_strategies.py --only xemm --seconds 120
"""
import os

os.environ.setdefault("GRPC_DNS_RESOLVER", "native")  # see connector/flint/__init__.py

import argparse
import asyncio
import logging
import time
from collections import Counter
from decimal import Decimal

from flint_sim import FillEngine, SimMakerService, SimQuotingBackend, SimState

from hummingbot.client.config.config_helpers import ClientConfigAdapter
from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange
from hummingbot.connector.exchange.paper_trade import create_paper_trade_market
from hummingbot.core.clock import Clock, ClockMode
from hummingbot.core.event.event_forwarder import EventForwarder, SourceInfoEventForwarder
from hummingbot.core.event.events import MarketEvent, OrderBookEvent
from hummingbot.strategy.market_trading_pair_tuple import MarketTradingPairTuple


class Errors(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.ERROR)
        self.messages = Counter()

    def emit(self, record):
        msg = record.getMessage().split("\n")[0][:110]
        if record.exc_info and record.exc_info[1] is not None:
            msg += f" [{type(record.exc_info[1]).__name__}]"
        self.messages[f"{record.name.rsplit('.', 1)[-1]}: {msg}"] += 1


def flint_with_sim(pair: str, balances, synthetic_taker: float):
    state = SimState()
    service = SimMakerService(state)
    exchange = FlintExchange(trading_pairs=[pair], trading_required=True,
                             quoting_backend=SimQuotingBackend(state), maker_client=service)
    engine = FillEngine(state, service, exchange, pair, synthetic_taker)
    state.balances = {k: Decimal(v) for k, v in balances.items()}
    return state, exchange, engine


def count_events(market, counts: Counter, prefix: str):
    keep = []
    for tag in (MarketEvent.BuyOrderCreated, MarketEvent.SellOrderCreated, MarketEvent.OrderCancelled,
                MarketEvent.OrderFilled, MarketEvent.OrderFailure):
        f = SourceInfoEventForwarder(lambda t, m, e, name=tag.name: counts.update([f"{prefix} {name}"]))
        market.add_listener(tag, f)
        keep.append(f)
    return keep


def build_pmm(exchange, pair):
    from hummingbot.strategy.pure_market_making import PureMarketMakingStrategy
    base, quote = pair.split("-")
    s = PureMarketMakingStrategy()
    s.init_params(market_info=MarketTradingPairTuple(exchange, pair, base, quote),
                  bid_spread=Decimal("0"), ask_spread=Decimal("0"), order_optimization_enabled=True,
                  order_amount=Decimal("100"), order_refresh_time=10.0, filled_order_delay=10.0)
    return s


def build_avellaneda(exchange, pair):
    from hummingbot.strategy.avellaneda_market_making import AvellanedaMarketMakingStrategy
    from hummingbot.strategy.avellaneda_market_making.avellaneda_market_making_config_map_pydantic import (
        AvellanedaMarketMakingConfigMap,
        IgnoreHangingOrdersModel,
        InfiniteModel,
        SingleOrderLevelModel,
    )
    base, quote = pair.split("-")
    cfg = AvellanedaMarketMakingConfigMap(
        exchange="flint", market=pair, order_amount=Decimal("100"), risk_factor=Decimal("1"),
        min_spread=Decimal("0"), order_refresh_time=10.0, filled_order_delay=10.0,
        inventory_target_base_pct=Decimal("50"), volatility_buffer_size=10, trading_intensity_buffer_size=10,
        execution_timeframe_mode=InfiniteModel(), order_levels_mode=SingleOrderLevelModel(),
        hanging_orders_mode=IgnoreHangingOrdersModel(), order_optimization_enabled=True,
    )
    s = AvellanedaMarketMakingStrategy()
    s.init_params(config_map=ClientConfigAdapter(cfg), market_info=MarketTradingPairTuple(exchange, pair, base, quote),
                  hb_app_notification=False, is_debug=False)
    return s


def build_xemm(exchange, taker, pair, amount=Decimal("500"), min_profitability=Decimal("0.1"),
               taker_name="gate_io"):
    from hummingbot.strategy.cross_exchange_market_making.cross_exchange_market_making import (
        CrossExchangeMarketMakingStrategy,
    )
    from hummingbot.strategy.cross_exchange_market_making.cross_exchange_market_making_config_map_pydantic import (
        ActiveOrderRefreshMode,
        CrossExchangeMarketMakingConfigMap,
        TakerToMakerConversionRateMode,
    )
    from hummingbot.strategy.maker_taker_market_pair import MakerTakerMarketPair
    base, quote = pair.split("-")
    cfg = CrossExchangeMarketMakingConfigMap(
        maker_market="flint", taker_market=taker_name,
        maker_market_trading_pair=pair, taker_market_trading_pair=pair,
        min_profitability=min_profitability, order_amount=amount,
        # Default is 5%. Paper mode fills the hedge at its padded limit price,
        # so a large buffer shows up as fake hedge losses.
        slippage_buffer=Decimal("0.1"),
        order_refresh_mode=ActiveOrderRefreshMode(),
        conversion_rate_mode=TakerToMakerConversionRateMode(
            taker_to_maker_base_conversion_rate=Decimal("1"), taker_to_maker_quote_conversion_rate=Decimal("1"),
            gas_to_maker_base_conversion_rate=Decimal("1")),
    )
    s = CrossExchangeMarketMakingStrategy()
    s.init_params(config_map=ClientConfigAdapter(cfg), market_pairs=[MakerTakerMarketPair(
        maker=MarketTradingPairTuple(exchange, pair, base, quote),
        taker=MarketTradingPairTuple(taker, pair, base, quote))], hb_app_notification=False)
    return s


async def run(name: str, seconds: float, synthetic_taker: float):
    errors = Errors()
    for logger_name in ("hummingbot.core.clock", "hummingbot.strategy", "hummingbot.connector",
                        "hummingbot.core.utils.async_utils"):
        lg = logging.getLogger(logger_name)
        lg.addHandler(errors)
        lg.setLevel(logging.ERROR)
        lg.propagate = False

    pair = "WIF-USDC" if name == "xemm" else "USDT-USDC"
    base, quote = pair.split("-")
    state, exchange, engine = flint_with_sim(pair, {base: "5000", quote: "5000"}, synthetic_taker)
    market = (await exchange.ensure_markets()).market(pair)
    state.spot_ids = {base: market.base.spot_id, quote: market.quote.spot_id}

    counts: Counter = Counter()
    keep = count_events(exchange, counts, "flint")
    clock = Clock(ClockMode.REALTIME, tick_size=1.0)
    clock.add_iterator(exchange)
    taker = None
    if name == "xemm":
        taker = create_paper_trade_market("gate_io", [pair])
        taker.set_balance(base, Decimal("5000"))
        taker.set_balance(quote, Decimal("5000"))
        keep += count_events(taker, counts, "gate_io")
        clock.add_iterator(taker)
        strategy = build_xemm(exchange, taker, pair)
    elif name == "avellaneda":
        strategy = build_avellaneda(exchange, pair)
    else:
        strategy = build_pmm(exchange, pair)
    clock.add_iterator(strategy)

    with clock:
        task = asyncio.ensure_future(clock.run())
        t0 = time.time()
        while not (exchange.ready and (taker is None or taker.ready)):
            if time.time() - t0 > 45:
                print(f"{name}: markets not ready: {exchange.status_dict}")
                return
            await asyncio.sleep(0.2)
        fwd = EventForwarder(engine.on_public_trade)
        exchange.order_books[pair].add_listener(OrderBookEvent.TradeEvent, fwd)
        t1 = time.time()
        while time.time() - t1 < seconds:
            engine.step()
            await asyncio.sleep(0.1)
        task.cancel()
        try:
            await task
        except (asyncio.CancelledError, TypeError):  # Clock.run raises TypeError when cancelled
            pass

    ids = [op.client_order_id for tx in state.transactions for op in tx.ops if op.kind.value == "place"]
    txs = [tx for tx in state.transactions if tx.ops]
    print(f"\n=== {name} on flint {pair}" + (" (hedging on gate_io, paper)" if taker else "") + f", {seconds:.0f}s")
    for k in sorted(counts):
        print(f"  {k:<32} {counts[k]}")
    print(f"  flint transactions               {len(txs)} ({sum(len(t.ops) for t in txs)} ops)")
    print(f"  order ids strictly increasing    {all(a < b for a, b in zip(ids, ids[1:]))}")
    print(f"  fills matched                    {dict(exchange.fill_attribution_counts)}")
    print(f"  balances connector == sim        "
          f"{all(exchange.get_balance(a) == state.balances[a] for a in (base, quote))}")
    if taker:
        print(f"  gate_io balances                 {base} {taker.get_balance(base):.2f}, "
              f"{quote} {taker.get_balance(quote):.2f}")
    print(f"  errors                           {sum(errors.messages.values())}")
    for msg, n in errors.messages.most_common(5):
        print(f"    {n:>4}x {msg}")
    del keep, fwd


if __name__ == "__main__":
    logging.basicConfig(level=logging.CRITICAL)
    p = argparse.ArgumentParser()
    p.add_argument("--only", choices=["pmm", "avellaneda", "xemm"])
    p.add_argument("--seconds", type=float, default=90)
    p.add_argument("--synthetic-taker", type=float, default=15)
    a = p.parse_args()
    for n in ([a.only] if a.only else ["pmm", "avellaneda", "xemm"]):
        asyncio.run(run(n, a.seconds, a.synthetic_taker))
