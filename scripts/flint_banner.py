"""Start screen for the Flint terminal views: a block-letter logo with a
gradient and drop shadow, live venue status, and a menu."""
from typing import List, Optional, Tuple

from rich import box
from rich.console import Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

# 7-row block glyphs, drawn on a grid. '#' is a filled cell.
GLYPHS = {
    "F": ["#######", "##     ", "##     ", "###### ", "##     ", "##     ", "##     "],
    "L": ["##     ", "##     ", "##     ", "##     ", "##     ", "##     ", "#######"],
    "I": ["######", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "  ##  ", "######"],
    "N": ["##   ##", "###  ##", "#### ##", "## ####", "##  ###", "##   ##", "##   ##"],
    "T": ["########", "   ##   ", "   ##   ", "   ##   ", "   ##   ", "   ##   ", "   ##   "],
}
GAP = 2
PX = 2  # terminal cells are about twice as tall as wide: 2 columns per logo pixel makes it square

# Spark gradient: ember -> gold, the colours of a struck flint.
from flint_theme import ASH, EMBER, EMBER_300, EMBER_400, INK, NEG, POS, SAND, SLATE, rgb  # noqa: E402

# Flint's ember ramp into sand, left to right.
STOPS = [rgb(EMBER), rgb(EMBER_400), rgb(EMBER_300), rgb(SAND)]
SHADOW_DIM = 0.32
BG = rgb(INK)


def _lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def _gradient(x: float) -> Tuple[int, int, int]:
    x = min(max(x, 0.0), 1.0) * (len(STOPS) - 1)
    i = min(int(x), len(STOPS) - 2)
    return _lerp(STOPS[i], STOPS[i + 1], x - i)


def _hex(c) -> str:
    return "#%02x%02x%02x" % c


def logo(word: str = "FLINT") -> Text:
    rows = len(next(iter(GLYPHS.values())))
    grid: List[str] = [""] * rows
    for n, ch in enumerate(word):
        for r in range(rows):
            grid[r] += GLYPHS[ch][r] + (" " * GAP if n < len(word) - 1 else "")
    width = len(grid[0])
    filled = {(r, c) for r in range(rows) for c in range(width) if grid[r][c] == "#"}

    out = Text()
    for r in range(rows + 1):
        for c in range(width + 1):
            color = _gradient(c / max(1, width - 1))
            if (r, c) in filled:
                out.append("█" * PX, style=_hex(color))
            elif (r - 1, c - 1) in filled:
                out.append("█" * PX, style=_hex(_lerp(BG, color, SHADOW_DIM)))
            else:
                out.append(" " * PX)
        out.append("\n")
    out.rstrip()
    return out


MENU = [
    ("1", "Market making", "Hummingbot's stock pure_market_making on Flint USDT-USDC"),
    ("2", "Make + hedge", "quote WIF on Flint, hedge every fill on Gate.io"),
    ("3", "Order books", "six Flint markets live: spreads, depth, empty-book time"),
]


def splash(markets: Optional[int] = None, latency_ms: Optional[float] = None, error: str = "",
           show_prompt: bool = True) -> Group:
    gold = _hex(STOPS[-1])
    ember = _hex(STOPS[0])

    title = Text()
    title.append("hummingbot", style="bold")
    title.append("  connector for  ", style=SLATE)
    title.append("flint", style=f"bold {ember}")
    title.append("  · the Solana DEX that merges makers' quotes into one book", style=SLATE)

    tips = Text()
    tips.append("Bring the strategy you already run:\n", style="bold")
    tips.append("1. ", style=gold)
    tips.append("Take your Hummingbot config.\n")
    tips.append("2. ", style=gold)
    tips.append("Set ")
    tips.append("exchange: flint", style=f"bold {gold}")
    tips.append(" and a Flint market.\n")
    tips.append("3. ", style=gold)
    tips.append("Run it. The strategy code doesn't change.")

    status = Text()
    if error:
        status.append("●", style=NEG)
        status.append(f" Flint mainnet unreachable: {error}", style=SLATE)
    elif markets is None:
        status.append("●", style=SLATE)
        status.append(" connecting to Flint mainnet…", style=SLATE)
    else:
        status.append("●", style=POS)
        status.append(f" Flint mainnet · {markets} markets · {latency_ms:.0f} ms", style=SLATE)
        status.append("   simulated maker account · nothing sent on-chain", style=SLATE)

    menu = Table.grid(padding=(0, 2))
    menu.add_column(style=f"bold {gold}")
    menu.add_column(style="bold")
    menu.add_column(style=ASH)
    for key, name, desc in MENU:
        menu.add_row(key, name, desc)

    parts = [Text(""), logo(), Text(""), title, Text(""), tips, Text(""), menu, Text("")]
    if show_prompt:
        prompt = Text()
        prompt.append("› ", style=f"bold {ember}")
        prompt.append("choose 1, 2 or 3   ·   q to quit", style=SLATE)
        parts.append(Panel(prompt, box=box.ROUNDED, border_style=_hex(_lerp(BG, STOPS[1], 0.7)),
                           padding=(0, 1), width=92))
    parts += [status]
    return Group(*parts)
