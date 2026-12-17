"""Writes the Extra Languages mod (mods/ExtraLanguages) from languages/<id>/,
the translations as people edit them, UTF-8, `<key>|<text>` a line:

    captions.txt   the windows' captions, by the numbers of caption-lines.txt
    text.txt       the game's string table (english.txt), by line from 0
    messages.txt   the save messages (jettexte.txt), by line from 0
    names.txt      texts by name: Engstrom's own (its config/strings.toml),
                   `control.*` the controls, and other mods' (ex-huds.*),
                   which do nothing without that mod

    python tools/make_languages.py

What a language does not have yet shows in English, line by line. The files
hold no text of the game's: numbers and translations only.
"""

import os
import shutil

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SOURCE = os.path.join(ROOT, "languages")
MOD = os.path.join(ROOT, "mods", "ExtraLanguages")

CYRILLIC = "абвгґдеєжзиіїйклмнопрстуфхцчшщьюяАБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ"
# As the GAME page's LANGUAGE row shows them (`name`, `label`), with the
# letters the game's fonts may lack. `letter` e: English speech, controls
# and key pictures.
LANGUAGES = {
    "turkish": dict(name="TÜRKÇE", label="DİL", extension="tur", letters="ğĞşŞıİçöüâîû", thousands="."),
    "portuguese": dict(name="PORTUGUÊS (BRASIL)", label="IDIOMA", extension="por", letters="ãõçáéíóúâêôà", thousands="."),
    "ukrainian": dict(name="УКРАЇНСЬКА", label="МОВА", extension="ukr", letters=CYRILLIC, font="russoone", thousands=" "),
    "romanian": dict(name="ROMÂNĂ", label="LIMBA", extension="rom", letters="ăĂâîșȘțȚ", thousands="."),
    "hungarian": dict(name="MAGYAR", label="NYELV", extension="hun", letters="áéíóöőŐúüűŰ", thousands=" "),
}


def read(path):
    rows = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                line = line.rstrip("\n")
                if not line.strip() or line.startswith("#"):
                    continue
                key, bar, text = line.partition("|")
                if not bar or key in rows:
                    raise SystemExit("%s:%d: %s" % (path, n, "twice" if bar else "no |"))
                if text:
                    rows[key] = text
    return rows


def toml(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def utf16(path, lines):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(b"\xff\xfe" + ("\r\n".join(lines) + "\r\n").encode("utf-16-le"))


def table(rows):
    """The numbered lines as the game's tables: quoted, empty where none."""
    by = {int(k): t for k, t in rows.items()}
    return ['"%s"' % by.get(i, "") for i in range(max(by, default=-1) + 1)]


def main():
    where = {}
    with open(os.path.join(SOURCE, "caption-lines.txt"), encoding="utf-8") as f:
        for line in f:
            if not line.startswith("#"):
                number, *places = line.split()
                where[number] = [(p.split(":")[0], int(p.split(":")[1])) for p in places]
    for made in ("scripts", "ui/windows"):
        shutil.rmtree(os.path.join(MOD, *made.split("/")), ignore_errors=True)
    config = ["# The languages this mod adds (Engstrom's config/languages.toml). Written by",
              "# tools/make_languages.py from languages/: change those, not this."]
    strings = ["# Texts by name, Engstrom's and other mods'. Written by tools/make_languages.py", "# from languages/<id>/names.txt."]
    for id_, about in LANGUAGES.items():
        folder = os.path.join(SOURCE, id_)
        captions, text = read(os.path.join(folder, "captions.txt")), read(os.path.join(folder, "text.txt"))
        messages, names = read(os.path.join(folder, "messages.txt")), read(os.path.join(folder, "names.txt"))
        used = "".join("".join(r.values()) for r in (captions, text, messages, names))
        for bad in '"':
            if bad in used:
                raise SystemExit("%s: a %s in a text (the game's tables cannot hold it)" % (id_, bad))
        files = dict(text=id_ + ".txt", captions=id_, messages="jettext_" + id_ + ".txt")
        config += ["", "[[language]]", "id = " + toml(id_)]
        config += ["%s = %s" % (k, toml(v)) for k, v in {**about, **files}.items()] + ["plain-dates = true"]
        strings += ["", "[%s]" % id_] + ["%s = %s" % (toml(k), toml(v)) for k, v in names.items()]
        utf16(os.path.join(MOD, "scripts", files["text"]), table(text))
        utf16(os.path.join(MOD, "scripts", files["messages"]), table(messages))
        windows = {}
        for number, caption in captions.items():
            for window, line in where[number]:
                windows.setdefault(window, {})[line] = caption
        for window, lines in windows.items():
            utf16(os.path.join(MOD, "ui", "windows", id_, window + "." + about["extension"]),
                  [lines.get(i, "") for i in range(max(lines) + 1)] + ["END"])
        print("%s: %d captions, %d lines, %d names, %d windows" % (id_, len(captions), len(text), len(names), len(windows)))
    os.makedirs(os.path.join(MOD, "config"), exist_ok=True)
    for name, lines in (("languages.toml", config), ("strings.toml", strings)):
        with open(os.path.join(MOD, "config", name), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
