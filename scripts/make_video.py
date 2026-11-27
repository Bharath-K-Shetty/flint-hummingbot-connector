"""Render the demo video (MP4) straight from the live terminal views.

Frames are drawn from the same rich renderables the terminal shows, so the
video is exactly what `flint_tui.py` displays, with no screen recording.

    .venv/bin/python scripts/make_video.py --out media/flint_hummingbot_demo.mp4

Story: existing Binance config -> 2-line change -> stock pure_market_making on
Flint -> stock cross-exchange market making (make on Flint, hedge on Gate.io).
"""
import os

os.environ.setdefault("GRPC_DNS_RESOLVER", "native")  # see connector/flint/__init__.py

import argparse
import asyncio
import io
import logging
import shutil
import subprocess
import tempfile
import time
from decimal import Decimal
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from rich.console import Console, Group
from rich.syntax import Syntax
from rich.terminal_theme import TerminalTheme
from rich.text import Text

import flint_tui

COLS, ROWS = 132, 30
FONT_SIZE = 22
BG = (24, 25, 31)
FG = (214, 214, 214)
PAD_X, PAD_Y = 36, 30
FONT_REGULAR = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", FONT_SIZE, index=0)
FONT_BOLD = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", FONT_SIZE, index=1)
CHAR_W = FONT_REGULAR.getlength("M")
LINE_H = int(FONT_SIZE * 1.32)
W = int(PAD_X * 2 + CHAR_W * COLS) // 2 * 2
CAPTION_H = 96
H = (int(PAD_Y * 2 + LINE_H * ROWS) + CAPTION_H) // 2 * 2
CAPTION_FONT = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 30, index=1)
CAPTION_BG = (38, 40, 50)
REPO = "github.com/Bharath-K-Shetty/flint-hummingbot-connector"
# Brighter than rich's default ANSI palette, which renders red/green very dark.
THEME = TerminalTheme(BG, FG, [
    (40, 42, 54), (242, 95, 92), (80, 200, 120), (232, 196, 80), (98, 160, 234), (198, 120, 221),
    (86, 182, 194), (214, 214, 214),
], [
    (128, 128, 128), (255, 120, 117), (110, 230, 150), (250, 215, 110), (130, 185, 250), (220, 150, 240),
    (120, 210, 220), (240, 240, 240),
])


class Recorder:
    def __init__(self, workdir: Path, fps: int):
        self.dir = workdir
        self.fps = fps
        self.n = 0
        self.console = Console(width=COLS, file=io.StringIO(), force_terminal=True, color_system="truecolor",
                               legacy_windows=False)

    def draw(self, renderable, caption: str = "") -> Image.Image:
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        if caption:
            d.rectangle([0, H - CAPTION_H, W, H], fill=CAPTION_BG)
            tw = d.textlength(caption, font=CAPTION_FONT)
            d.text(((W - tw) / 2, H - CAPTION_H + (CAPTION_H - 36) / 2), caption, font=CAPTION_FONT,
                   fill=(245, 245, 245))
        lines = self.console.render_lines(renderable, self.console.options.update(width=COLS), pad=False)
        for row, line in enumerate(lines[:ROWS]):
            x = PAD_X
            y = PAD_Y + row * LINE_H
            for seg in line:
                if not seg.text:
                    continue
                style = seg.style
                color = FG
                if style and style.color and not style.color.is_default:
                    tc = style.color.get_truecolor(THEME)
                    color = (tc.red, tc.green, tc.blue)
                font = FONT_BOLD if style and style.bold else FONT_REGULAR
                d.text((x, y), seg.text, font=font, fill=color)
                x += CHAR_W * seg.cell_length
        return img

    def add(self, renderable, seconds: float = 0.0, frames: int = 0, caption: str = ""):
        img = self.draw(renderable, caption)
        count = frames or max(1, int(seconds * self.fps))
        for _ in range(count):
            img.save(self.dir / f"f{self.n:06d}.png")
            self.n += 1

    def encode(self, out: Path):
        out.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([
            "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(self.fps), "-i", str(self.dir / "f%06d.png"),
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "medium", "-crf", "20",
            "-movflags", "+faststart", str(out)], check=True)


def card(title: str, *lines, footer: str = "") -> Group:
    body = [Text(""), Text(""), Text(title, style="bold")]
    body += [Text("")] + [Text(ln) if isinstance(ln, str) else ln for ln in lines]
    if footer:
        body += [Text(""), Text(footer, style="grey50")]
    return Group(*body)


def config_card():
    src = Path("demo/conf_pmm_binance.yml").read_text().splitlines()
    keep = [ln for ln in src if ln.startswith(("strategy:", "exchange:", "market:", "bid_spread:", "ask_spread:",
                                               "order_amount:", "order_refresh_time:", "order_optimization_enabled"))]
    return card("1  An existing Hummingbot strategy config, e.g. for Binance",
                Text("$ cat demo/conf_pmm_binance.yml", style="grey50"), "",
                Syntax("\n".join(keep), "yaml", theme="monokai", background_color="default"),
                Text(""), Text("   ... 40 more stock pure_market_making settings", style="grey50"))


def diff_card():
    diff = Text()
    diff.append("$ diff demo/conf_pmm_binance.yml demo/conf_pmm_flint.yml\n\n", style="grey50")
    diff.append("- exchange: binance\n", style="red")
    diff.append("- market: USDC-USDT\n", style="red")
    diff.append("+ exchange: flint\n", style="green")
    diff.append("+ market: USDT-USDC\n", style="green")
    return card("2  Move it to Flint: change two lines, nothing else", diff,
                Text("No new strategy and no code changes: the Flint connector plugs into Hummingbot "
                     "like any other exchange.", style="grey50"))


def run_card():
    t = Text()
    t.append("$ python scripts/flint_tui.py --config demo/conf_pmm_flint.yml\n\n", style="grey50")
    t.append("Hummingbot's stock pure_market_making, unmodified\n")
    t.append("  -> this connector's real code (order ids, batching, fill matching, balance streams)\n")
    t.append("  -> Flint's live mainnet order book\n")
    t.append("  -> a simulated maker account (Flint maker accounts are issued by Flint; nothing on-chain)\n\n")
    t.append("Real Flint taker flow is thin, so a labelled synthetic taker trades against the quotes "
             "to show fills.", style="yellow")
    return card("3  Run it", t, footer="playback 2× speed")


def xemm_card():
    t = Text()
    t.append("$ python scripts/flint_tui.py --view xemm --pair WIF-USDC --taker gate_io\n\n", style="grey50")
    t.append("Hummingbot's stock cross_exchange_market_making, unmodified:\n")
    t.append("quote WIF on Flint, and hedge every Flint fill on Gate.io's live book (Hummingbot paper mode).\n")
    return card("4  How a professional maker would run Flint: make there, hedge elsewhere", t,
                footer="playback 2× speed")


def end_card(findings):
    t = Text()
    t.append("Ran with Hummingbot's stock strategies, unmodified, on Flint's live book:\n", style="bold")
    for f in findings:
        t.append(f"  · {f}\n")
    t.append("\nSimulated maker account and labelled synthetic takers; nothing sent on-chain.\n", style="grey50")
    t.append("Next: real orders on a Flint devnet maker account.\n", style="yellow")
    t.append(f"\n{REPO}", style="bold")
    return card("Hummingbot -> Flint connector", t)


def caption_at(captions, fraction: float) -> str:
    """captions: [(start_fraction, text), ...] in order."""
    text = ""
    for start, line in captions:
        if fraction >= start:
            text = line
    return text


async def capture_view(rec: Recorder, view, seconds: float, sample_every: float, captions=()):
    await view.prepare()
    with view.clock:
        task = asyncio.ensure_future(view.clock.run())
        try:
            t0 = time.time()
            while not (view.ready if hasattr(view, "ready") and not callable(view.ready) else view.exchange.ready):
                if time.time() - t0 > 45:
                    raise RuntimeError("markets not ready")
                await asyncio.sleep(0.2)
            view.attach()
            start, next_frame = time.time(), time.time()
            while time.time() - start < seconds:
                view.step()
                if time.time() >= next_frame:
                    rec.add(view.render(), frames=1,
                            caption=caption_at(captions, (time.time() - start) / seconds))
                    next_frame += sample_every
                await asyncio.sleep(0.1)
        finally:
            task.cancel()
            try:
                await task
            except (asyncio.CancelledError, TypeError):
                pass


async def main(out: Path, seconds: float):
    logging.basicConfig(level=logging.CRITICAL)
    fps = 4
    with tempfile.TemporaryDirectory() as tmp:
        rec = Recorder(Path(tmp), fps)
        teaser = flint_tui.StrategyView(flint_tui.load_pmm_config("demo/conf_pmm_flint.yml"), depth=5,
                                        synthetic_taker=3)
        await capture_view(rec, teaser, 9, sample_every=0.75,  # ~3 s of footage, 3x speed
                           captions=[(0, "A Hummingbot strategy, quoting on Flint's live order book")])
        rec.add(card("Bring your existing Hummingbot strategy to Flint, on day one",
                     Text("A Hummingbot connector for Flint, the Solana DEX that merges private makers' "
                          "quotes into one order book."),
                     footer=REPO), seconds=3,
                caption="Flint is a Solana DEX. This connector lets Hummingbot trade on it.")
        rec.add(config_card(), seconds=5, caption="Start from the strategy config you already run elsewhere")
        rec.add(diff_card(), seconds=5, caption="Change the exchange and the market. Nothing else.")
        rec.add(run_card(), seconds=5, caption="Run it. Hummingbot's own strategy code, unchanged.")

        pmm = flint_tui.StrategyView(flint_tui.load_pmm_config("demo/conf_pmm_flint.yml"), depth=5,
                                     synthetic_taker=8)
        # Sample every 0.5 s of real time, play at 4 fps: 2x speed.
        await capture_view(rec, pmm, seconds, sample_every=0.5, captions=[
            (0.00, "Left: Flint's live book. Your bid and ask sit one tick inside the best prices."),
            (0.25, "The connector batches the bid and ask into one Flint transaction"),
            (0.50, "On a fill, the connector finds the exact order from the decoded transaction"),
            (0.75, "Yellow fills are test trades: real taker flow on Flint is still thin"),
        ])
        pmm_fills = len(pmm.state.fills)
        pmm_matched = pmm.exchange.fill_attribution_counts["decoded"]
        pmm_bal = all(pmm.exchange.get_balance(a) == pmm.state.balances[a] for a in (pmm.base, pmm.quote))

        rec.add(xemm_card(), seconds=4.5,
                caption="How most professional makers work: quote on one venue, hedge on another")
        xemm = flint_tui.XemmView("WIF-USDC", "gate_io", Decimal("500"), Decimal("0.1"), 4, 8)
        await capture_view(rec, xemm, seconds, sample_every=0.5, captions=[
            (0.00, "Left: your quotes on Flint. Middle: Gate.io's live book."),
            (0.33, "When a Flint quote fills, the strategy hedges the same size on Gate.io"),
            (0.66, "Net position stays at zero: every Flint fill is offset"),
        ])

        findings = [
            f"pure_market_making: {pmm_fills} fills, {pmm_matched} matched to their order via decoded tx",
            f"cross_exchange_market_making: {len(xemm.state.fills)} Flint fills, {len(xemm.hedges)} hedged "
            f"on Gate.io",
        ]
        xemm_bal = all(xemm.exchange.get_balance(a) == xemm.state.balances[a] for a in (xemm.base, xemm.quote))
        if pmm_bal and xemm_bal:
            findings.append("the connector's streamed balances equal the account's at the end of both runs")
        else:
            findings.append("WARNING: connector balances differ from the account's (see README)")
        rec.add(end_card(findings), seconds=7, caption="Next: real orders on a Flint devnet maker account")
        rec.encode(out)
        # A still for the tweet image / thumbnail: the most recent XEMM frame.
        shutil.copy(Path(tmp) / f"f{rec.n - int(7 * fps) - 1:06d}.png", out.with_suffix(".png"))
    print(f"wrote {out} ({rec.n / fps:.0f}s) and {out.with_suffix('.png')}")
    print("findings:", findings)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="media/flint_hummingbot_demo.mp4")
    p.add_argument("--seconds", type=float, default=45, help="real seconds captured per live view")
    a = p.parse_args()
    asyncio.run(main(Path(a.out), a.seconds))
