"""Writes the HUDs mod (mods/HUDs): for each design, its race HUD windows
(options/design/<id>/ui/windows/*.ui), their English captions, and the
panels' pictures (ui/textures/exhud_*.png, white: the windows tint them).

    python tools/make_huds.py

The designs are data below, in pixels of a 960 x 540 screen (the windows'
16:9 layout; Engstrom stretches the fractions to the screen). Each element
may give a touch place, where it moves while touch is in use (TouchPlace,
clear of the touch keys: Engstrom's config/touch.toml). Needs Pillow.

Engstrom's modding guide (docs/port/modding.md, "Menus and HUD") has the
properties the port adds: Place, TouchPlace, HudColour, fonts
"<file>@<size>", MeterArc, MeterSegments, MeterBackColour, MeterRedFrom.
"""

import os

from PIL import Image, ImageDraw

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MOD = os.path.join(ROOT, "mods", "HUDs")
W, H = 960.0, 540.0

# The fonts the mod ships (ui/fonts), "<file>@<size>": size in 640 x 480
# pixels, so a font `px` pixels tall on the 960 x 540 screen is px / 1.5.
BOLD, HEAVY = "saira-bold", "saira-extrabold"


def font(face, px, argb="255 255 255 255"):
    return "%s@%g %s" % (face, round(px / 1.5, 1), argb)


# Messages keep the game's outlined fonts: they read over any scene.
GAME_MSG, GAME_SMALL = "goodtime14_outline 255 255 255 255", "goodtime11 255 255 255 255"


class Window:
    def __init__(self):
        self.elements = []
        self.captions = []

    def caption(self, text):
        self.captions.append(text)
        return "%06d" % (len(self.captions) - 1)

    def add(self, kind, id_, box, touch=None, **props):
        self.elements.append((kind, id_, box, touch, props))

    def text(self, id_, box, face, px, align="Left", touch=None, label=None, argb="255 255 255 255", **props):
        if label is not None:
            props["Caption"] = self.caption(label)
        self.add("Text", id_, box, touch, Colour="0 0 0 0", Font=font(face, px, argb), Align=align, **props)

    def box(self, id_, box, texture=None, argb="255 255 255 255", touch=None, **props):
        if texture:
            props = dict(Texture=texture, UVs="0.00 1.00 0.00 1.00", **props)
        self.add("Box", id_, box, touch, Colour=argb, **props)

    def write(self, path):
        def frac(b):
            x, y, w, h = b
            return "%.4f %.4f %.4f %.4f" % (x / W, y / H, w / W, h / H)

        lines = [";; Jet UI Window File", ";; Engstrom eXtended, HUDs (tools/make_huds.py)", "[BeginUI]", ""]
        for kind, id_, box, touch, props in self.elements:
            lines.append("\tBegin%s %s %s" % (kind, id_, frac(box)))
            if touch:
                lines.append("\t\t TouchPlace %s" % frac(touch))
            for key, value in props.items():
                for v in value if isinstance(value, list) else [value]:
                    lines.append("\t\t %s %s" % (key, v))
            lines.append("\tEnd%s" % kind)
            lines.append("")
        lines.append("[EndUI]")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="ascii", newline="\r\n") as f:
            f.write("\n".join(lines) + "\n")
        eng = os.path.join(os.path.dirname(path), "english", os.path.basename(path)[:-3] + ".eng")
        os.makedirs(os.path.dirname(eng), exist_ok=True)
        with open(eng, "wb") as f:
            f.write(("\r\n".join(self.captions + ["END"]) + "\r\n").encode("utf-16-le"))


def moved(box, dx, dy):
    x, y, w, h = box
    return (x + dx, y + dy, w, h)


def scaled(box, frm, to):
    """`box` inside group `frm` carried to group `to` (both x, y, w, h)."""
    k = to[2] / frm[2]
    x, y, w, h = box
    return (to[0] + (x - frm[0]) * k, to[1] + (y - frm[1]) * k, w * k, h * k)


# --- Pictures ----------------------------------------------------------------
# White shapes drawn 4x and scaled down (smooth edges), tinted by the windows.

TEXTURES = {}


def picture(name, w, h, draw):
    big = Image.new("RGBA", (w * 4, h * 4), (255, 255, 255, 0))
    draw(ImageDraw.Draw(big), w * 4, h * 4)
    TEXTURES[name] = big.resize((w, h), Image.LANCZOS)
    return name


def disc(name, size=512):
    return picture(name, size, size, lambda d, w, h: d.ellipse((0, 0, w - 1, h - 1), fill=(255, 255, 255, 255)))


def ring(name, size=512, thickness=0.03):
    def draw(d, w, h):
        t = int(w * thickness)
        d.ellipse((0, 0, w - 1, h - 1), outline=(255, 255, 255, 255), width=t)

    return picture(name, size, size, draw)


def glow(name, size=512):
    img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    px = img.load()
    c = size / 2
    for y in range(size):
        for x in range(size):
            r = ((x + 0.5 - c) ** 2 + (y + 0.5 - c) ** 2) ** 0.5 / c
            a = max(0.0, 1.0 - abs(r - 0.86) / 0.14) if r <= 1 else 0.0
            px[x, y] = (255, 255, 255, int(255 * a * a))
    TEXTURES[name] = img
    return name


def panel(name, w, h, radius=0.0, skew=0.0, outline=0.0):
    """A rounded box (radius a share of its height), leaning right `skew` of
    its height across, filled or (outline > 0) a frame that thick."""

    def draw(d, W_, H_):
        lean = int(skew * H_)
        r = int(radius * H_)
        t = int(outline * H_)
        layer = Image.new("L", (W_ + lean, H_), 0)
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle((0, 0, W_ - lean - 1, H_ - 1), radius=r, fill=255)
        if t:
            ld.rounded_rectangle((t, t, W_ - lean - 1 - t, H_ - 1 - t), radius=max(0, r - t), fill=0)
        # Lean: each row moved right by its height above the bottom.
        out = Image.new("L", (W_, H_), 0)
        for y in range(H_):
            shift = int(lean * (1 - y / H_))
            out.paste(layer.crop((0, y, W_ - lean, y + 1)), (shift, y))
        d.bitmap((0, 0), out, fill=(255, 255, 255, 255))

    return picture(name, w, h, draw)


# --- The pieces every design has ---------------------------------------------

def common(win, top=104, touch_dx=0):
    """The messages, centred across the screen under the design's top band
    (from `top`), above the car: the gaps and the split as the game stacks
    them, then wrong way and the driver aid, then the race's messages."""
    win.box("COUNTDOWN1", (443, 139, 74, 54))
    for i, id_ in enumerate(("CARAHEAD", "CARBEHIND", "SPLIT1")):
        b = (0, top + 23 * i, 960, 23)
        win.add("Text", id_, b, moved(b, touch_dx, 0) if touch_dx else None, Colour="0 0 0 0", Font=GAME_SMALL, Align="Centre")
    for id_ in ("WRONGWAY1", "DRIVERAID1"):
        b = (300, top + 74, 360, 21)
        win.add("Text", id_, b, moved(b, touch_dx, 0) if touch_dx else None, Colour="0 0 0 0", Font=GAME_MSG, Align="Centre")
    win.add("Text", "MSG1", (78, top + 98, 804, 31), None, Colour="0 0 0 0", Font=GAME_MSG, Align="Centre")


def race_map(win, box, touch, frame, frame_touch=None, inset=0.08):
    """The map: the 3D view inside `box` (its frame's elements given)."""
    x, y, w, h = box
    view = (x + w * inset, y + h * inset, w * (1 - 2 * inset), h * (1 - 2 * inset))
    for kind, id_, b, t, props in frame:
        win.add(kind, id_, b, t, **props)
    win.add("3d", "MAP3D", view, scaled(view, box, touch) if touch else None, Colour="0 0 0 0",
            MoveMode="MODEL_AUTO", CameraPosition="0.00 2000.00 0.00", CameraLookAt="0.00 0.00 0.00",
            Atmosphere="default")


DARK = "170 8 12 22"
GREY = "255 185 192 204"


COMMON = {"COUNTDOWN1", "CARAHEAD", "CARBEHIND", "SPLIT1", "WRONGWAY1", "DRIVERAID1", "MSG1"}
JUICED_SIZE = 0.8  # the game's pieces at its size looked too big drawn sharp


def shrink(win, k, skip=()):
    """Every element (but `skip`) at `k` of its size towards its screen
    corner (by its centre), its fonts too; a touch place towards the top or
    bottom middle, where the touch forms gather between the keys."""

    def toward(b, middle=False):
        x, y, w, h = b
        ax = W / 2 if middle else 0 if x + w / 2 < W / 2 else W
        ay = 0 if y + h / 2 < H / 2 else H
        return (ax + (x - ax) * k, ay + (y - ay) * k, w * k, h * k)

    out = []
    for kind, id_, box, touch, props in win.elements:
        if id_ not in skip:
            box = toward(box)
            touch = toward(touch, middle=True) if touch else None
            font_ = props.get("Font")
            if font_ and "@" in font_.split()[0]:
                name, size = font_.split()[0].split("@")
                props = dict(props, Font=" ".join(["%s@%g" % (name, round(float(size) * k, 1))] + font_.split()[1:]))
        out.append((kind, id_, box, touch, props))
    win.elements = out


def juiced():
    """Loyal: the game's own pieces in its places, drawn sharp."""
    win = Window()
    common(win, touch_dx=90)  # on touch clear of the times under LAP
    lap_d, pos_d = (230, -16), (-230, -16)
    skew = panel("exhud_skew_panel", 340, 104, radius=0.08, skew=0.25)
    skew_frame = panel("exhud_skew_frame", 340, 104, radius=0.08, skew=0.25, outline=0.04)
    row = panel("exhud_skew_row", 400, 72, radius=0.06, skew=0.25)
    row_frame = panel("exhud_skew_row_frame", 400, 72, radius=0.06, skew=0.25, outline=0.04)

    def group(d, items):
        for kind, id_, b, props in items:
            win.add(kind, id_, b, moved(b, *d), **props)

    lap = (40, 46, 170, 52)
    group(lap_d, [
        ("Text", "LAPLABEL", (44, 26, 160, 20), dict(Colour="0 0 0 0", Caption=win.caption("LAP"), Font=font(HEAVY, 16), Align="Left", HudColour="text")),
        ("Box", "LAPPANEL", lap, dict(Colour=DARK, Texture=skew, UVs="0.00 1.00 0.00 1.00")),
        ("Box", "LAPFRAME", lap, dict(Colour="255 255 255 255", Texture=skew_frame, UVs="0.00 1.00 0.00 1.00", HudColour="panel")),
        ("Text", "LAP1", (56, 46, 44, 52), dict(Colour="0 0 0 0", Font=font(HEAVY, 44), Align="Right")),
        ("Text", "LAPNUM1", (102, 56, 80, 38), dict(Colour="0 0 0 0", Font=font(BOLD, 22, GREY), Align="Left")),
    ])
    pos = (750, 46, 170, 52)
    group(pos_d, [
        ("Text", "POSLABEL", (756, 26, 156, 20), dict(Colour="0 0 0 0", Caption=win.caption("POSITION"), Font=font(HEAVY, 16), Align="Right", HudColour="text")),
        ("Box", "POSPANEL", pos, dict(Colour=DARK, Texture=skew, UVs="0.00 1.00 0.00 1.00")),
        ("Box", "POSFRAME", pos, dict(Colour="255 255 255 255", Texture=skew_frame, UVs="0.00 1.00 0.00 1.00", HudColour="panel")),
        ("Text", "POS1", (790, 46, 52, 52), dict(Colour="0 0 0 0", Font=font(HEAVY, 44), Align="Right")),
        ("Text", "POSTH1", (843, 50, 30, 22), dict(Colour="0 0 0 0", Font=font(HEAVY, 17), Align="Left")),
        ("Text", "POSNUM1", (870, 56, 46, 38), dict(Colour="0 0 0 0", Font=font(BOLD, 22, GREY), Align="Left")),
    ])
    # The record's row fades as the game fades its own (LR_LAPTIME1 its
    # label, which the game fills; DIGITAL_BG_RECORD1 its frame).
    rows = [("CURRENT", "TIME1", "TIMELABEL0", "TIMEPANEL0", "TIMEFRAME0"),
            ("BEST", "BEST", "TIMELABEL1", "TIMEPANEL1", "TIMEFRAME1"),
            ("LAP RECORD", "LR_TIME1", "LR_LAPTIME1", "LR_LAPTIME1", "DIGITAL_BG_RECORD1")]
    items = []
    for i, (label, id_, label_id, fill_id, frame_id) in enumerate(rows):
        y = 112 + 57 * i
        items += [
            ("Text", label_id, (44, y - 2, 196, 19), dict(Colour="0 0 0 0", Caption=win.caption(label), Font=font(HEAVY, 15, "255 205 210 220"), Align="Left")),
            ("Box", fill_id, (40, y + 17, 200, 36), dict(Colour=DARK, Texture=row, UVs="0.00 1.00 0.00 1.00")),
            ("Box", frame_id, (40, y + 17, 200, 36), dict(Colour="255 255 255 255", Texture=row_frame, UVs="0.00 1.00 0.00 1.00", HudColour="panel")),
            ("Text", id_, (58, y + 17, 176, 36), dict(Colour="0 0 0 0", Font=font(BOLD, 22), Align="Left")),
        ]
    # On touch the times shrink to 80 % under the LAP box (their letters too).
    times, times_t = (40, 110, 200, 170), (270, 92, 160, 136)
    for kind, id_, b, props in items:
        win.add(kind, id_, b, scaled(b, times, times_t), **props)

    # The map: a dark disc, its glow and its ring in the HUD's colour.
    m, mt = (40, 356, 150, 150), (305, 394, 130, 130)
    d, r, g = disc("exhud_disc"), ring("exhud_ring", thickness=0.018), glow("exhud_glow")
    glow_box = (m[0] - 12, m[1] - 12, m[2] + 24, m[3] + 24)
    race_map(win, m, mt, [
        ("Box", "MAPGLOW", glow_box, scaled(glow_box, m, mt), dict(Colour="140 255 255 255", Texture=g, UVs="0.00 1.00 0.00 1.00", HudColour="panel 140")),
        ("Box", "MAPDISC", m, mt, dict(Colour="190 8 12 22", Texture=d, UVs="0.00 1.00 0.00 1.00")),
    ], inset=0.02)
    win.add("Box", "MAPRING", m, mt, Colour="255 255 255 255", Texture=r, UVs="0.00 1.00 0.00 1.00", HudColour="panel")

    # The dial: revs round the edge (red past 85 %), gear, speed, nitrous.
    c, ct = (736, 334, 184, 184), (500, 366, 160, 160)

    def dial(kind, id_, b, **props):
        win.add(kind, id_, b, scaled(b, c, ct), **props)

    glow_c = (c[0] - 14, c[1] - 14, c[2] + 28, c[3] + 28)
    dial("Box", "DIALGLOW", glow_c, Colour="140 255 255 255", Texture=g, UVs="0.00 1.00 0.00 1.00", HudColour="panel 140")
    dial("Box", "DIALDISC", c, Colour="195 8 12 22", Texture=d, UVs="0.00 1.00 0.00 1.00")
    inner = (c[0] + 12, c[1] + 12, c[2] - 24, c[3] - 24)
    dial("Meter", "REVS1", inner, Colour="255 255 255 255", MeterArc="-135 270 0.13", MeterBackColour="40 255 255 255",
         MeterRedFrom="0.85 255 255 64 64", HudColour="bright")
    dial("Box", "DIALRING", c, Colour="255 255 255 255", Texture=r, UVs="0.00 1.00 0.00 1.00", HudColour="panel")
    dial("Text", "GEAR1", (c[0], c[1] + 30, c[2], 40), Colour="0 0 0 0", Font=font(HEAVY, 30), Align="Centre")
    dial("Text", "SPEED1", (c[0], c[1] + 76, c[2] * 0.64, 46), Colour="0 0 0 0", Font=font(HEAVY, 40), Align="Right")
    dial("Text", "MPH1", (c[0] + c[2] * 0.66, c[1] + 86, 60, 30), Colour="0 0 0 0", Font=font(HEAVY, 15), Align="Left", HudColour="text")
    nos = (c[0] + c[2] * 0.3, c[1] + c[2] * 0.79, c[2] * 0.4, 7)
    dial("Box", "NOSBG", nos, Colour="40 255 255 255")
    dial("Meter", "NOSMETER1", nos, Colour="255 255 64 208", MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    dial("Text", "NOSBG", (c[0], c[1] + c[2] * 0.83, c[2], 18), Colour="0 0 0 0", Caption=win.caption("N2O"), Font=font(HEAVY, 13, "255 255 143 229"), Align="Centre")
    shrink(win, JUICED_SIZE, skip=COMMON)
    return win


def arc():
    """Speed, gear and a segmented rev arc at the bottom centre."""
    win = Window()
    common(win)
    pos_d, times_d = (290, -22), (-204, -20)
    # Place and lap, top left.
    for kind, id_, b, props in [
        ("Text", "POS1", (40, 28, 40, 52), dict(Font=font(HEAVY, 52), Align="Right")),
        ("Text", "POSNUM1", (82, 40, 60, 36), dict(Font=font(BOLD, 24, GREY), Align="Left")),
        ("Text", "LAPLABEL", (40, 80, 40, 18), dict(Caption=win.caption("LAP"), Font=font(HEAVY, 15), Align="Left", HudColour="text")),
        ("Text", "LAP1", (76, 80, 14, 18), dict(Font=font(HEAVY, 15), Align="Right")),
        ("Text", "LAPNUM1", (91, 80, 40, 18), dict(Font=font(HEAVY, 15), Align="Left")),
    ]:
        win.add(kind, id_, b, moved(b, *pos_d), Colour="0 0 0 0", **props)
    # Times, top right.
    for kind, id_, b, props in [
        ("Text", "TIME1", (730, 28, 190, 34), dict(Font=font(BOLD, 30), Align="Right")),
        ("Text", "BESTLABEL", (730, 62, 120, 20), dict(Caption=win.caption("BEST"), Font=font(BOLD, 15, GREY), Align="Right")),
        ("Text", "BEST", (852, 62, 68, 20), dict(Font=font(BOLD, 15, GREY), Align="Right")),
    ]:
        win.add(kind, id_, b, moved(b, *times_d), Colour="0 0 0 0", **props)
    # The map, a rounded square bottom left (by VIEW on touch).
    m, mt = (40, 366, 150, 150), (810, 74, 130, 130)
    sq = panel("exhud_square", 300, 300, radius=0.12)
    sq_frame = panel("exhud_square_frame", 300, 300, radius=0.12, outline=0.01)
    race_map(win, m, mt, [
        ("Box", "MAPPANEL", m, mt, dict(Colour="158 8 12 22", Texture=sq, UVs="0.00 1.00 0.00 1.00")),
    ], inset=0.06)
    win.add("Box", "MAPFRAME", m, mt, Colour="72 255 255 255", Texture=sq_frame, UVs="0.00 1.00 0.00 1.00")
    # The cluster.
    c, ct = (360, 290, 240, 240), (375, 316, 210, 210)

    def cl(kind, id_, b, **props):
        win.add(kind, id_, b, scaled(b, c, ct), **props)

    face = (c[0] + 20, c[1] + 20, 200, 200)
    cl("Box", "CLUSTERDISC", face, Colour="140 8 12 22", Texture=disc("exhud_disc"), UVs="0.00 1.00 0.00 1.00")
    cl("Meter", "REVS1", face, Colour="255 255 255 255", MeterArc="-120 240 0.16", MeterSegments="20 0.17",
       MeterBackColour="46 255 255 255", MeterRedFrom="0.85 255 255 64 64", HudColour="bright")
    cl("Text", "SPEED1", (c[0], c[1] + 72, c[2], 64), Colour="0 0 0 0", Font=font(HEAVY, 64), Align="Centre")
    cl("Text", "MPH1", (c[0], c[1] + 136, c[2], 18), Colour="0 0 0 0", Font=font(HEAVY, 14, GREY), Align="Centre")
    plate = panel("exhud_plate", 92, 80, radius=0.2)
    cl("Box", "GEARPLATE", (c[0] + 97, c[1] + 163, 46, 40), Colour="255 255 255 255", Texture=plate, UVs="0.00 1.00 0.00 1.00", HudColour="panel")
    cl("Text", "GEAR1", (c[0] + 97, c[1] + 163, 46, 40), Colour="0 0 0 0", Font=font(HEAVY, 28), Align="Centre")
    nos = (c[0] + 53, c[1] + 237, 134, 6)
    cl("Box", "NOSBG", nos, Colour="46 255 255 255")
    cl("Meter", "NOSMETER1", nos, Colour="255 255 64 208", MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    return win


def minimal():
    """One pill at the top, speed over a thin rev bar at the bottom."""
    win = Window()
    common(win)
    dy = 42  # the pill under the pause key on touch
    pill = panel("exhud_pill", 640, 80, radius=0.5)
    win.add("Box", "PILL", (320, 20, 320, 40), (320, 20 + dy, 320, 40), Colour="168 8 12 22", Texture=pill, UVs="0.00 1.00 0.00 1.00")
    for kind, id_, b, props in [
        ("Text", "PLABEL", (330, 20, 20, 40), dict(Caption=win.caption("P"), Font=font(BOLD, 20), Align="Right", HudColour="text")),
        ("Text", "POS1", (350, 20, 16, 40), dict(Font=font(BOLD, 20), Align="Right")),
        ("Text", "POSNUM1", (367, 20, 40, 40), dict(Font=font(BOLD, 20, GREY), Align="Left")),
        ("Box", "SEP1", (414, 30, 1.5, 20), dict(Colour="77 255 255 255")),
        ("Text", "LAPLABEL", (422, 20, 44, 40), dict(Caption=win.caption("LAP"), Font=font(BOLD, 20), Align="Right", HudColour="text")),
        ("Text", "LAP1", (468, 20, 14, 40), dict(Font=font(BOLD, 20), Align="Right")),
        ("Text", "LAPNUM1", (483, 20, 36, 40), dict(Font=font(BOLD, 20, GREY), Align="Left")),
        ("Box", "SEP2", (526, 30, 1.5, 20), dict(Colour="77 255 255 255")),
        ("Text", "TIME1", (536, 20, 96, 40), dict(Font=font(BOLD, 20), Align="Left")),
    ]:
        win.add(kind, id_, b, moved(b, 0, dy), **dict(dict(Colour="0 0 0 0") if kind == "Text" else {}, **props))
    win.add("Text", "SPEED1", (360, 418, 172, 60), None, Colour="0 0 0 0", Font=font(HEAVY, 60), Align="Right")
    win.add("Text", "GEAR1", (540, 422, 40, 28), None, Colour="0 0 0 0", Font=font(HEAVY, 26), Align="Left", HudColour="text")
    win.add("Text", "MPH1", (540, 452, 60, 16), None, Colour="0 0 0 0", Font=font(HEAVY, 12, GREY), Align="Left")
    win.add("Meter", "REVS1", (360, 486, 240, 6), None, Colour="255 255 255 255", MeterType="HORIZONTAL",
            MeterSegments="16 0.2", MeterBackColour="51 255 255 255", MeterRedFrom="0.8125 255 255 64 64", HudColour="bright")
    win.add("Box", "NOSBG", (420, 498, 120, 3), None, Colour="46 255 255 255")
    win.add("Meter", "NOSMETER1", (420, 498, 120, 3), None, Colour="255 255 64 208", MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    m, mt = (36, 394, 110, 110), (820, 80, 110, 110)
    race_map(win, m, mt, [
        ("Box", "MAPPANEL", m, mt, dict(Colour="115 8 12 22", Texture=panel("exhud_square", 300, 300, radius=0.12), UVs="0.00 1.00 0.00 1.00")),
    ], inset=0.05)
    return win


def strip():
    """Everything in one bar across the top, the rev bar along its edge."""
    win = Window()
    common(win, top=136)
    S, St = (24, 18, 912, 58), (128, 68, 704, 58 * 704 / 912)

    def on_strip(b):
        # The whole bar shrunk to fit between the corner keys, letters too.
        return scaled(b, S, St)

    def put(kind, id_, b, **props):
        win.add(kind, id_, b, on_strip(b), **props)

    bar = panel("exhud_strip", 1824, 116, radius=0.17)
    bar_frame = panel("exhud_strip_frame", 1824, 116, radius=0.17, outline=0.02)
    win.add("Box", "STRIP", S, St, Colour="190 8 12 22", Texture=bar, UVs="0.00 1.00 0.00 1.00")
    win.add("Box", "STRIPFRAME", S, St, Colour="36 255 255 255", Texture=bar_frame, UVs="0.00 1.00 0.00 1.00")
    win.add("Meter", "REVS1", (S[0] + 8, S[1] + 1, S[2] - 16, 5), on_strip((S[0] + 8, S[1] + 1, S[2] - 16, 5)),
            Colour="255 255 255 255", MeterType="HORIZONTAL", MeterSegments="24 0.12", MeterBackColour="40 255 255 255",
            MeterRedFrom="0.833 255 255 64 64", HudColour="bright")
    row = (S[1] + 8, 46)
    put("Text", "POSLABEL", (42, row[0], 36, row[1]), Colour="0 0 0 0", Caption=win.caption("POS"), Font=font(HEAVY, 14), Align="Left", HudColour="text")
    put("Text", "POS1", (78, row[0], 22, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 30), Align="Right")
    put("Text", "POSNUM1", (101, row[0] + 4, 34, row[1]), Colour="0 0 0 0", Font=font(BOLD, 17, GREY), Align="Left")
    put("Text", "LAPLABEL", (150, row[0], 36, row[1]), Colour="0 0 0 0", Caption=win.caption("LAP"), Font=font(HEAVY, 14), Align="Left", HudColour="text")
    put("Text", "LAP1", (186, row[0], 18, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 30), Align="Right")
    put("Text", "LAPNUM1", (205, row[0] + 4, 34, row[1]), Colour="0 0 0 0", Font=font(BOLD, 17, GREY), Align="Left")
    put("Text", "SPEED1", (380, row[0], 92, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 36), Align="Right")
    put("Text", "MPH1", (476, row[0] + 2, 40, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 12, GREY), Align="Left")
    plate = panel("exhud_plate", 92, 80, radius=0.2)
    put("Box", "GEARPLATE", (518, row[0] + 6, 38, 34), Colour="255 255 255 255", Texture=plate, UVs="0.00 1.00 0.00 1.00", HudColour="panel")
    put("Text", "GEAR1", (518, row[0] + 6, 38, 34), Colour="0 0 0 0", Font=font(HEAVY, 24), Align="Centre")
    put("Box", "NOSBG", (566, row[0] + 21, 60, 5), Colour="46 255 255 255")
    put("Meter", "NOSMETER1", (566, row[0] + 21, 60, 5), Colour="255 255 64 208", MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    put("Text", "TIME1", (690, row[0], 110, row[1]), Colour="0 0 0 0", Font=font(BOLD, 24), Align="Right")
    put("Text", "BESTLABEL", (812, row[0] + 2, 40, row[1]), Colour="0 0 0 0", Caption=win.caption("BEST"), Font=font(BOLD, 13, GREY), Align="Left")
    put("Text", "BEST", (850, row[0] + 2, 70, row[1]), Colour="0 0 0 0", Font=font(BOLD, 15, GREY), Align="Right")
    m, mt = (36, 380, 130, 130), (820, 132, 116, 116)
    race_map(win, m, mt, [
        ("Box", "MAPDISC", m, mt, dict(Colour="153 8 12 22", Texture=disc("exhud_disc"), UVs="0.00 1.00 0.00 1.00")),
    ], inset=0.02)
    win.add("Box", "MAPRING", m, mt, Colour="77 255 255 255", Texture=ring("exhud_ring", thickness=0.018), UVs="0.00 1.00 0.00 1.00")
    return win


DESIGNS = {"juiced": juiced, "arc": arc, "minimal": minimal, "strip": strip}


def main():
    for id_, make in DESIGNS.items():
        win = make()
        win.write(os.path.join(MOD, "options", "design", id_, "ui", "windows", "hud_race.ui"))
    out = os.path.join(MOD, "ui", "textures")
    os.makedirs(out, exist_ok=True)
    for name, img in TEXTURES.items():
        img.save(os.path.join(out, name + ".png"))
    print("%d designs, %d pictures" % (len(DESIGNS), len(TEXTURES)))


if __name__ == "__main__":
    main()
