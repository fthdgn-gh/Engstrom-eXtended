"""Writes Menu Sounds' styles (mods/MenuSounds/options/style/<id>/sounds/ui/):
the menus' sounds made here from oscillators and noise, nothing recorded,
in place of the game's by name (Engstrom's docs/port/modding.md, "Sound
packs"):

    select   the selection moves (often: short and light)
    click    a choice is made
    swoosh   a menu row slides in (one per row: soft)
    no       something is not allowed
    warning  a warning message

Each is a 16-bit mono WAV, as loud as the game's (its RMS a little below
theirs: select 0.12, click 0.09, swoosh 0.08, no 0.23, warning 0.30), its
peak at most 0.9. The same output every run (the noise is seeded).

    python tools/make_menu_sounds.py

Add a style to STYLES, run this, and name it in mods/MenuSounds/mod.toml's
choices. Needs only Python.
"""

import math
import os
import random
import struct
import wave

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
OPTION = os.path.join(ROOT, "mods", "MenuSounds", "options", "style")
RATE = 44100
TAU = 2.0 * math.pi

# The RMS each sound is scaled to (a dense wave, the chip style's square,
# then peaks lower than a sine's at the same loudness).
LEVEL = {"select": 0.10, "click": 0.085, "swoosh": 0.065, "no": 0.2, "warning": 0.22}
MAX_PEAK = 0.9


# --- Building blocks: each returns a list of floats at RATE. ---


def silence(seconds):
    return [0.0] * int(seconds * RATE)


def mix(*parts):
    """Sums (start seconds, samples) pairs into one sound."""
    end = max(int(start * RATE) + len(s) for start, s in parts)
    out = [0.0] * end
    for start, s in parts:
        o = int(start * RATE)
        for i, v in enumerate(s):
            out[o + i] += v
    return out


def envelope(n, attack, decay):
    """A quick rise over `attack` s, then an exponential fall (time constant
    `decay` s), and to zero over the last 4 ms: a note cut while it still
    sounds would click."""
    a = max(1, int(attack * RATE))
    r = min(n, int(0.004 * RATE))
    env = [(i / a) if i < a else math.exp(-(i - a) / (decay * RATE)) for i in range(n)]
    for i in range(r):
        env[n - 1 - i] *= i / r
    return env


def tone(freq, seconds, attack=0.002, decay=0.05, harmonics=((1, 1.0),), glide=1.0):
    """Partials of `freq` (number, level), the pitch moving to freq * glide."""
    n = int(seconds * RATE)
    env = envelope(n, attack, decay)
    out = []
    phase = 0.0
    for i in range(n):
        f = freq * (glide ** (i / n))
        phase += TAU * f / RATE
        v = 0.0
        for k, level in harmonics:
            if f * k < RATE * 0.45:  # no partial past what the rate holds
                v += level * math.sin(phase * k)
        out.append(v * env[i])
    return out


def square(freq, seconds, attack=0.001, decay=0.06, duty=0.5, glide=1.0, steps=None):
    """A chip-style pulse wave, softened by a one-pole low-pass (6 kHz).
    `steps`: (seconds, frequency) pitch changes (an arpeggio)."""
    n = int(seconds * RATE)
    env = envelope(n, attack, decay)
    out, phase, lp = [], 0.0, 0.0
    k = 1.0 - math.exp(-TAU * 6000.0 / RATE)
    for i in range(n):
        f = freq * (glide ** (i / n))
        if steps:
            for at, sf in steps:
                if i >= at * RATE:
                    f = sf
        phase = (phase + f / RATE) % 1.0
        v = 1.0 if phase < duty else -1.0
        lp += k * (v - lp)
        out.append(lp * env[i])
    return out


def bell(freq, seconds, ratio=3.5, index=2.0, decay=0.15, attack=0.001):
    """Two-operator FM: a struck, glassy tone, brighter at the strike."""
    n = int(seconds * RATE)
    env = envelope(n, attack, decay)
    out = []
    for i in range(n):
        t = i / RATE
        mod = index * env[i] * math.sin(TAU * freq * ratio * t)
        out.append(math.sin(TAU * freq * t + mod) * env[i])
    return out


def whoosh(seconds, f0, f1, q=1.2, seed=1, steps=None):
    """Noise through a band-pass sweeping f0 -> f1, rising and falling
    (sin^2). `steps`: hold each noise value this many samples (chip noise)."""
    rnd = random.Random(seed)
    n = int(seconds * RATE)
    low = band = 0.0
    out, held = [], 0.0
    for i in range(n):
        x = i / n
        if steps is None or i % steps == 0:
            held = rnd.uniform(-1.0, 1.0)
        f = f0 * (f1 / f0) ** x
        c = 2.0 * math.sin(math.pi * min(f, RATE * 0.2) / RATE)
        # State variable filter (Chamberlin).
        low += c * band
        high = held - low - band / q
        band += c * high
        out.append(band * math.sin(math.pi * x) ** 2)
    return out


def room(s, delays=(0.023, 0.037, 0.051), feedback=0.25, tail=0.08):
    """A little space: a few feedback echoes, short."""
    out = s + [0.0] * int(tail * RATE)
    for d in delays:
        k = int(d * RATE)
        for i in range(k, len(out)):
            out[i] += out[i - k] * feedback / len(delays)
    return out


# --- The styles: name -> sound -> samples. ---


def chrome():
    soft = ((1, 1.0), (2, 0.25), (3, 0.08))
    return {
        "select": tone(1318.5, 0.09, decay=0.022, harmonics=soft, glide=0.97),
        "click": room(mix(
            (0.0, tone(880.0, 0.14, decay=0.045, harmonics=soft)),
            (0.055, tone(1318.5, 0.2, decay=0.06, harmonics=soft)),
        )),
        "swoosh": whoosh(0.15, 700.0, 5200.0, q=1.4, seed=7),
        "no": mix(
            (0.0, tone(440.0, 0.16, decay=0.06, harmonics=((1, 1.0), (3, 0.3), (5, 0.1)))),
            (0.12, tone(311.1, 0.26, decay=0.09, harmonics=((1, 1.0), (3, 0.3), (5, 0.1)))),
        ),
        "warning": mix(
            (0.0, tone(1046.5, 0.08, decay=0.04, harmonics=((1, 1.0), (3, 0.2)))),
            (0.11, tone(1046.5, 0.12, decay=0.05, harmonics=((1, 1.0), (3, 0.2)))),
        ),
    }


def retro():
    return {
        "select": square(1568.0, 0.06, decay=0.03, duty=0.25, steps=((0.02, 2093.0),)),
        "click": square(1046.5, 0.16, decay=0.08, duty=0.5,
                        steps=((0.035, 1318.5), (0.07, 1568.0), (0.105, 2093.0))),
        "swoosh": whoosh(0.12, 1500.0, 7000.0, q=1.0, seed=3, steps=6),
        "no": mix(
            (0.0, square(392.0, 0.11, decay=0.08, duty=0.5)),
            (0.1, square(261.6, 0.2, decay=0.1, duty=0.5, glide=0.94)),
        ),
        "warning": mix(
            (0.0, square(880.0, 0.06, decay=0.05, duty=0.25)),
            (0.075, square(660.0, 0.06, decay=0.05, duty=0.25)),
            (0.15, square(880.0, 0.08, decay=0.05, duty=0.25)),
        ),
    }


def glass():
    return {
        "select": bell(2093.0, 0.16, ratio=3.5, index=1.4, decay=0.045),
        "click": room(mix(
            (0.0, bell(1568.0, 0.3, ratio=3.5, index=1.8, decay=0.08)),
            (0.045, bell(2349.3, 0.32, ratio=3.5, index=1.2, decay=0.09)),
        ), feedback=0.3, tail=0.1),
        "swoosh": mix(
            (0.0, whoosh(0.17, 2500.0, 9000.0, q=2.0, seed=11)),
            (0.06, [0.15 * v for v in bell(4186.0, 0.11, ratio=2.0, index=0.8, decay=0.03)]),
        ),
        "no": mix(
            (0.0, bell(523.3, 0.4, ratio=1.4, index=2.5, decay=0.12)),
            (0.0, bell(493.9, 0.4, ratio=1.4, index=2.5, decay=0.12)),
        ),
        "warning": mix(
            (0.0, bell(1760.0, 0.14, ratio=2.0, index=2.0, decay=0.05)),
            (0.12, bell(1760.0, 0.22, ratio=2.0, index=2.0, decay=0.07)),
        ),
    }


STYLES = {"chrome": chrome, "retro": retro, "glass": glass}


def finish(s, level):
    """No DC, the ends at zero (a 3 ms fade out), scaled to RMS `level`
    (the peak at most MAX_PEAK)."""
    mean = sum(s) / len(s)
    s = [v - mean for v in s]
    fade = int(0.003 * RATE)
    for i in range(fade):
        s[-1 - i] *= i / fade
    s[0] = 0.0
    rms = math.sqrt(sum(v * v for v in s) / len(s)) or 1.0
    gain = min(level / rms, MAX_PEAK / (max(abs(v) for v in s) or 1.0))
    return [v * gain for v in s]


def write(path, samples):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", int(round(v * 32767))) for v in samples))


def main():
    for style, make in STYLES.items():
        for name, samples in make().items():
            path = os.path.join(OPTION, style, "sounds", "ui", name + ".wav")
            s = finish(samples, LEVEL[name])
            write(path, s)
            print("%s/%s: %.2f s" % (style, name, len(s) / RATE))


if __name__ == "__main__":
    main()
