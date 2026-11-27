"""Live terminal view of Flint through the Hummingbot connector.

strategy view (default): Hummingbot's stock pure_market_making strategy,
unmodified, trading through this connector's real code (order ids, batching,
fill attribution, balance streams) on Flint's live USDT-USDC book. Only Flint's
SDK and maker account are simulated (scripts/flint_sim.py), so nothing is
sent on-chain and no credentials are needed.

books view: several Flint markets side by side.

Needs no credentials and sends nothing on-chain.

    .venv/bin/python scripts/flint_tui.py
    .venv/bin/python scripts/flint_tui.py --synthetic-taker 20     # also exercise the fill path
    .venv/bin/python scripts/flint_tui.py --pair WIF-USDC --amount 500
    .venv/bin/python scripts/flint_tui.py --view books
"""
import os

os.environ.setdefault("GRPC_DNS_RESOLVER", "native")  # see connector/flint/__init__.py

import argparse
import asyncio
import logging
import time
from collections import deque
from typing import Deque, Dict, List, Tuple

from rich import box
from rich.console import Console, Group
from rich.live import Live
from rich.table import Table
from rich.text import Text

from decimal import Decimal

from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange
from hummingbot.core.clock import Clock, ClockMode
from hummingbot.connector.exchange.flint.flint_quoting import OpKind, Outcome
from hummingbot.connector.exchange.paper_trade import create_paper_trade_market
from hummingbot.core.event.event_forwarder import EventForwarder, SourceInfoEventForwarder

from flint_sim import FillEngine, SimMakerService, SimQuotingBackend, SimState
from hummingbot.core.event.events import MarketEvent, OrderBookEvent, TradeType
from hummingbot.strategy.market_trading_pair_tuple import MarketTradingPairTuple
from hummingbot.strategy.pure_market_making import PureMarketMakingStrategy

from flint_theme import ASH, ASK, BID, CREAM, DIM, HEAD, INK, WARN  # noqa: E402
SAMPLE_SECONDS = 0.1


def themed(renderable):
    """Paint Flint's background behind a whole screen."""
    from rich.align import Align
    from rich.console import Console as _C
    from rich.padding import Padding
    h = _C().size.height
    return Align(Padding(renderable, (1, 2)), vertical="top", height=h, style=f"{CREAM} on {INK}")


def fmt_size(x: float) -> str:
    return f"{x:,.2f}" if x < 1000 else f"{x:,.1f}"


def fmt_price(x: float, decimals: int) -> str:
    return f"{x:.{decimals}f}"


def price_decimals(prices: List[float]) -> int:
    """Enough decimals to show the smallest price differences in view, max 8."""
    best = 2
    for p in prices:
        s = f"{p:.9f}".rstrip("0")
        best = max(best, len(s.split(".")[1]) if "." in s else 0)
    return min(best, 9)


class Stats:
    def __init__(self):
        self.samples = 0
        self.empty = 0
        self.episodes = 0
        self._was_empty = False

    def sample(self, empty: bool):
        self.samples += 1
        if empty:
            self.empty += 1
            if not self._was_empty:
                self.episodes += 1
        self._was_empty = empty

    @property
    def empty_pct(self) -> float:
        return 100 * self.empty / self.samples if self.samples else 0.0


class View:
    def __init__(self, exchange: FlintExchange, pairs: List[str], depth: int):
        self.exchange = exchange
        self.pairs = pairs
        self.depth = depth
        self.start = time.time()
        self.stats: Dict[str, Stats] = {tp: Stats() for tp in pairs}
        self.trades: Deque[Tuple[float, str, TradeType, float, float]] = deque(maxlen=10)
        self._forwarders = []

    def attach_trade_listeners(self):
        for tp in self.pairs:
            fwd = EventForwarder(lambda ev, tp=tp: self.trades.appendleft(
                (ev.timestamp, tp, ev.type, ev.price, ev.amount)))
            self.exchange.order_books[tp].add_listener(OrderBookEvent.TradeEvent, fwd)
            self._forwarders.append(fwd)

    def sample(self):
        for tp in self.pairs:
            book = self.exchange.order_books[tp]
            empty = next(iter(book.bid_entries()), None) is None or next(iter(book.ask_entries()), None) is None
            self.stats[tp].sample(empty)

    # ------------------------------------------------------------ rendering

    def header(self) -> Text:
        up = int(time.time() - self.start)
        status = self.exchange.order_book_tracker.data_source.last_status
        health = status.get("ALL", "HEALTH_STATE_HEALTHY").replace("HEALTH_STATE_", "").lower()
        t = Text()
        t.append("flint", style="bold")
        t.append("  mainnet  ", style=DIM)
        t.append("read-only, via the Hummingbot connector", style=DIM)
        t.append(f"   up {up // 60:02d}:{up % 60:02d}", style=DIM)
        t.append("   venue ", style=DIM)
        t.append(health, style="bold" if health == "healthy" else f"bold {WARN}")
        return t

    def market(self, tp: str) -> Table:
        book = self.exchange.order_books[tp]
        bids = [(e.price, e.amount) for e in book.bid_entries()][: self.depth]
        asks = [(e.price, e.amount) for e in book.ask_entries()][: self.depth]
        dec = price_decimals([p for p, _ in bids + asks])
        st = self.stats[tp]

        if bids and asks:
            mid = (bids[0][0] + asks[0][0]) / 2
            spread = f"{(asks[0][0] - bids[0][0]) / mid * 1e4:.1f} bps"
        else:
            spread = "—"
        empty_style = WARN if st.empty_pct >= 1 else DIM

        title = Text()
        title.append(f"{tp:<12}", style="bold")
        title.append(f"{spread:>9}", style="")
        title.append(f"   empty {st.empty_pct:4.1f}%", style=empty_style)
        title.append(f" ×{st.episodes}", style=DIM)

        t = Table(box=box.SIMPLE_HEAD, show_edge=False, pad_edge=False, title=title, title_justify="left",
                  header_style=DIM, expand=False, padding=(0, 1))
        t.add_column("size", justify="right", width=12)
        t.add_column("bid", justify="right", width=11, style=BID)
        t.add_column("ask", justify="left", width=11, style=ASK)
        t.add_column("size", justify="right", width=12)
        for i in range(self.depth):
            b = bids[i] if i < len(bids) else None
            a = asks[i] if i < len(asks) else None
            t.add_row(
                fmt_size(b[1]) if b else "",
                fmt_price(b[0], dec) if b else ("·" if i == 0 else ""),
                fmt_price(a[0], dec) if a else ("·" if i == 0 else ""),
                fmt_size(a[1]) if a else "",
            )
        return t

    def tape(self):
        t = Table(box=box.SIMPLE_HEAD, show_edge=False, pad_edge=False, header_style=DIM, padding=(0, 1),
                  title=Text("trades", style="bold"), title_justify="left")
        t.add_column("time", style=DIM, width=8)
        t.add_column("market", width=12)
        t.add_column("taker", width=5)
        t.add_column("price", justify="right", width=12)
        t.add_column("size", justify="right", width=12)
        if not self.trades:
            return Group(Text("trades", style="bold"), Text("no public trades on these markets yet", style=DIM))
        for ts, tp, side, price, amount in self.trades:
            style = BID if side is TradeType.BUY else ASK
            t.add_row(time.strftime("%H:%M:%S", time.localtime(ts)), tp,
                      Text("buy" if side is TradeType.BUY else "sell", style=style),
                      f"{price:.8g}", fmt_size(amount))
        return t

    def render(self) -> Group:
        grid = Table.grid(padding=(1, 4))
        cols = 2
        for _ in range(cols):
            grid.add_column()
        markets = [self.market(tp) for tp in self.pairs]
        for i in range(0, len(markets), cols):
            row = markets[i:i + cols]
            grid.add_row(*row, *([""] * (cols - len(row))))
        footer = Text("\nempty = time with no bid or no ask since start, ×n = times it emptied.  ctrl-c quits.",
                      style=DIM)
        return Group(self.header(), Text(""), grid, self.tape(), footer)


class _CountErrors(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.ERROR)
        self.count = 0

    def emit(self, record):
        self.count += 1


def short_id(oid) -> str:
    return "…" + str(oid)[-9:]


def side_word(side: TradeType) -> str:
    return "bid" if side is TradeType.BUY else "ask"


PMM_DEFAULTS = {
    "market": "USDT-USDC", "bid_spread": 0, "ask_spread": 0, "minimum_spread": -100, "order_amount": 100,
    "order_refresh_time": 10, "max_order_age": 1800, "order_refresh_tolerance_pct": 0, "filled_order_delay": 10,
    "order_levels": 1, "order_level_amount": 0, "order_level_spread": 1, "order_optimization_enabled": True,
    "inventory_skew_enabled": False, "inventory_target_base_pct": 50, "inventory_range_multiplier": 1,
    "hanging_orders_enabled": False, "ping_pong_enabled": False,
}


def load_pmm_config(path: str) -> dict:
    """Read a stock Hummingbot pure_market_making config file (conf_*.yml)."""
    import yaml
    with open(path) as f:
        raw = yaml.safe_load(f) or {}
    if raw.get("strategy") != "pure_market_making":
        raise SystemExit(f"{path}: strategy is {raw.get('strategy')!r}; this view runs pure_market_making configs.")
    exchange = str(raw.get("exchange") or "")
    if not exchange.startswith("flint"):
        raise SystemExit(
            f"\n  {path} targets exchange: {exchange}\n\n"
            f"  To run it on Flint, change two lines and nothing else:\n"
            f"      exchange: {exchange}   ->   exchange: flint\n"
            f"      market:   {raw.get('market')}   ->   market:   <the Flint market, e.g. USDT-USDC>\n")
    cfg = dict(PMM_DEFAULTS)
    cfg.update({k: v for k, v in raw.items() if v is not None and k in PMM_DEFAULTS})
    cfg["source"] = path
    return cfg


def pmm_params(cfg: dict) -> dict:
    """Same conversions as hummingbot/strategy/pure_market_making/start.py (percent -> fraction)."""
    pct = 100
    return dict(
        bid_spread=Decimal(str(cfg["bid_spread"])) / pct, ask_spread=Decimal(str(cfg["ask_spread"])) / pct,
        minimum_spread=Decimal(str(cfg["minimum_spread"])) / pct, order_amount=Decimal(str(cfg["order_amount"])),
        order_refresh_time=float(cfg["order_refresh_time"]), max_order_age=float(cfg["max_order_age"]),
        order_refresh_tolerance_pct=Decimal(str(cfg["order_refresh_tolerance_pct"])) / pct,
        filled_order_delay=float(cfg["filled_order_delay"]), order_levels=int(cfg["order_levels"]),
        order_level_amount=Decimal(str(cfg["order_level_amount"])),
        order_level_spread=Decimal(str(cfg["order_level_spread"])) / pct,
        order_optimization_enabled=bool(cfg["order_optimization_enabled"]),
        inventory_skew_enabled=bool(cfg["inventory_skew_enabled"]),
        inventory_target_base_pct=Decimal(str(cfg["inventory_target_base_pct"])) / pct,
        inventory_range_multiplier=Decimal(str(cfg["inventory_range_multiplier"])),
        hanging_orders_enabled=bool(cfg["hanging_orders_enabled"]), ping_pong_enabled=bool(cfg["ping_pong_enabled"]),
    )


class StrategyView:
    """Stock pure_market_making -> real FlintExchange -> simulated Flint account."""

    def __init__(self, cfg: dict, depth: int, synthetic_taker: float = 0.0):
        self.cfg = cfg
        self.pair = cfg["market"]
        self.base, self.quote = self.pair.split("-")
        self.amount = Decimal(str(cfg["order_amount"]))
        self.refresh = float(cfg["order_refresh_time"])
        self.depth = depth
        pair = self.pair
        self.start = time.time()
        self.last_mid = None
        self.book_stats = Stats()
        self.errors = _CountErrors()
        clock_logger = logging.getLogger("hummingbot.core.clock")
        clock_logger.addHandler(self.errors)
        clock_logger.setLevel(logging.ERROR)
        clock_logger.propagate = False

        self.state = SimState()
        self.synthetic_taker = synthetic_taker
        self.start_balances = {self.base: Decimal("5000"), self.quote: Decimal("5000")}
        self.state.balances = dict(self.start_balances)
        self.service = SimMakerService(self.state)
        self.exchange = FlintExchange(trading_pairs=[pair], trading_required=True,
                                      quoting_backend=SimQuotingBackend(self.state), maker_client=self.service)
        self.engine = FillEngine(self.state, self.service, self.exchange, pair, synthetic_taker)
        self.strategy = PureMarketMakingStrategy()
        self.clock = Clock(ClockMode.REALTIME, tick_size=1.0)
        self._forwarders = []

    async def prepare(self):
        """Load Flint's market list so the simulated account uses Flint's real spot ids."""
        market = (await self.exchange.ensure_markets()).market(self.pair)
        self.state.spot_ids = {self.base: market.base.spot_id, self.quote: market.quote.spot_id}
        self.strategy.init_params(
            market_info=MarketTradingPairTuple(self.exchange, self.pair, self.base, self.quote),
            **pmm_params(self.cfg),
        )
        self.clock.add_iterator(self.exchange)
        self.clock.add_iterator(self.strategy)

    def attach(self):
        fwd = EventForwarder(self.engine.on_public_trade)
        self.exchange.order_books[self.pair].add_listener(OrderBookEvent.TradeEvent, fwd)
        self._forwarders.append(fwd)

    def step(self):
        self.engine.step()
        book = self.exchange.order_books[self.pair]
        empty = next(iter(book.bid_entries()), None) is None or next(iter(book.ask_entries()), None) is None
        self.book_stats.sample(empty)

    # --- panels -----------------------------------------------------------------

    def ladder(self) -> Table:
        book = self.exchange.order_books[self.pair]
        bids = [(e.price, e.amount) for e in book.bid_entries()]
        asks = [(e.price, e.amount) for e in book.ask_entries()]
        if bids and asks:
            self.last_mid = (bids[0][0] + asks[0][0]) / 2
        ours = [(float(o.price), float(o.quantity), o.is_buy) for o in self.strategy.active_orders]
        rows_ask = sorted([(p, s, False) for p, s in asks[: self.depth]] +
                          [(p, s, True) for p, s, buy in ours if not buy], key=lambda r: -r[0])
        rows_bid = sorted([(p, s, False) for p, s in bids[: self.depth]] +
                          [(p, s, True) for p, s, buy in ours if buy], key=lambda r: -r[0])
        dec = price_decimals([r[0] for r in rows_ask + rows_bid] or [1.0])

        t = Table(box=box.SIMPLE_HEAD, show_edge=False, pad_edge=False, header_style=DIM, padding=(0, 1),
                  title=Text(f"{self.pair} on Flint, live", style="bold"), title_justify="left")
        t.add_column("", width=5)
        t.add_column("price", justify="right", width=12)
        t.add_column("size", justify="right", width=10)
        t.add_column("", width=10)

        def add(rows, color):
            if not rows:
                t.add_row("", Text("no quotes", style=WARN), "", "")
            for price, size, mine in rows:
                if mine:
                    t.add_row(Text("you", style=f"bold {color}"), Text(fmt_price(price, dec), style=f"bold {color}"),
                              Text(fmt_size(size), style="bold"), Text("◂ yours", style=color))
                else:
                    t.add_row(Text("flint", style=DIM), Text(fmt_price(price, dec), style=color), fmt_size(size), "")

        add(rows_ask, ASK)
        if bids and asks:
            spread = (asks[0][0] - bids[0][0]) / self.last_mid * 1e4
            t.add_row("", Text(fmt_price(self.last_mid, dec), style="bold"), Text(f"{spread:.1f} bps", style=DIM),
                      Text("mid/spread", style=DIM))
        else:
            t.add_row("", Text("—", style=WARN), "", Text("side empty", style=WARN))
        add(rows_bid, BID)
        return t

    def panel(self) -> Table:
        st, ex = self.state, self.exchange
        up = int(time.time() - self.start)
        t = Table.grid(padding=(0, 2))
        t.add_column(style=DIM, width=13)
        t.add_column()

        t.add_row(Text("strategy", style=HEAD), Text("pure_market_making", style="bold"))
        t.add_row("", Text("Hummingbot's stock strategy, unmodified", style=DIM))
        c = self.cfg
        if c["order_optimization_enabled"] and not c["bid_spread"] and not c["ask_spread"]:
            where = "1 tick inside Flint's best"
        else:
            where = f"bid -{c['bid_spread']}% / ask +{c['ask_spread']}% from mid"
        t.add_row("settings", f"{where} · {self.amount:,} {self.base} · every {self.refresh:.0f}s")
        if c.get("source"):
            t.add_row("config", Text(f"{c['source']}  (stock Hummingbot file)", style=DIM))
        t.add_row("running", f"{up // 60:02d}:{up % 60:02d}")
        bal = {a: ex.get_balance(a) for a in (self.base, self.quote)}
        inv = Text()
        for a in (self.base, self.quote):
            d = bal[a] - self.start_balances[a]
            inv.append(f"{a.lower()} {fmt_size(float(bal[a]))} ")
            inv.append(f"({'+' if d >= 0 else ''}{fmt_size(float(d))})  ", style=DIM)
        t.add_row("inventory", inv)
        if self.last_mid:
            mid = Decimal(str(self.last_mid))
            pnl = ((bal[self.base] - self.start_balances[self.base]) * mid
                   + bal[self.quote] - self.start_balances[self.quote])
            p = Text(f"{'+' if pnl >= 0 else ''}{pnl:.4f} {self.quote}",
                     style=BID if pnl > 0 else ASK if pnl < 0 else "")
            p.append("  vs holding, at mid", style=DIM)
            t.add_row("p&l", p)

        t.add_row("", "")
        t.add_row(Text("connector", style=HEAD), Text("what this code sent to Flint", style=DIM))
        txs = [x for x in st.transactions if x.ops]
        n_ops = sum(len(x.ops) for x in txs)
        tx = Text(f"{len(txs)} for {n_ops} order ops")
        if txs:
            tx.append(f"  ({n_ops / len(txs):.1f} per tx)", style=DIM)
        t.add_row("transactions", tx)
        ids = [op.client_order_id for x in st.transactions if x.outcome is Outcome.LANDED
               for op in x.ops if op.kind is OpKind.PLACE]
        mono = all(a < b for a, b in zip(ids, ids[1:]))
        idt = Text("strictly increasing ✓" if mono else "NOT increasing ✗", style=BID if mono else f"bold {ASK}")
        if ids:
            idt.append(f"  last {short_id(ids[-1])}", style=DIM)
        t.add_row("order ids", idt)
        counts = ex.fill_attribution_counts
        ft = Text(f"{len(st.fills)}", style=f"bold {WARN}" if st.fills else "")
        ft.append(f"  matched by decoded tx {counts['decoded']}, by price {counts['price_match']}, "
                  f"unmatched {counts['unattributed']}", style=DIM)
        t.add_row("fills", ft)
        t.add_row("unknown tx", Text(f"{ex.unknown_outcome_count}", style=WARN if ex.unknown_outcome_count else ""))
        t.add_row("expired", f"{ex.expired_order_count}")

        t.add_row("", "")
        t.add_row(Text("flint's book", style=HEAD), "")
        bs = self.book_stats
        e = Text(f"{bs.empty_pct:.1f}% of the time", style=WARN if bs.empty_pct >= 1 else "")
        e.append(f"  ({bs.episodes}× a side went empty)", style=DIM)
        t.add_row("empty side", e)
        sk = Text(str(self.errors.count), style=WARN if self.errors.count else "")
        sk.append("  ticks the stock strategy could not price", style=DIM)
        t.add_row("skipped ticks", sk)
        return t

    def log(self) -> Group:
        entries = []
        for x in self.state.transactions[-12:]:
            if not x.ops:
                line = Text(time.strftime("%H:%M:%S  ", time.localtime(x.ts)), style=DIM)
                line.append(f"tx #{x.number:<4}", style="bold")
                line.append("cancel_all on start (clears orders left by a previous run)", style=DIM)
                entries.append((x.ts, line))
                continue
            line = Text(time.strftime("%H:%M:%S  ", time.localtime(x.ts)), style=DIM)
            line.append(f"tx #{x.number:<4}", style="bold")
            for i, op in enumerate(x.ops):
                if i:
                    line.append(", ", style=DIM)
                color = BID if op.side is TradeType.BUY else ASK
                if op.kind is OpKind.CANCEL:
                    line.append(f"cancel {side_word(op.side)} {short_id(op.client_order_id)}", style=DIM)
                else:
                    line.append(f"place {side_word(op.side)} ", style=color)
                    line.append(f"{fmt_size(float(op.size))} @ {float(op.price):.9g}")
            ok = x.outcome is Outcome.LANDED
            line.append("  → landed" if ok else f"  → {x.outcome.value}: {x.reason}", style=DIM if ok else WARN)
            entries.append((x.ts, line))
        for f in self.state.fills[-6:]:
            line = Text(time.strftime("%H:%M:%S  ", time.localtime(f.ts)), style=DIM)
            line.append("FILL     ", style=f"bold {WARN}")
            line.append(f"{side_word(f.side)} ", style=BID if f.side is TradeType.BUY else ASK)
            line.append(f"{fmt_size(float(f.size))} @ {float(f.price):.9g}  order {short_id(f.client_order_id)}")
            line.append(f"  {f.cause}", style=WARN if "synthetic" in f.cause else DIM)
            entries.append((f.ts + 1e-6, line))
        entries.sort(key=lambda e: -e[0])
        lines = [e[1] for e in entries[:9]] or [Text("waiting for the first transaction…", style=DIM)]
        return Group(Text("connector log", style="bold"), *lines)

    def render(self) -> Group:
        header = Text()
        header.append("flint", style="bold")
        header.append("   mainnet data · real connector code · ", style=DIM)
        header.append("simulated", style="bold")
        header.append(" account, nothing on-chain", style=DIM)
        if self.synthetic_taker:
            header.append(" · synthetic takers", style=WARN)
        top = Table.grid(padding=(0, 5))
        top.add_column()
        top.add_column()
        top.add_row(self.ladder(), self.panel())
        how = ("fills: real Flint takers or book moves through your price"
               + (f", plus a synthetic taker every {self.synthetic_taker:.0f}s" if self.synthetic_taker else "")
               + ".  ctrl-c quits.")
        footer = Text(how, style=DIM)
        return Group(header, Text(""), top, Text(""), self.log(), Text(""), footer)


async def wait_ready(is_ready, console, what):
    with console.status(f"connecting to Flint mainnet ({what})…"):
        t0 = time.time()
        while not is_ready():
            if time.time() - t0 > 30:
                raise SystemExit("order books did not load within 30s")
            await asyncio.sleep(0.2)


async def run_books(pairs: List[str], depth: int):
    console = Console()
    exchange = FlintExchange(trading_pairs=pairs, trading_required=False)
    await exchange.start_network()
    try:
        await wait_ready(lambda: exchange.order_book_tracker.ready, console, ", ".join(pairs))
        view = View(exchange, pairs, depth)
        view.attach_trade_listeners()
        with Live(themed(view.render()), console=console, screen=True, refresh_per_second=4) as live:
            last_draw = 0.0
            while True:
                view.sample()
                if time.time() - last_draw >= 0.25:
                    live.update(themed(view.render()))
                    last_draw = time.time()
                await asyncio.sleep(SAMPLE_SECONDS)
    finally:
        await exchange.stop_network()


async def run_strategy(cfg: dict, depth: int, synthetic_taker: float):
    console = Console()
    pair = cfg["market"]
    view = StrategyView(cfg, depth, synthetic_taker)
    SESSION.append(view)
    await view.prepare()
    with view.clock:
        clock_task = asyncio.ensure_future(view.clock.run())
        try:
            await wait_ready(lambda: view.exchange.ready, console, pair)
            view.attach()
            with Live(themed(view.render()), console=console, screen=True, refresh_per_second=4) as live:
                last_draw = 0.0
                while True:
                    view.step()
                    if time.time() - last_draw >= 0.25:
                        live.update(themed(view.render()))
                        last_draw = time.time()
                    await asyncio.sleep(SAMPLE_SECONDS)
        finally:
            clock_task.cancel()


class XemmView:
    """Stock cross_exchange_market_making: quote on Flint (real connector, simulated
    account), hedge every fill on another exchange's live book (Hummingbot paper)."""

    def __init__(self, pair: str, taker_name: str, amount: Decimal, min_profitability: Decimal, depth: int,
                 synthetic_taker: float):
        from verify_strategies import build_xemm
        self.pair, self.taker_name, self.depth = pair, taker_name, depth
        self.base, self.quote = pair.split("-")
        self.amount, self.min_profitability, self.synthetic_taker = amount, min_profitability, synthetic_taker
        self.start = time.time()
        self.book_stats = Stats()
        self.errors = _CountErrors()
        for name in ("hummingbot.core.clock", "hummingbot.core.utils.async_utils", "hummingbot.strategy"):
            lg = logging.getLogger(name)
            lg.addHandler(self.errors)
            lg.setLevel(logging.ERROR)
            lg.propagate = False

        self.state = SimState()
        self.start_flint = {self.base: Decimal("5000"), self.quote: Decimal("5000")}
        self.state.balances = dict(self.start_flint)
        self.service = SimMakerService(self.state)
        self.exchange = FlintExchange(trading_pairs=[pair], trading_required=True,
                                      quoting_backend=SimQuotingBackend(self.state), maker_client=self.service)
        self.engine = FillEngine(self.state, self.service, self.exchange, pair, synthetic_taker)
        self.taker = create_paper_trade_market(taker_name, [pair])
        self.start_taker = {self.base: Decimal("5000"), self.quote: Decimal("5000")}
        for a, b in self.start_taker.items():
            self.taker.set_balance(a, b)
        self.hedges: List[tuple] = []
        f = SourceInfoEventForwarder(lambda tag, m, ev: self.hedges.append(
            (time.time(), ev.trade_type, Decimal(str(ev.amount)), Decimal(str(ev.price)))))
        self.taker.add_listener(MarketEvent.OrderFilled, f)
        self._forwarders = [f]
        self._build_xemm = build_xemm
        self.clock = Clock(ClockMode.REALTIME, tick_size=1.0)

    async def prepare(self):
        market = (await self.exchange.ensure_markets()).market(self.pair)
        self.state.spot_ids = {self.base: market.base.spot_id, self.quote: market.quote.spot_id}
        self.strategy = self._build_xemm(self.exchange, self.taker, self.pair,
                                         amount=self.amount, min_profitability=self.min_profitability,
                                         taker_name=self.taker_name)
        for it in (self.exchange, self.taker, self.strategy):
            self.clock.add_iterator(it)

    @property
    def ready(self):
        return self.exchange.ready and self.taker.ready

    def attach(self):
        fwd = EventForwarder(self.engine.on_public_trade)
        self.exchange.order_books[self.pair].add_listener(OrderBookEvent.TradeEvent, fwd)
        self._forwarders.append(fwd)

    def step(self):
        self.engine.step()
        book = self.exchange.order_books[self.pair]
        empty = next(iter(book.bid_entries()), None) is None or next(iter(book.ask_entries()), None) is None
        self.book_stats.sample(empty)

    def _ladder(self, title: str, book, ours, depth: int) -> Table:
        bids = [(e.price, e.amount) for e in book.bid_entries()]
        asks = [(e.price, e.amount) for e in book.ask_entries()]
        rows_ask = sorted([(p, s, False) for p, s in asks[:depth]] + [(p, s, True) for p, s, b in ours if not b],
                          key=lambda r: -r[0])
        rows_bid = sorted([(p, s, False) for p, s in bids[:depth]] + [(p, s, True) for p, s, b in ours if b],
                          key=lambda r: -r[0])
        dec = min(price_decimals([r[0] for r in rows_ask + rows_bid] or [1.0]), 7)
        t = Table(box=box.SIMPLE_HEAD, show_edge=False, pad_edge=False, header_style=DIM, padding=(0, 1),
                  title=Text(title, style="bold"), title_justify="left")
        t.add_column("", width=4)
        t.add_column("price", justify="right", width=10)
        t.add_column("size", justify="right", width=10)

        def add(rows, color):
            if not rows:
                t.add_row("", Text("no quotes", style=WARN), "")
            for p, s, mine in rows:
                if mine:
                    t.add_row(Text("you", style=f"bold {color}"), Text(fmt_price(p, dec), style=f"bold {color}"),
                              Text(fmt_size(s), style="bold"))
                else:
                    t.add_row("", Text(fmt_price(p, dec), style=color), fmt_size(s))
        add(rows_ask, ASK)
        if bids and asks:
            mid = (bids[0][0] + asks[0][0]) / 2
            t.add_row("", Text(fmt_price(mid, dec), style="bold"),
                      Text(f"{(asks[0][0] - bids[0][0]) / mid * 1e4:.1f} bps", style=DIM))
        else:
            t.add_row("", Text("—", style=WARN), Text("side empty", style=WARN))
        add(rows_bid, BID)
        return t

    def panel(self) -> Table:
        st, ex, tk = self.state, self.exchange, self.taker
        up = int(time.time() - self.start)
        t = Table.grid(padding=(0, 2))
        t.add_column(style=DIM, width=13, no_wrap=True)
        t.add_column()
        t.add_row(Text("strategy", style=HEAD), Text("cross_exchange_market_making", style="bold"))
        t.add_row("", Text("Hummingbot's stock strategy, unmodified", style=DIM))
        t.add_row("settings", f"make on flint, hedge on {self.taker_name} · min profit {self.min_profitability}%")
        t.add_row("running", f"{up // 60:02d}:{up % 60:02d}")
        t.add_row("", "")
        t.add_row("flint fills", Text(f"{len(st.fills)}", style=f"bold {WARN}" if st.fills else ""))
        t.add_row("hedges", Text(f"{len(self.hedges)} on {self.taker_name}",
                                 style=f"bold {WARN}" if self.hedges else ""))
        net = (ex.get_balance(self.base) - self.start_flint[self.base]) + \
              (tk.get_balance(self.base) - self.start_taker[self.base])
        t.add_row("net position", Text(f"{'+' if net >= 0 else ''}{fmt_size(float(net))} {self.base}",
                                       style=BID if net == 0 else WARN))
        t.add_row("", Text("flint + hedge venue; 0 means fully hedged", style=DIM))
        pnl = (ex.get_balance(self.quote) - self.start_flint[self.quote]) + \
              (tk.get_balance(self.quote) - self.start_taker[self.quote])
        t.add_row("quote p&l", Text(f"{'+' if pnl >= 0 else ''}{pnl:.4f} {self.quote}",
                                    style=BID if pnl > 0 else ASK if pnl < 0 else ""))
        t.add_row("", "")
        counts = ex.fill_attribution_counts
        t.add_row(Text("connector", style=HEAD), "")
        txs = [x for x in st.transactions if x.ops]
        t.add_row("transactions", f"{len(txs)} for {sum(len(x.ops) for x in txs)} order ops")
        t.add_row("fills matched", f"decoded tx {counts['decoded']} · price {counts['price_match']} · "
                                   f"unmatched {counts['unattributed']}")
        t.add_row("", "")
        t.add_row(Text("flint's book", style=HEAD), "")
        bs = self.book_stats
        t.add_row("empty side", Text(f"{bs.empty_pct:.1f}% of the time ({bs.episodes}×)",
                                     style=WARN if bs.empty_pct >= 1 else ""))
        sk = Text(str(self.errors.count), style=WARN if self.errors.count else "")
        sk.append("  Hummingbot bug on an empty Flint book side", style=DIM)
        t.add_row("skipped ticks", sk)
        return t

    def log(self) -> Group:
        entries = []
        for f in self.state.fills[-8:]:
            line = Text(time.strftime("%H:%M:%S  ", time.localtime(f.ts)), style=DIM)
            line.append("flint fill ", style=f"bold {WARN}")
            line.append(f"{side_word(f.side)} ", style=BID if f.side is TradeType.BUY else ASK)
            line.append(f"{fmt_size(float(f.size))} @ {float(f.price):.6f}")
            line.append(f"  order {short_id(f.client_order_id)}", style=DIM)
            if "synthetic" in f.cause:
                line.append("  synthetic taker", style=WARN)
            entries.append((f.ts, line))
        for ts, side, amount, price in self.hedges[-8:]:
            line = Text(time.strftime("%H:%M:%S  ", time.localtime(ts)), style=DIM)
            line.append(f"hedge on {self.taker_name} ", style="bold")
            line.append(f"{'buy' if side is TradeType.BUY else 'sell'} ", style=BID if side is TradeType.BUY else ASK)
            line.append(f"{fmt_size(float(amount))} @ {float(price):.6f}")
            entries.append((ts + 1e-6, line))
        entries.sort(key=lambda e: -e[0])
        lines = [e[1] for e in entries[:8]] or [Text("waiting for a fill on Flint…", style=DIM)]
        return Group(Text("fills and hedges", style="bold"), *lines)

    def render(self) -> Group:
        header = Text()
        header.append("flint", style="bold")
        header.append(f"   make on Flint (live book, real connector, simulated account) · hedge on "
                      f"{self.taker_name} (live book, paper)", style=DIM)
        if self.synthetic_taker:
            header.append(" · synthetic takers", style=WARN)
        ours = [(float(o.price), float(o.quantity), o.is_buy) for _, o, _ in self.strategy.active_maker_limit_orders]
        grid = Table.grid(padding=(0, 4))
        for _ in range(3):
            grid.add_column()
        grid.add_row(self._ladder(f"{self.pair} on Flint", self.exchange.order_books[self.pair], ours, self.depth),
                     self._ladder(f"{self.pair} on {self.taker_name}", self.taker.get_order_book(self.pair), [],
                                  self.depth),
                     self.panel())
        footer = Text("nothing is sent on-chain or to the hedge venue.  ctrl-c quits.", style=DIM)
        return Group(header, Text(""), grid, Text(""), self.log(), Text(""), footer)


async def run_xemm(pair: str, taker: str, amount: Decimal, min_profitability: Decimal, depth: int,
                   synthetic_taker: float):
    console = Console()
    view = XemmView(pair, taker, amount, min_profitability, depth, synthetic_taker)
    SESSION.append(view)
    await view.prepare()
    with view.clock:
        clock_task = asyncio.ensure_future(view.clock.run())
        try:
            await wait_ready(lambda: view.ready, console, f"{pair} on flint and {taker}")
            view.attach()
            with Live(themed(view.render()), console=console, screen=True, refresh_per_second=4) as live:
                last_draw = 0.0
                while True:
                    view.step()
                    if time.time() - last_draw >= 0.25:
                        live.update(themed(view.render()))
                        last_draw = time.time()
                    await asyncio.sleep(SAMPLE_SECONDS)
        finally:
            clock_task.cancel()


SESSION: list = []  # views run in this process, for the summary printed on quit
REPO_URL = "github.com/Bharath-K-Shetty/flint-hummingbot-connector"


def session_summary() -> List[Text]:
    """One line per view run: what the connector did, for the shell after quitting."""
    lines = []
    for view in SESSION:
        if isinstance(view, StrategyView):
            c = view.exchange.fill_attribution_counts
            txs = [x for x in view.state.transactions if x.ops]
            ok = all(view.exchange.get_balance(a) == view.state.balances[a] for a in (view.base, view.quote))
            lines.append(Text.assemble(
                ("  market making  ", HEAD), (f"{view.pair}  ", CREAM),
                (f"{len(txs)} txs · {len(view.state.fills)} fills, {c['decoded']} matched by decoded tx · ", ASH),
                ("balances reconcile ✓" if ok else "balances differ ✗", BID if ok else ASK)))
        elif isinstance(view, XemmView):
            net = (view.exchange.get_balance(view.base) - view.start_flint[view.base]) + \
                  (view.taker.get_balance(view.base) - view.start_taker[view.base])
            lines.append(Text.assemble(
                ("  make + hedge   ", HEAD), (f"{view.pair}  ", CREAM),
                (f"{len(view.state.fills)} Flint fills · {len(view.hedges)} hedged on {view.taker_name} · ", ASH),
                (f"net {net:+.2f} {view.base}", BID if net == 0 else ASK)))
    return lines


def run_args(argv: List[str]):
    p = argparse.ArgumentParser()
    p.add_argument("--view", choices=["strategy", "xemm", "books"], default="strategy")
    p.add_argument("--taker", default="gate_io", help="xemm view: hedge venue (Hummingbot paper mode)")
    p.add_argument("--min-profitability", type=Decimal, default=Decimal("0.1"), help="xemm view: percent")
    p.add_argument("--config", metavar="CONF_YML",
                   help="strategy view: a stock Hummingbot pure_market_making config file to run")
    p.add_argument("--pair", default="USDT-USDC", help="strategy view without --config: market to quote")
    p.add_argument("--amount", type=Decimal, default=Decimal("100"))
    p.add_argument("--synthetic-taker", type=float, default=0.0, metavar="SECONDS",
                   help="strategy view: add a labelled synthetic taker trade every SECONDS (0 = real flow only)")
    p.add_argument("--refresh", type=float, default=10.0)
    p.add_argument("--pairs", nargs="+", default=["USDT-USDC", "WIF-USDC", "EURC-USDC",
                                                  "RENDER-USDC", "GRASS-USDC", "USDE-USDC"],
                   help="books view: markets to show")
    p.add_argument("--depth", type=int, default=None)
    a = p.parse_args(argv)
    try:
        if a.view == "books":
            asyncio.run(run_books(a.pairs, a.depth or 4))
        elif a.view == "xemm":
            pair = a.pair if a.pair != "USDT-USDC" else "WIF-USDC"
            amount = a.amount if a.amount != Decimal("100") else Decimal("500")
            asyncio.run(run_xemm(pair, a.taker, amount, a.min_profitability, a.depth or 4, a.synthetic_taker))
        else:
            if a.config:
                cfg = load_pmm_config(a.config)
            else:
                cfg = dict(PMM_DEFAULTS, market=a.pair, order_amount=a.amount, order_refresh_time=a.refresh,
                           filled_order_delay=a.refresh)
            asyncio.run(run_strategy(cfg, a.depth or 5, a.synthetic_taker))
    except KeyboardInterrupt:
        pass


def launcher():
    """Start screen: logo, live venue status, and a menu. ctrl-c in a view comes back here;
    q prints what the connector did this session."""
    import os
    from pathlib import Path

    from flint_banner import splash

    from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange as _FE

    console = Console()
    markets, latency, error = None, None, ""
    try:
        async def probe():
            ex = _FE(trading_pairs=[], trading_required=False)
            await ex.refresh_markets()  # first call pays DNS and TLS setup; time the warm one
            t0 = time.time()
            n = len(await ex.refresh_markets())
            return n, (time.time() - t0) * 1000
        markets, latency = asyncio.run(probe())
    except Exception as e:  # show the screen anyway, with the error in the status line
        error = type(e).__name__
    config = Path(__file__).resolve().parent.parent / "demo" / "conf_pmm_flint.yml"
    # From a git checkout, run the repo's stock config file; when installed as a tool, the same
    # settings are built in (PMM_DEFAULTS mirrors demo/conf_pmm_flint.yml).
    pmm = ["--config", str(config)] if config.exists() else []
    synthetic = [] if os.environ.get("FLINT_REAL_FLOW_ONLY") else ["--synthetic-taker", "15"]
    choices = {"1": pmm + synthetic, "2": ["--view", "xemm"] + synthetic, "3": ["--view", "books"]}
    while True:
        console.clear()
        console.print(themed(splash(markets, latency, error, show_prompt=False)), end="")
        console.show_cursor(True)
        console.file.write("\x1b[2A")  # draw the prompt over the last lines of the themed screen
        try:
            choice = console.input(Text.assemble(("  › ", f"bold {ASK}"), ("choose 1, 2 or 3, q to quit: ", DIM)))
        except (KeyboardInterrupt, EOFError):
            choice = "q"
        choice = choice.strip().lower()
        if choice in ("q", "quit", "exit"):
            break
        if choice in choices:
            console.clear()
            run_args(choices[choice])
    console.clear()
    for line in session_summary():
        console.print(line)
    if SESSION:
        console.print(Text.assemble(("  ", ""), (REPO_URL, f"bold {CREAM}")))


def cli_main():
    """Entry point for the `flint-hummingbot` command."""
    import sys

    logging.basicConfig(level=logging.CRITICAL)  # keep connector logs off the screen
    if len(sys.argv) == 1:
        launcher()
    else:
        run_args(sys.argv[1:])


if __name__ == "__main__":
    cli_main()
