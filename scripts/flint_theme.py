"""Colours from Flint's own design tokens (flint.trade stylesheet, --color-flint-*,
--color-ember-*, --color-olive-*), so the terminal views read as Flint's."""

INK = "#171612"         # --color-flint-ink: background
CHARCOAL = "#1a1c19"    # --color-flint-charcoal
OBSIDIAN = "#2f322a"    # --color-flint-obsidian: caption bar, raised surfaces
HAIRLINE = "#383c2d"    # --color-hairline (dark)
CREAM = "#ece4d6"       # --color-flint-cream: primary text
ASH = "#adad9d"         # --color-flint-ash: secondary text
SLATE = "#74746b"       # --color-flint-slate: muted text
SAND = "#c1b198"        # --color-flint-sand: highlights, synthetic-trade labels
EMBER = "#975235"       # --color-flint-ember
EMBER_400 = "#b06848"   # --color-ember-400
EMBER_300 = "#c68063"   # --color-ember-300
OLIVE_300 = "#abb196"   # --color-olive-300
POS = "#7c8b5c"         # --color-pos
NEG = "#a8321f"         # --color-neg

# Roles used by the views.
BID = POS          # Flint's own "positive" olive: distinct from the cream text
ASK = EMBER_300
DIM = SLATE
WARN = SAND
HEAD = f"bold {SAND}"


def rgb(hex_color: str):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
