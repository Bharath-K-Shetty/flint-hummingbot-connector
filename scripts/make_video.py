"""Render the demo video (MP4) as one continuous terminal session.

Every frame is drawn from the same rich renderables flint_tui.py shows, driven
live against Flint mainnet: typing at a shell, the start screen, each view
running, ctrl-c back to the menu, and the session summary printed on quit.
No screen recording and no edited-in cards.

    .venv/bin/python scripts/make_video.py --out media/flint_hummingbot_demo.mp4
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
from rich.terminal_theme import TerminalTheme
from rich.text import Text

import flint_tui

COLS, ROWS = 132, 30
FONT_SIZE = 22
from flint_theme import ASH, ASK, BID, CREAM, INK, OBSIDIAN, SAND, SLATE, rgb  # noqa: E402

BG = rgb(INK)
FG = rgb(CREAM)
PAD_X, PAD_Y = 36, 30
FONT_REGULAR = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", FONT_SIZE, index=0)
FONT_BOLD = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", FONT_SIZE, index=1)
CHAR_W = FONT_REGULAR.getlength("M")
LINE_H = int(FONT_SIZE * 1.32)
W = int(PAD_X * 2 + CHAR_W * COLS) // 2 * 2
CAPTION_H = 0
H = (int(PAD_Y * 2 + LINE_H * ROWS) + CAPTION_H) // 2 * 2
CAPTION_FONT = ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", 26, index=1)
CAPTION_BG = rgb(OBSIDIAN)
REPO = "github.com/Bharath-K-Shetty/flint-hummingbot-connector"
# Brighter than rich's default ANSI palette, which renders red/green very dark.
_PALETTE = [rgb(INK), rgb(ASK), rgb(BID), rgb(SAND), rgb(ASH), rgb(ASH), rgb(ASH), rgb(CREAM)]
THEME = TerminalTheme(BG, FG, _PALETTE, [rgb(SLATE)] + _PALETTE[1:])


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
            d.text(((W - tw) / 2, H - CAPTION_H + (CAPTION_H - 31) / 2), caption, font=CAPTION_FONT,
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
                if set(seg.text) == {"█"}:
                    # A terminal fills the whole cell for a full block; a font glyph leaves gaps.
                    d.rectangle([round(x), y, round(x + CHAR_W * seg.cell_length) - 1, y + LINE_H - 1], fill=color)
                else:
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


SHELL_PROMPT = "~/flint-hummingbot-connector $ "
CURSOR = "█"


class Shell:
    """A scrolling shell transcript with a block cursor."""

    def __init__(self, rec: Recorder):
        self.rec = rec
        self.lines = []

    def screen(self, typing: str = "", cursor: bool = True) -> Group:
        prompt = Text.assemble((SHELL_PROMPT, ASH), (typing, CREAM), (CURSOR if cursor else "", CREAM))
        return Group(*(self.lines + [prompt])[-ROWS:])

    def type(self, command: str, pause: float = 0.4):
        self.rec.add(self.screen(), seconds=pause)
        for i in range(1, len(command) + 1):
            self.rec.add(self.screen(command[:i]), frames=1)
        self.rec.add(self.screen(command), seconds=0.35)
        self.lines.append(Text.assemble((SHELL_PROMPT, ASH), (command, CREAM)))

    def output(self, lines, hold: float = 0.0):
        self.lines.extend(lines)
        if hold:
            self.rec.add(self.screen(), seconds=hold)


def diff_lines():
    out = subprocess.run(["diff", "demo/conf_pmm_binance.yml", "demo/conf_pmm_flint.yml"],
                         capture_output=True, text=True).stdout.splitlines()
    styled = []
    for ln in out:
        if ln.startswith("<"):
            styled.append(Text(ln, style=ASK))
        elif ln.startswith(">"):
            styled.append(Text(ln, style=BID))
        else:
            styled.append(Text(ln, style=SLATE))
    return styled


def start_screen(markets, latency, typed: str = "", cursor: bool = True) -> Group:
    from flint_banner import splash
    prompt = Text.assemble(("  › ", f"bold {ASK}"), ("choose 1, 2 or 3, q to quit: ", SLATE),
                           (typed, CREAM), (CURSOR if cursor else "", CREAM))
    return Group(splash(markets, latency, show_prompt=False), Text(""), prompt)


def choose(rec: Recorder, markets, latency, key: str):
    rec.add(start_screen(markets, latency), seconds=1.4)
    rec.add(start_screen(markets, latency, key), seconds=0.5)


async def run_live(rec: Recorder, view, seconds: float, speed: float):
    """Drive a view live and record it at `speed` x."""
    flint_tui.SESSION.append(view)
    await view.prepare()
    with view.clock:
        task = asyncio.ensure_future(view.clock.run())
        try:
            t0 = time.time()
            while not (view.ready if isinstance(view, flint_tui.XemmView) else view.exchange.ready):
                if time.time() - t0 > 45:
                    raise RuntimeError("markets not ready")
                await asyncio.sleep(0.2)
            view.attach()
            start, next_frame, every = time.time(), time.time(), speed / rec.fps
            while time.time() - start < seconds:
                view.step()
                if time.time() >= next_frame:
                    rec.add(view.render(), frames=1)
                    next_frame += every
                await asyncio.sleep(0.03)
        finally:
            task.cancel()
            try:
                await task
            except (asyncio.CancelledError, TypeError):
                pass


async def main(out: Path, seconds: float, speed: float):
    logging.basicConfig(level=logging.CRITICAL)
    fps = 12
    from hummingbot.connector.exchange.flint.flint_exchange import FlintExchange
    probe = FlintExchange(trading_pairs=[], trading_required=False)
    await probe.refresh_markets()  # first call pays DNS and TLS setup; time the warm one
    t0 = time.time()
    markets = len(await probe.refresh_markets())
    latency = (time.time() - t0) * 1000

    with tempfile.TemporaryDirectory() as tmp:
        rec = Recorder(Path(tmp), fps)
        sh = Shell(rec)
        sh.type("diff demo/conf_pmm_binance.yml demo/conf_pmm_flint.yml", pause=0.8)
        sh.output(diff_lines(), hold=2.2)
        sh.type("python scripts/flint_tui.py")

        choose(rec, markets, latency, "1")
        pmm = flint_tui.StrategyView(flint_tui.load_pmm_config("demo/conf_pmm_flint.yml"), depth=5,
                                     synthetic_taker=8)
        await run_live(rec, pmm, seconds, speed)
        thumb = rec.n - 1

        choose(rec, markets, latency, "2")
        xemm = flint_tui.XemmView("WIF-USDC", "gate_io", Decimal("500"), Decimal("0.1"), 4, 8)
        await run_live(rec, xemm, seconds, speed)

        choose(rec, markets, latency, "q")
        sh.lines = []
        sh.output(flint_tui.session_summary() + [Text("  " + REPO, style=f"bold {CREAM}"), Text("")], hold=5)

        rec.encode(out)
        shutil.copy(Path(tmp) / f"f{thumb:06d}.png", out.with_suffix(".png"))
    print(f"wrote {out} ({rec.n / fps:.0f}s) and {out.with_suffix('.png')}")
    for line in flint_tui.session_summary():
        print(line.plain)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", default="media/flint_hummingbot_demo.mp4")
    p.add_argument("--seconds", type=float, default=40, help="real seconds each live view runs")
    p.add_argument("--speed", type=float, default=2.0, help="playback speed of the live views")
    a = p.parse_args()
    asyncio.run(main(Path(a.out), a.seconds, a.speed))
