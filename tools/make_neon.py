"""Draws the Neon theme's menu bar (Themes/Neon): our own picture in place of
the game's orange ui_pan5_ora, the bar behind a menu's highlighted row. The
game draws it additively, so black is see-through: a green glow, brightest
in a band through the middle, fading to the top and bottom edges, with
fine streaks along it.

    python tools/make_neon.py      # writes Themes/Neon/ui/textures/ui_pan5_ora.png (and ui_pan5_ora1.png)

Needs Pillow.
"""

import math
import os

from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OUT = os.path.join(ROOT, "Themes", "Neon", "ui", "textures")
W, H = 256, 32
GREEN = (40, 255, 120)


def bar():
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
            px[x, y] = tuple(int(c * k) for c in GREEN) + (255,)
    return img


def main():
    os.makedirs(OUT, exist_ok=True)
    img = bar()
    for name in ("ui_pan5_ora", "ui_pan5_ora1"):
        img.save(os.path.join(OUT, name + ".png"), optimize=True)


if __name__ == "__main__":
    main()
