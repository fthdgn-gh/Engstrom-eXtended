"""Packs EX for a release: dist/engstrom-ex-<version>.zip holding the ex/
folder players put in Engstrom's mods/ (README.md's "Installing"), without
the repository's own files (.git, tools, dist), and dist/catalog.toml, the
catalog Engstrom's GET MODS reads (Engstrom's docs/port/modding.md,
"Getting mods"). Upload both to the release: Engstrom looks for
releases/latest/download/catalog.toml, and the zip next to it.

    python tools/package.py
"""

import hashlib
import os
import re
import zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKIP_DIRS = {".git", "tools", "dist"}
SKIP_FILES = {".gitattributes", ".gitignore", ".gitkeep", "engstrom-install.toml"}


def field(key):
    with open(os.path.join(ROOT, "mod.toml"), encoding="utf-8") as f:
        found = re.search(r'^' + key + r'\s*=\s*"([^"]*)"', f.read(), re.M)
    if not found:
        raise SystemExit("mod.toml has no " + key)
    return found.group(1)


def version():
    return field("version")


def toml(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def catalog(zip_path):
    with open(zip_path, "rb") as f:
        data = f.read()
    lines = [
        "# Engstrom eXtended's catalog: written by tools/package.py for this release.",
        "format = 1",
        "name = " + toml("Engstrom eXtended"),
        "",
        "[[mod]]",
    ]
    for key in ("id", "name", "version", "engstrom", "author", "description"):
        lines.append("%s = %s" % (key, toml(field(key))))
    lines += [
        'folder = "ex"',
        "url = " + toml(os.path.basename(zip_path)),
        "size = %d" % len(data),
        "sha256 = " + toml(hashlib.sha256(data).hexdigest()),
    ]
    out = os.path.join(os.path.dirname(zip_path), "catalog.toml")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return out


def main():
    out = os.path.join(ROOT, "dist", "engstrom-ex-%s.zip" % version())
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for folder, dirs, files in os.walk(ROOT):
            dirs[:] = sorted(d for d in dirs if not (folder == ROOT and d in SKIP_DIRS))
            for name in sorted(files):
                if name in SKIP_FILES:
                    continue
                path = os.path.join(folder, name)
                z.write(path, os.path.join("ex", os.path.relpath(path, ROOT)).replace(os.sep, "/"))
    print(out)
    print(catalog(out))


if __name__ == "__main__":
    main()
