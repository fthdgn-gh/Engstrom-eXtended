"""Packs EX for a release: dist/engstrom-ex-<version>.zip holding the ex/
folder players put in Engstrom's mods/ (README.md's "Installing"), without
the repository's own files (.git, tools, dist), and dist/ex.toml, EX's
entry in the Engstrom Mods catalog (that repository's mods/ex.toml), for the
zip uploaded to the release v<version>. Upload the zip as it is: the entry
names its size and SHA-256.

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


RELEASES = "https://github.com/fthdgn-gh/Engstrom-eXtended/releases/download"


def toml(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def write_entry(zip_path):
    with open(zip_path, "rb") as f:
        data = f.read()
    url = "%s/v%s/%s" % (RELEASES, version(), os.path.basename(zip_path))
    values = {key: toml(field(key)) for key in ("id", "name", "version", "engstrom", "author", "description")}
    values.update(folder=toml("ex"), url=toml(url), size=str(len(data)), sha256=toml(hashlib.sha256(data).hexdigest()))
    order = ("id", "name", "version", "engstrom", "author", "description", "folder", "url", "size", "sha256")
    out = os.path.join(os.path.dirname(zip_path), "ex.toml")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join("%s = %s\n" % (key.ljust(11), values[key]) for key in order))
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
    print(write_entry(out))


if __name__ == "__main__":
    main()
