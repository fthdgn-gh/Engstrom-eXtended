"""Writes the Smoke & Sparks mod's effects, one file per strength:
mods/SmokeAndSparks/options/strength/<id>/effects/smoke_and_sparks.txt.

Each effect starts as the game's own (SAME_AS, read from the player's
install) and changes only the keys below. The game scales a SMOKE's or a
SPARKS' NUM_POINTS, START_SIZE and GROWTH_RATE by its detail level each time
it reads an effect, so these three are always given: copied, they would be
scaled twice.

    python tools/make_smoke_and_sparks.py
"""

import os

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "mods", "SmokeAndSparks"))
STRENGTHS = ("more", "heavy", "extreme")

# effect, what it starts as, {key: a value for each strength}
EFFECTS = [
    ("skid_tarmac", "skid_base", {  # tyre smoke
        "NUM_POINTS": (33, 36, 40), "START_SIZE": (52, 55, 60), "GROWTH_RATE": (160, 175, 195),
        "COLOUR_START": ("140 140 140 88", "150 150 150 98", "160 160 160 110"),
        "COLOUR_END": ("140 140 140 0", "150 150 150 0", "160 160 160 0"),
        "COLOUR_VARY": ("30 30 30 0",) * 3, "MAX_VIS_SIZE": (0.2, 0.21, 0.23)}),
    ("skid_sand", "skid_sand", {  # dust
        "NUM_POINTS": (33, 36, 40), "START_SIZE": (28, 31, 35), "GROWTH_RATE": (270, 290, 320),
        "MAX_VIS_SIZE": (0.2, 0.21, 0.23)}),
    ("chassis_sparks", "chassis_sparks", {  # scrapes
        "NUM_POINTS": (200, 300, 450), "START_SIZE": (9, 10, 12), "GROWTH_RATE": (0.03, 0.03, 0.03),
        "EMIT_SPEED": (1150, 1300, 1600)}),
    ("explode_sparks", "explode_sparks", {  # crashes
        "NUM_POINTS": (90, 140, 220), "START_SIZE": (9, 10, 12), "GROWTH_RATE": (0.02, 0.02, 0.02),
        "EMIT_SPEED": (1200, 1400, 1700)}),
    ("chassis_smoke", "chassis_smoke", {
        "NUM_POINTS": (55, 60, 70), "START_SIZE": (32, 35, 39), "GROWTH_RATE": (0.11, 0.12, 0.13)}),
    ("explode_smoke", "explode_smoke", {
        "NUM_POINTS": (55, 60, 70), "START_SIZE": (32, 35, 39), "GROWTH_RATE": (0.11, 0.12, 0.13)}),
    ("nitro", "nitro", {
        "NUM_POINTS": (55, 62, 70), "START_SIZE": (33, 36, 40), "GROWTH_RATE": (0.1, 0.11, 0.12),
        "EMIT_SPEED": (120, 140, 165)}),
]


def main():
    for i, strength in enumerate(STRENGTHS):
        lines = ["// Written by tools/make_smoke_and_sparks.py."]
        for name, base, keys in EFFECTS:
            lines += ["", "[BeginEffect] " + name, "SAME_AS " + base]
            lines += ["%s %s" % (key, values[i]) for key, values in keys.items()]
            lines += ["[EndEffect]"]
        folder = os.path.join(ROOT, "options", "strength", strength, "effects")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, "smoke_and_sparks.txt"), "w", encoding="ascii", newline="\n") as f:
            f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
