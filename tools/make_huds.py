"""Writes the HUDs mod (mods/HUDs): for each design, its race HUD windows
(options/design/<id>/ui/windows/*.ui), and the panels' pictures (ui/textures/exhud_*.png, white: the windows tint them).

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


# The windows' words, by name: config/strings.toml has them in the game's
# languages, and a language mod adds its own by the same names (no need for
# either mod to know the other). Each a name of its own: a short form has to
# stay short.
TEXTS = {
    "LAP": "lap", "POSITION": "position", "POS": "position_short", "P": "position_letter", "CURRENT": "current",
    "TIME": "time", "BEST": "best", "LAP RECORD": "lap_record", "RECORD": "record", "REC": "record_short",
    "SCORE": "score", "COMBO": "combo", "MOVE POINTS": "move_points", "BONUS MOVE": "bonus_move", "SPEED": "speed",
    "RESPECT": "respect", "N2O": "n2o", "WINNER": "winner",
}


class Window:
    def __init__(self):
        self.elements = []

    def caption(self, text):
        return "@ex-huds." + TEXTS[text]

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

def common(win, top=104, touch_dx=0, touch_top=None):
    """The messages, centred across the screen under the design's top band
    (from `top`), above the car: the gaps and the split as the game stacks
    them, then wrong way and the driver aid, then the race's messages."""
    win.box("COUNTDOWN1", (443, 139, 74, 54))
    dy = (touch_top - top) if touch_top is not None else 0
    for i, id_ in enumerate(("CARAHEAD", "CARBEHIND", "SPLIT1")):
        b = (0, top + 23 * i, 960, 23)
        win.add("Text", id_, b, moved(b, touch_dx, dy) if touch_dx or dy else None, Colour="0 0 0 0", Font=GAME_SMALL, Align="Centre")
    for id_ in ("WRONGWAY1", "DRIVERAID1"):
        b = (300, top + 74, 360, 21)
        win.add("Text", id_, b, moved(b, touch_dx, dy) if touch_dx or dy else None, Colour="0 0 0 0", Font=GAME_MSG, Align="Centre")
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
JUICED_SIZE = 0.9  # the game's own size looked too big drawn sharp, 0.8 too small
JUICED_TOUCH_SIZE = {"sprint": 0.8, "cruise": 0.8}  # on touch, where 0.9 would reach the keys


def shrink(win, k, skip=(), touch_k=None):
    """Every element (but `skip`) at `k` of its size towards its screen
    corner (by its centre), its fonts too; a touch place (at `touch_k` of its
    size, else `k`) towards the top or bottom middle, where the touch forms gather between the keys."""

    def toward(b, k, middle=False):
        x, y, w, h = b
        ax = W / 2 if middle else 0 if x + w / 2 < W / 2 else W
        ay = 0 if y + h / 2 < H / 2 else H
        return (ax + (x - ax) * k, ay + (y - ay) * k, w * k, h * k)

    out = []
    for kind, id_, box, touch, props in win.elements:
        if id_ not in skip:
            box = toward(box, k)
            touch = toward(touch, touch_k or k, middle=True) if touch else None
            font_ = props.get("Font")
            if font_ and "@" in font_.split()[0]:
                name, size = font_.split()[0].split("@")
                props = dict(props, Font=" ".join(["%s@%g" % (name, round(float(size) * k, 1))] + font_.split()[1:]))
        out.append((kind, id_, box, touch, props))
    win.elements = out


# --- The windows ---------------------------------------------------------------
# Each design draws the four race HUDs: hud_race (circuits), hud_sprint (no
# laps), hud_solo (the challenges and a lone run: no place either, the speed
# challenge's box) and hud_cruise (Show Off: no map; score, combo, move points,
# the bonus move and the moves' list). What a window lacks is dropped by id.

WINDOWS = {"race": "hud_race", "sprint": "hud_sprint", "solo": "hud_solo", "cruise": "hud_cruise"}

LAP_IDS = {"LAPLABEL", "LAPPANEL", "LAPFRAME", "LAP1", "LAPNUM1", "SEP2"}
BEST_IDS = {"BEST", "BESTLABEL"}
POS_IDS = {"POSLABEL", "POSPANEL", "POSFRAME", "POS1", "POSTH1", "POSNUM1", "PLABEL", "SEP1"}
MAP_IDS = {"MAPGLOW", "MAPDISC", "MAPRING", "MAP3D", "MAPPANEL", "MAPFRAME"}
DROP = {
    "race": set(),
    "sprint": LAP_IDS | BEST_IDS,
    "solo": LAP_IDS | BEST_IDS | POS_IDS,
    "cruise": LAP_IDS | BEST_IDS | POS_IDS | MAP_IDS | {"CARAHEAD", "CARBEHIND", "SPLIT1"},
}
ORANGE = "255 255 170 60"
NOS = "255 255 64 208"
TEX = "0.00 1.00 0.00 1.00"


def time_label(mode):
    return "CURRENT" if mode == "race" else "TIME"


def drop(win, mode):
    win.elements = [e for e in win.elements if e[1] not in DROP[mode]]


def respect(win, x, y, touch=None, size=1.0):
    """Career respect: the game's R icon, the estimate beside it (the race
    fills and colours it) and RESPECT flashing under them as it changes."""
    k = size
    items = [
        ("Box", "RESPECT_ICON", (x, y, 40 * k, 40 * k), dict(Colour="255 255 255 255", Texture="ui_hud_r", UVs=TEX)),
        ("Text", "RESPECT", (x + 44 * k, y, 70 * k, 40 * k), dict(Colour="0 0 0 0", Font=font(HEAVY, 26 * k), Align="Left")),
        ("Text", "RESPECT_TEXT", (x - 60 * k, y + 42 * k, 220 * k, 20 * k),
         dict(Colour="0 0 0 0", Caption=win.caption("RESPECT"), Font=font(HEAVY, 15 * k), Align="Centre", HudColour="text")),
    ]
    for kind, id_, b, props in items:
        win.add(kind, id_, b, moved(b, touch[0] - x, touch[1] - y) if touch else None, **props)


def card_rows(win, box, rows, touch=None, label_px=13, value_px=24, panel_alpha=158):
    """A dark rounded card with rows of a small grey title over a value;
    `rows` are (title, value id, title id or None)."""
    x, y, w, h = box
    card = panel("exhud_card", 400, 400, radius=0.06)

    def put(kind, id_, b, **props):
        win.add(kind, id_, b, scaled(b, box, touch) if touch else None, **props)

    put("Box", "CARD_" + rows[0][1], box, Colour="%d 8 12 22" % panel_alpha, Texture=card, UVs=TEX)
    step = h / len(rows)
    for i, (title, value, title_id) in enumerate(rows):
        ry = y + step * i
        put("Text", title_id or "T_" + value, (x + 12, ry + 4, w - 24, label_px + 4), Colour="0 0 0 0",
            Caption=win.caption(title), Font=font(HEAVY, label_px, GREY), Align="Left")
        put("Text", value, (x + 12, ry + label_px + 6, w - 24, step - label_px - 10), Colour="0 0 0 0",
            Font=font(BOLD, value_px), Align="Right")


def cruise_pieces(win, score_box, score_touch, bonus_box, bonus_touch, record_box=None, record_touch=None):
    """Show Off's own: score, combo and move points; the record (TOPSCORE,
    fading as the game fades it); the bonus move panel and the moves."""
    if score_box:
        card_rows(win, score_box, [("SCORE", "SCORE", "SCORETITLE"), ("COMBO", "COMBO", "COMBOTITLE"),
                                   ("MOVE POINTS", "POINTS", None)], score_touch)
    if record_box:
        card_rows(win, record_box, [("RECORD", "TOPSCORE", "LR_LAPTIME1")], record_touch, value_px=20)
    x, y, w, h = bonus_box

    def put(kind, id_, b, **props):
        win.add(kind, id_, b, scaled(b, bonus_box, bonus_touch) if bonus_touch else None, **props)

    put("Box", "BONUSPANEL", bonus_box, Colour="158 8 12 22", Texture=panel("exhud_card", 400, 400, radius=0.06), UVs=TEX)
    put("Text", "BONUS_TEXT", (x + 12, y + 6, w - 24, 18), Colour="0 0 0 0", Caption=win.caption("BONUS MOVE"),
        Font=font(HEAVY, 13, GREY), Align="Left")
    put("Text", "REGIONMESSAGE", (x + 12, y + 26, w - 24, h - 32), Colour="0 0 0 0", Font=font(HEAVY, 22),
        Align="Left", HudColour="text")
    # The moves as the game lists them, newest highlighted (the game's fonts).
    win.add("Menu", "MENU", (228, 90, 506, 177), None, Colour="0 255 255 255", Font="goodtime11 180 255 255 255",
            HighFont="goodtime16_outline 255 0 255 0", MenuType="VERTICAL", ItemHeight="0.040000",
            OptionCentered="", Align="Centre", AddItem="19 0.00 none -1")


def speed_box(win, box, touch=None):
    """The speed challenge's speed (hidden in the other challenges)."""
    x, y, w, h = box

    def put(kind, id_, b, **props):
        win.add(kind, id_, b, scaled(b, box, touch) if touch else None, **props)

    put("Box", "SPEEDCHALLENGEBG", box, Colour="158 8 12 22", Texture=panel("exhud_card", 400, 400, radius=0.06), UVs=TEX)
    put("Text", "SPEEDCHALLENGE_TITLE", (x + 12, y + 4, w - 24, 17), Colour="0 0 0 0", Caption=win.caption("SPEED"),
        Font=font(HEAVY, 13, GREY), Align="Left")
    put("Text", "SPEEDCHALLENGE", (x + 12, y + 20, w - 24, h - 24), Colour="0 0 0 0", Font=font(HEAVY, 40),
        Align="Right", HudColour="text")


def boost(win, b, touch=None):
    """The turbo's boost, a thin bar (hidden without a turbo)."""
    win.add("Box", "TURBO1", b, touch, Colour="40 255 255 255")
    win.add("Meter", "TURBO1", b, touch, Colour=ORANGE, MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")


def juiced(mode):
    """Loyal: the game's own pieces in its places, drawn sharp."""
    win = Window()
    common(win, touch_dx=90, touch_top=150)  # on touch clear of the times under LAP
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
        ("Box", "LAPPANEL", lap, dict(Colour=DARK, Texture=skew, UVs=TEX)),
        ("Box", "LAPFRAME", lap, dict(Colour="255 255 255 255", Texture=skew_frame, UVs=TEX, HudColour="panel")),
        ("Text", "LAP1", (56, 46, 44, 52), dict(Colour="0 0 0 0", Font=font(HEAVY, 44), Align="Right")),
        ("Text", "LAPNUM1", (102, 56, 80, 38), dict(Colour="0 0 0 0", Font=font(BOLD, 22, GREY), Align="Left")),
    ])
    pos = (750, 46, 170, 52)
    group(pos_d, [
        ("Text", "POSLABEL", (756, 26, 156, 20), dict(Colour="0 0 0 0", Caption=win.caption("POSITION"), Font=font(HEAVY, 16), Align="Right", HudColour="text")),
        ("Box", "POSPANEL", pos, dict(Colour=DARK, Texture=skew, UVs=TEX)),
        ("Box", "POSFRAME", pos, dict(Colour="255 255 255 255", Texture=skew_frame, UVs=TEX, HudColour="panel")),
        ("Text", "POS1", (790, 46, 52, 52), dict(Colour="0 0 0 0", Font=font(HEAVY, 44), Align="Right")),
        ("Text", "POSTH1", (843, 50, 30, 22), dict(Colour="0 0 0 0", Font=font(HEAVY, 17), Align="Left")),
        ("Text", "POSNUM1", (870, 56, 46, 38), dict(Colour="0 0 0 0", Font=font(BOLD, 22, GREY), Align="Left")),
    ])
    # The times: current, best (circuits), the record. The record's row fades
    # as the game fades its own (LR_LAPTIME1 its label, which the game fills,
    # "TARGET" in a challenge; DIGITAL_BG_RECORD1 its frame). Show Off's
    # record is its top score.
    rows = [(time_label(mode), "TIME1", "TIMELABEL0", "TIMEPANEL0", "TIMEFRAME0")]
    if mode == "race":
        rows.append(("BEST", "BEST", "TIMELABEL1", "TIMEPANEL1", "TIMEFRAME1"))
    rows.append(("LAP RECORD" if mode == "race" else "RECORD", "TOPSCORE" if mode == "cruise" else "LR_TIME1",
                 "LR_LAPTIME1", "LR_LAPTIME1", "DIGITAL_BG_RECORD1"))
    items = []
    for i, (label, id_, label_id, fill_id, frame_id) in enumerate(rows):
        y = 112 + 57 * i
        items += [
            ("Text", label_id, (44, y - 2, 196, 19), dict(Colour="0 0 0 0", Caption=win.caption(label), Font=font(HEAVY, 15, "255 205 210 220"), Align="Left")),
            ("Box", fill_id, (40, y + 17, 200, 36), dict(Colour=DARK, Texture=row, UVs=TEX)),
            ("Box", frame_id, (40, y + 17, 200, 36), dict(Colour="255 255 255 255", Texture=row_frame, UVs=TEX, HudColour="panel")),
            ("Text", id_, (58, y + 17, 176, 36), dict(Colour="0 0 0 0", Font=font(BOLD, 22), Align="Left")),
        ]
    # On touch the times shrink to 80 % under the LAP box (their letters too).
    times, times_t = (40, 110, 200, 170), (270, 92, 160, 136)
    for kind, id_, b, props in items:
        win.add(kind, id_, b, scaled(b, times, times_t), **props)

    # Respect, under the place (under pause on touch).
    respect(win, 800, 112, (448, 84), size=0.9)
    if mode == "solo":
        speed_box(win, (750, 26, 170, 80), (520, 10, 170, 80))
    if mode == "cruise":
        cruise_pieces(win, (730, 26, 190, 160), (530, 10, 170, 143), (40, 420, 260, 64), (300, 420, 190, 47))

    # The map: a dark disc, its glow and its ring in the HUD's colour.
    m, mt = (40, 356, 150, 150), (305, 394, 130, 130)
    d, r, g = disc("exhud_disc"), ring("exhud_ring", thickness=0.018), glow("exhud_glow")
    glow_box = (m[0] - 12, m[1] - 12, m[2] + 24, m[3] + 24)
    race_map(win, m, mt, [
        ("Box", "MAPGLOW", glow_box, scaled(glow_box, m, mt), dict(Colour="140 255 255 255", Texture=g, UVs=TEX, HudColour="panel 140")),
        ("Box", "MAPDISC", m, mt, dict(Colour="190 8 12 22", Texture=d, UVs=TEX)),
    ], inset=0.02)
    win.add("Box", "MAPRING", m, mt, Colour="255 255 255 255", Texture=r, UVs=TEX, HudColour="panel")

    # The dial: revs round the edge (red past 85 %), gear, speed, boost, nitrous.
    c, ct = (736, 334, 184, 184), (500, 366, 160, 160)

    def dial(kind, id_, b, **props):
        win.add(kind, id_, b, scaled(b, c, ct), **props)

    glow_c = (c[0] - 14, c[1] - 14, c[2] + 28, c[3] + 28)
    dial("Box", "DIALGLOW", glow_c, Colour="140 255 255 255", Texture=g, UVs=TEX, HudColour="panel 140")
    dial("Box", "DIALDISC", c, Colour="195 8 12 22", Texture=d, UVs=TEX)
    inner = (c[0] + 12, c[1] + 12, c[2] - 24, c[3] - 24)
    dial("Meter", "REVS1", inner, Colour="255 255 255 255", MeterArc="-135 270 0.13", MeterBackColour="40 255 255 255",
         MeterRedFrom="0.85 255 255 64 64", HudColour="bright")
    dial("Box", "DIALRING", c, Colour="255 255 255 255", Texture=r, UVs=TEX, HudColour="panel")
    dial("Text", "GEAR1", (c[0], c[1] + 30, c[2], 40), Colour="0 0 0 0", Font=font(HEAVY, 30), Align="Centre")
    dial("Text", "SPEED1", (c[0], c[1] + 76, c[2] * 0.64, 46), Colour="0 0 0 0", Font=font(HEAVY, 40), Align="Right")
    dial("Text", "MPH1", (c[0] + c[2] * 0.66, c[1] + 86, 60, 30), Colour="0 0 0 0", Font=font(HEAVY, 15), Align="Left", HudColour="text")
    b = (c[0] + c[2] * 0.3, c[1] + c[2] * 0.72, c[2] * 0.4, 5)
    boost(win, b, scaled(b, c, ct))
    nos = (c[0] + c[2] * 0.3, c[1] + c[2] * 0.79, c[2] * 0.4, 7)
    dial("Box", "NOSBG", nos, Colour="40 255 255 255")
    dial("Meter", "NOSMETER1", nos, Colour=NOS, MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    dial("Text", "NOSBG", (c[0], c[1] + c[2] * 0.83, c[2], 18), Colour="0 0 0 0", Caption=win.caption("N2O"), Font=font(HEAVY, 13, "255 255 143 229"), Align="Centre")
    drop(win, mode)
    shrink(win, JUICED_SIZE, skip=COMMON | {"MENU"}, touch_k=JUICED_TOUCH_SIZE.get(mode))
    return win


def arc(mode):
    """Speed, gear and a segmented rev arc at the bottom centre."""
    win = Window()
    common(win)
    pos_d, times_d = (290, -22), (-204, -20)
    # Place and lap, top left (place's spot: the speed box, the score).
    lap_y = 80 if mode == "race" else 28
    for kind, id_, b, props in [
        ("Text", "POS1", (40, 28, 40, 52), dict(Font=font(HEAVY, 52), Align="Right")),
        ("Text", "POSNUM1", (82, 40, 60, 36), dict(Font=font(BOLD, 24, GREY), Align="Left")),
        ("Text", "LAPLABEL", (40, lap_y, 40, 18), dict(Caption=win.caption("LAP"), Font=font(HEAVY, 15), Align="Left", HudColour="text")),
        ("Text", "LAP1", (76, lap_y, 14, 18), dict(Font=font(HEAVY, 15), Align="Right")),
        ("Text", "LAPNUM1", (91, lap_y, 40, 18), dict(Font=font(HEAVY, 15), Align="Left")),
    ]:
        win.add(kind, id_, b, moved(b, *pos_d), Colour="0 0 0 0", **props)
    if mode == "solo":
        speed_box(win, (40, 28, 160, 74), (296, 6, 140, 65))
    if mode == "cruise":
        cruise_pieces(win, (40, 28, 170, 150), (296, 6, 140, 124), (40, 410, 260, 64), (40, 180, 200, 50))
    # Times, top right: the time, then best (circuits) or the record.
    second = {"race": ("BEST", "BEST", "BESTLABEL"), "cruise": ("RECORD", "TOPSCORE", "LR_LAPTIME1")}.get(
        mode, ("RECORD", "LR_TIME1", "LR_LAPTIME1"))
    for kind, id_, b, props in [
        ("Text", "TIME1", (730, 28, 190, 34), dict(Font=font(BOLD, 30), Align="Right")),
        ("Text", second[2], (730, 62, 120, 20), dict(Caption=win.caption(second[0]), Font=font(BOLD, 15, GREY), Align="Right")),
        ("Text", second[1], (852, 62, 68, 20), dict(Font=font(BOLD, 15, GREY), Align="Right")),
    ]:
        win.add(kind, id_, b, moved(b, *times_d), Colour="0 0 0 0", **props)
    respect(win, 810, 96, (600, 66), size=0.8)
    # The map, a rounded square bottom left (by VIEW on touch).
    m, mt = (40, 366, 150, 150), (810, 74, 130, 130)
    sq = panel("exhud_square", 300, 300, radius=0.12)
    sq_frame = panel("exhud_square_frame", 300, 300, radius=0.12, outline=0.01)
    race_map(win, m, mt, [
        ("Box", "MAPPANEL", m, mt, dict(Colour="158 8 12 22", Texture=sq, UVs=TEX)),
    ], inset=0.06)
    win.add("Box", "MAPFRAME", m, mt, Colour="72 255 255 255", Texture=sq_frame, UVs=TEX)
    # The cluster.
    c, ct = (360, 290, 240, 240), (375, 316, 210, 210)

    def cl(kind, id_, b, **props):
        win.add(kind, id_, b, scaled(b, c, ct), **props)

    face = (c[0] + 20, c[1] + 20, 200, 200)
    cl("Box", "CLUSTERDISC", face, Colour="140 8 12 22", Texture=disc("exhud_disc"), UVs=TEX)
    cl("Meter", "REVS1", face, Colour="255 255 255 255", MeterArc="-120 240 0.16", MeterSegments="20 0.17",
       MeterBackColour="46 255 255 255", MeterRedFrom="0.85 255 255 64 64", HudColour="bright")
    cl("Text", "SPEED1", (c[0], c[1] + 72, c[2], 64), Colour="0 0 0 0", Font=font(HEAVY, 64), Align="Centre")
    cl("Text", "MPH1", (c[0], c[1] + 136, c[2], 18), Colour="0 0 0 0", Font=font(HEAVY, 14, GREY), Align="Centre")
    plate = panel("exhud_plate", 92, 80, radius=0.2)
    cl("Box", "GEARPLATE", (c[0] + 97, c[1] + 163, 46, 40), Colour="255 255 255 255", Texture=plate, UVs=TEX, HudColour="panel")
    cl("Text", "GEAR1", (c[0] + 97, c[1] + 163, 46, 40), Colour="0 0 0 0", Font=font(HEAVY, 28), Align="Centre")
    b = (c[0] + 53, c[1] + 228, 134, 4)
    boost(win, b, scaled(b, c, ct))
    nos = (c[0] + 53, c[1] + 237, 134, 6)
    cl("Box", "NOSBG", nos, Colour="46 255 255 255")
    cl("Meter", "NOSMETER1", nos, Colour=NOS, MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    drop(win, mode)
    return win


def minimal(mode):
    """One pill at the top, speed over a thin rev bar at the bottom."""
    win = Window()
    common(win)
    dy = 42  # the pill under the pause key on touch
    # The pill's pieces side by side, what the window lacks left out.
    parts = []
    if mode in ("race", "sprint"):
        parts += [("Text", "PLABEL", 20, dict(Caption=win.caption("P"), Font=font(BOLD, 20), Align="Right", HudColour="text")),
                  ("Text", "POS1", 16, dict(Font=font(BOLD, 20), Align="Right")),
                  ("Text", "POSNUM1", 40, dict(Font=font(BOLD, 20, GREY), Align="Left")),
                  ("Box", "SEP1", 1.5, dict(Colour="77 255 255 255"))]
    if mode == "race":
        parts += [("Text", "LAPLABEL", 44, dict(Caption=win.caption("LAP"), Font=font(BOLD, 20), Align="Right", HudColour="text")),
                  ("Text", "LAP1", 14, dict(Font=font(BOLD, 20), Align="Right")),
                  ("Text", "LAPNUM1", 36, dict(Font=font(BOLD, 20, GREY), Align="Left")),
                  ("Box", "SEP2", 1.5, dict(Colour="77 255 255 255"))]
    if mode == "cruise":
        parts += [("Text", "SCORETITLE", 64, dict(Caption=win.caption("SCORE"), Font=font(BOLD, 20), Align="Right", HudColour="text")),
                  ("Text", "SCORE", 80, dict(Font=font(BOLD, 20), Align="Right")),
                  ("Text", "COMBO", 44, dict(Font=font(BOLD, 20, GREY), Align="Right")),
                  ("Box", "SEP1", 1.5, dict(Colour="77 255 255 255"))]
    parts += [("Text", "TIME1", 96, dict(Font=font(BOLD, 20), Align="Left"))]
    gaps = {"Box": 8}
    width = sum(w + gaps.get(k, 2) * 2 for k, _, w, _ in parts) + 20
    x = 480 - width / 2 + 10
    pill = panel("exhud_pill", 640, 80, radius=0.5)
    win.add("Box", "PILL", (480 - width / 2, 20, width, 40), (480 - width / 2, 20 + dy, width, 40), Colour="168 8 12 22", Texture=pill, UVs=TEX)
    for kind, id_, w, props in parts:
        x += gaps.get(kind, 2)
        b = (x, 30, w, 20) if kind == "Box" else (x, 20, w, 40)
        win.add(kind, id_, b, moved(b, 0, dy), **dict(dict(Colour="0 0 0 0") if kind == "Text" else {}, **props))
        x += w + gaps.get(kind, 2)
    # Under the pill: the record (or best) while it shows.
    second = {"race": ("BEST", "BEST", "BESTLABEL"), "cruise": ("RECORD", "TOPSCORE", "LR_LAPTIME1")}.get(
        mode, ("RECORD", "LR_TIME1", "LR_LAPTIME1"))
    for kind, id_, b, props in [
        ("Text", second[2], (380, 62, 96, 18), dict(Caption=win.caption(second[0]), Font=font(BOLD, 14, GREY), Align="Right")),
        ("Text", second[1], (484, 62, 96, 18), dict(Font=font(BOLD, 14, GREY), Align="Left")),
    ]:
        win.add(kind, id_, b, moved(b, 0, dy), Colour="0 0 0 0", **props)
    respect(win, 850, 22, (668, 64), size=0.7)
    if mode == "solo":
        speed_box(win, (36, 20, 140, 70), (330, 106, 120, 60))
    if mode == "cruise":
        card_rows(win, (36, 20, 140, 48), [("MOVE POINTS", "POINTS", None)], (36, 76, 120, 41), value_px=20)
        cruise_pieces(win, None, None, (36, 430, 220, 56), (36, 330, 180, 46))
    win.add("Text", "SPEED1", (360, 418, 172, 60), None, Colour="0 0 0 0", Font=font(HEAVY, 60), Align="Right")
    win.add("Text", "GEAR1", (540, 422, 40, 28), None, Colour="0 0 0 0", Font=font(HEAVY, 26), Align="Left", HudColour="text")
    win.add("Text", "MPH1", (540, 452, 60, 16), None, Colour="0 0 0 0", Font=font(HEAVY, 12, GREY), Align="Left")
    win.add("Meter", "REVS1", (360, 486, 240, 6), None, Colour="255 255 255 255", MeterType="HORIZONTAL",
            MeterSegments="16 0.2", MeterBackColour="51 255 255 255", MeterRedFrom="0.8125 255 255 64 64", HudColour="bright")
    win.add("Box", "NOSBG", (420, 498, 120, 3), None, Colour="46 255 255 255")
    win.add("Meter", "NOSMETER1", (420, 498, 120, 3), None, Colour=NOS, MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    boost(win, (420, 504, 120, 2))
    m, mt = (36, 394, 110, 110), (820, 80, 110, 110)
    race_map(win, m, mt, [
        ("Box", "MAPPANEL", m, mt, dict(Colour="115 8 12 22", Texture=panel("exhud_square", 300, 300, radius=0.12), UVs=TEX)),
    ], inset=0.05)
    drop(win, mode)
    return win


def strip(mode):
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
    win.add("Box", "STRIP", S, St, Colour="190 8 12 22", Texture=bar, UVs=TEX)
    win.add("Box", "STRIPFRAME", S, St, Colour="36 255 255 255", Texture=bar_frame, UVs=TEX)
    win.add("Meter", "REVS1", (S[0] + 8, S[1] + 1, S[2] - 16, 5), on_strip((S[0] + 8, S[1] + 1, S[2] - 16, 5)),
            Colour="255 255 255 255", MeterType="HORIZONTAL", MeterSegments="24 0.12", MeterBackColour="40 255 255 255",
            MeterRedFrom="0.833 255 255 64 64", HudColour="bright")
    row = (S[1] + 8, 46)
    # The left: place and lap; a challenge's speed; Show Off's score and combo.
    left = []
    if mode in ("race", "sprint"):
        left += [("POSLABEL", "POS", "POS1", "POSNUM1", 22)]
    if mode == "race":
        left += [("LAPLABEL", "LAP", "LAP1", "LAPNUM1", 18)]
    x = 42
    for label_id, label, value, of, w in left:
        put("Text", label_id, (x, row[0], 36, row[1]), Colour="0 0 0 0", Caption=win.caption(label), Font=font(HEAVY, 14), Align="Left", HudColour="text")
        put("Text", value, (x + 36, row[0], w, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 30), Align="Right")
        put("Text", of, (x + 37 + w, row[0] + 4, 34, row[1]), Colour="0 0 0 0", Font=font(BOLD, 17, GREY), Align="Left")
        x += 108
    if mode == "solo":
        put("Text", "SPEEDCHALLENGE_TITLE", (x, row[0], 60, row[1]), Colour="0 0 0 0", Caption=win.caption("SPEED"), Font=font(HEAVY, 14), Align="Left", HudColour="text")
        put("Text", "SPEEDCHALLENGE", (x + 60, row[0], 60, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 30), Align="Right")
    if mode == "cruise":
        put("Text", "SCORETITLE", (x, row[0], 60, row[1]), Colour="0 0 0 0", Caption=win.caption("SCORE"), Font=font(HEAVY, 14), Align="Left", HudColour="text")
        put("Text", "SCORE", (x + 56, row[0], 90, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 30), Align="Right")
        put("Text", "COMBO", (x + 150, row[0] + 4, 50, row[1]), Colour="0 0 0 0", Font=font(BOLD, 17, GREY), Align="Left")
        put("Text", "POINTS", (x + 200, row[0] + 4, 60, row[1]), Colour="0 0 0 0", Font=font(BOLD, 17, GREY), Align="Right")
    put("Text", "SPEED1", (380, row[0], 92, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 36), Align="Right")
    put("Text", "MPH1", (476, row[0] + 2, 40, row[1]), Colour="0 0 0 0", Font=font(HEAVY, 12, GREY), Align="Left")
    plate = panel("exhud_plate", 92, 80, radius=0.2)
    put("Box", "GEARPLATE", (518, row[0] + 6, 38, 34), Colour="255 255 255 255", Texture=plate, UVs=TEX, HudColour="panel")
    put("Text", "GEAR1", (518, row[0] + 6, 38, 34), Colour="0 0 0 0", Font=font(HEAVY, 24), Align="Centre")
    put("Box", "NOSBG", (566, row[0] + 18, 60, 5), Colour="46 255 255 255")
    put("Meter", "NOSMETER1", (566, row[0] + 18, 60, 5), Colour=NOS, MeterType="HORIZONTAL", MeterBackColour="0 0 0 0")
    b = (566, row[0] + 26, 60, 3)
    boost(win, b, on_strip(b))
    second = {"race": ("BEST", "BEST", "BESTLABEL"), "cruise": ("REC", "TOPSCORE", "LR_LAPTIME1")}.get(
        mode, ("REC", "LR_TIME1", "LR_LAPTIME1"))
    put("Text", "TIME1", (690, row[0], 110, row[1]), Colour="0 0 0 0", Font=font(BOLD, 24), Align="Right")
    put("Text", second[2], (812, row[0] + 2, 40, row[1]), Colour="0 0 0 0", Caption=win.caption(second[0]), Font=font(BOLD, 13, GREY), Align="Left")
    put("Text", second[1], (850, row[0] + 2, 70, row[1]), Colour="0 0 0 0", Font=font(BOLD, 15, GREY), Align="Right")
    respect(win, 830, 86, (712, 118), size=0.75)
    if mode == "cruise":
        cruise_pieces(win, None, None, (36, 430, 240, 56), (36, 330, 200, 47))
    m, mt = (36, 380, 130, 130), (820, 132, 116, 116)
    race_map(win, m, mt, [
        ("Box", "MAPDISC", m, mt, dict(Colour="153 8 12 22", Texture=disc("exhud_disc"), UVs=TEX)),
    ], inset=0.02)
    win.add("Box", "MAPRING", m, mt, Colour="77 255 255 255", Texture=ring("exhud_ring", thickness=0.018), UVs=TEX)
    drop(win, mode)
    return win


# The readouts the race gives the HUD's text colour itself (RaceHud::open).
READOUTS = {"SPEED1", "GEAR1", "TIME1", "LR_TIME1", "BEST", "SCORE", "POINTS", "COMBO", "REGIONMESSAGE", "TOPSCORE",
            "SPEEDCHALLENGE"}


def readable(make):
    """`make` with its coloured texts in the lighter of the HUD's two colours:
    seven of the garage's eleven HUD colours have black text, made for the
    game's light panels and lost on these dark ones. The gear on its plate
    (the panel's colour) keeps the text colour, as the game pairs them."""

    def made(mode):
        win = make(mode)
        plate = any(e[1] == "GEARPLATE" for e in win.elements)
        for kind, id_, _box, _touch, props in win.elements:
            if kind != "Text" or (id_ == "GEAR1" and plate):
                continue
            if id_ in READOUTS or props.get("HudColour") == "text":
                props["HudColour"] = "bright"
        return win

    return made


DESIGNS = {id_: readable(make) for id_, make in
           {"juiced": juiced, "arc": arc, "minimal": minimal, "strip": strip}.items()}


# --- Split screen ------------------------------------------------------------
# hud_split: player 1 in the top half, player 2 in the bottom one. Each half
# is the design's circuit HUD without the map, the best lap and the record,
# at SPLIT_SIZE towards its half's corners (pieces in the middle stay in the
# middle). Player 2's ids are the game's second seat's (SPEED1 -> SPEED2;
# the race's SeatWindow::seatId), the design's own made unique, and its
# HUD-coloured pieces take player 2's colour (HudSeat 2).

SPLIT_SIZE = 0.65
SPLIT_DROP = MAP_IDS | BEST_IDS | COMMON | {
    "LR_TIME1", "LR_LAPTIME1", "DIGITAL_BG_RECORD1", "TIMELABEL1", "TIMEPANEL1", "TIMEFRAME1",
    "RESPECT", "RESPECT_ICON", "RESPECT_TEXT", "MENU"}


def seat_id(id_):
    """Player 2's id for player 1's (as the race maps them)."""
    if id_ in ("NOSBG", "CURVEWARNING", "LAPSTXT", "NEWBOX", "CURRENT"):
        return id_ + "2"
    if len(id_) >= 2 and id_[-1] == "1" and not id_[-2].isdigit():
        return id_[:-1] + "2"
    return id_


# How far from the middle a piece keeps to it (the strip: the whole bar).
SPLIT_MIDDLE = {"strip": W / 2}


def split_window(design, middle=200):
    k = SPLIT_SIZE
    win = Window()
    race = design("race")
    win.add("Box", "DIVIDER", (0, 268, 960, 4), None, Colour="255 0 0 0")
    for seat, top in ((1, 0), (2, 270)):
        for kind, id_, (x, y, w, h), _touch, props in race.elements:
            if id_ in SPLIT_DROP:
                continue
            cx = x + w / 2
            ax = W / 2 if abs(cx - W / 2) <= middle else 0 if cx < W / 2 else W
            ay = 0 if y + h / 2 < H / 2 else H
            box = (ax + (x - ax) * k, top + ay / 2 + (y - ay) * k, w * k, h * k)
            props = dict(props)
            font_ = props.get("Font")
            if font_ and "@" in font_.split()[0]:
                name, size = font_.split()[0].split("@")
                props["Font"] = " ".join(["%s@%g" % (name, round(float(size) * k, 1))] + font_.split()[1:])
            if seat == 2:
                new = seat_id(id_)
                id_ = new if new != id_ else id_ + "_P2"
                if "HudColour" in props:
                    props["HudSeat"] = "2"
            win.add(kind, id_, box, None, **props)
        # The seat's messages across its half, its countdown (placed by the
        # race), and its WINNER (the box the race moves over its half).
        n = str(seat)
        win.box("COUNTDOWN" + n, (438, top + 63, 75, 55))
        win.add("Text", "MSG" + n, (0, top + 70, 960, 27), None, Colour="0 0 0 0", Font="goodtime12_outline 255 255 255 255", Align="Centre")
        win.add("Text", "WRONGWAY" + n, (300, top + 43, 360, 21), None, Colour="0 0 0 0", Font="goodtime11 255 255 255 255", Align="Centre")
        win.add("Text", "SPLIT" + n, (0, top + 100, 960, 21), None, Colour="0 0 0 0", Font=GAME_SMALL, Align="Centre")
        win.add("Text", "DRIVERAID" + n, (300, top + 122, 360, 21), None, Colour="0 0 0 0", Font=GAME_SMALL, Align="Centre")
    for seat, y in ((1, 135), (2, 370)):
        win.add("Box", "WINNERBOX%d" % seat, (0, 675, 960, 268), None, InactivePos="0.000 0.000", Colour="150 8 12 22")
        win.add("Text", "WINNER%d" % seat, (192, y, 576, 54), None, Colour="0 0 0 0", Caption=win.caption("WINNER"),
                Font=font(HEAVY, 48), Align="Centre", HudColour="bright", **({"HudSeat": "2"} if seat == 2 else {}))
    return win


def main():
    for id_, make in DESIGNS.items():
        for mode, window in WINDOWS.items():
            make(mode).write(os.path.join(MOD, "options", "design", id_, "ui", "windows", window + ".ui"))
        split_window(make, SPLIT_MIDDLE.get(id_, 200)).write(os.path.join(MOD, "options", "design", id_, "ui", "windows", "hud_split.ui"))
    out = os.path.join(MOD, "ui", "textures")
    os.makedirs(out, exist_ok=True)
    for name, img in TEXTURES.items():
        img.save(os.path.join(out, name + ".png"))
    print("%d designs x %d windows, %d pictures" % (len(DESIGNS), len(WINDOWS) + 1, len(TEXTURES)))


if __name__ == "__main__":
    main()
