"""Packs EX for a release: dist/engstrom-ex-<version>.zip holding the ex/
folder players put in Engstrom's mods/ (README.md's "Installing"), without
the repository's own files (.git, tools, dist).

    python tools/package.py
"""

import os
import re
import zipfile

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SKIP_DIRS = {".git", "tools", "dist"}
SKIP_FILES = {".gitattributes", ".gitignore", ".gitkeep"}


def version():
    with open(os.path.join(ROOT, "mod.toml"), encoding="utf-8") as f:
        found = re.search(r'^version\s*=\s*"([^"]+)"', f.read(), re.M)
    if not found:
        raise SystemExit("mod.toml has no version")
    return found.group(1)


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


if __name__ == "__main__":
    main()
