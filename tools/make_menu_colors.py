"""Writes Menu Colors' palettes (mods/MenuColors/options/palette/<id>/): for each,
config/ui.toml (the menus' colours) and the bar behind a menu's highlighted
row, our own picture in place of the game's orange ui_pan5_ora. The game
draws that bar additively, so black is see-through: a glow, brightest in a
band through the middle, fading to the top and bottom, with fine streaks.

    python tools/make_menu_colors.py

Add a palette to PALETTES, run this, and name it in mods/MenuColors/mod.toml's
choices. Needs Pillow.
"""

import math
import os

from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OPTION = os.path.join(ROOT, "mods", "MenuColors", "options", "palette")
W, H = 256, 32

# id: (bar glow RGB, highlighted row's text RGB, bands RGB)
PALETTES = {
    "neon": ((40, 255, 120), (255, 0, 200), (0, 200, 90)),
    "ice": ((120, 200, 255), (0, 255, 255), (0, 120, 200)),
    "crimson": ((255, 40, 50), (255, 200, 60), (190, 0, 30)),
    "sunset": ((255, 110, 40), (255, 190, 60), (140, 30, 160)),
}

# The game's colours these replace (ARGB, as its window files write them).
GAME_HIGHLIGHT = "255 0 180 255"  # the highlighted row's light blue
GAME_BAND = "255 0 0 255"  # the blue bands (OK / BACK, prices, titles)
GAME_BAR = "175 0 0 255"  # the bar above the bottom band


def bar(rgb):
    img = Image.new("RGBA", (W, H))
    px = img.load()
    for y in range(H):
        # Bright through the middle, soft to the edges.
        v = 1.0 - abs((y + 0.5) / H * 2.0 - 1.0)
        level = min(1.0, (v ** 0.35) * 1.15)
        for x in range(W):
            # Fine streaks along the bar, and brighter towards its left.
            streak = 0.85 + 0.15 * math.sin(x * 0.9 + y * 2.3) * math.sin(x * 0.13)
            fade = 0.75 + 0.25 * (1.0 - x / W)
            k = level * streak * fade
            px[x, y] = tuple(int(c * k) for c in rgb) + (255,)
    return img


def argb(alpha, rgb):
    return " ".join(str(v) for v in (alpha,) + tuple(rgb))


def ui_toml(name, high, band):
    def lines(a, b):
        corners = ("TOPLEFT", a), ("TOPRIGHT", b), ("BOTLEFT", a), ("BOTRIGHT", b)
        return "[" + ", ".join('"%s %s"' % (c, v) for c, v in corners) + "]"

    return f"""# Menu Colors, {name}: written by tools/make_menu_colors.py (edit there).
# Colours ARGB, 0-255, as the game's window files write them.

[recolour]
"{GAME_HIGHLIGHT}" = "{argb(255, high)}"  # the highlighted row's text
"{GAME_BAND}"   = "{argb(255, band)}"  # the bands (OK / BACK, prices, titles)
"{GAME_BAR}"   = "{argb(175, band)}"  # the bar above the bottom band

# The streaks at the top and bottom: band into highlight.
["*".FRAME_LINES]
VertexColour = {lines(argb(50, band), argb(170, high))}

["*".FRAME_LINESTOP]
VertexColour = {lines(argb(0, band), argb(200, high))}
"""


def main():
    for pid, (glow, high, band) in PALETTES.items():
        base = os.path.join(OPTION, pid)
        os.makedirs(os.path.join(base, "config"), exist_ok=True)
        os.makedirs(os.path.join(base, "ui", "textures"), exist_ok=True)
        with open(os.path.join(base, "config", "ui.toml"), "w", encoding="utf-8", newline="\n") as f:
            f.write(ui_toml(pid.capitalize(), high, band))
        img = bar(glow)
        for name in ("ui_pan5_ora", "ui_pan5_ora1"):
            img.save(os.path.join(base, "ui", "textures", name + ".png"), optimize=True)


if __name__ == "__main__":
    main()
