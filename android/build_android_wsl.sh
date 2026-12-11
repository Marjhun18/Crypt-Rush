#!/usr/bin/env bash
set -euo pipefail

# Buildozer/p4a rejects spaces in its build path. Copy sources into WSL home,
# build there, then return the APK to this project's bin/ directory.
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BUILD="$HOME/cryptrush"
mkdir -p "$BUILD/android"
cp "$SRC/crypt_rush.py" "$SRC/main.py" "$SRC/buildozer.spec" "$BUILD/"
cp "$SRC/android/icon.png" "$BUILD/android/"
mkdir -p "$BUILD/game"
cp -R "$SRC/game/." "$BUILD/game/"

if ! command -v buildozer >/dev/null 2>&1; then
    echo "Buildozer not found. Activate your Buildozer virtualenv first." >&2
    exit 2
fi

cd "$BUILD"
# Initialize/update the p4a clone first. Its bundled Pygame 2.1 recipe is
# incompatible with CPython 3.11+ internals, so pin both Python recipes to 3.10.
buildozer android p4a -- --version
P4A="$BUILD/.buildozer/android/platform/python-for-android"
python3 - "$P4A" "$BUILD/buildozer.spec" <<'PY'
from pathlib import Path
import re
import sys

root = Path(sys.argv[1])
for rel in (
    "pythonforandroid/recipes/python3/__init__.py",
    "pythonforandroid/recipes/hostpython3/__init__.py",
):
    path = root / rel
    source = path.read_text()
    source, count = re.subn(
        r"(?m)^(\s*version\s*=\s*)['\"][^'\"]+['\"]",
        r"\g<1>'3.10.19'",
        source,
        count=1,
    )
    if count != 1:
        raise SystemExit(f"Could not pin Python recipe version in {path}")
    path.write_text(source)

spec = Path(sys.argv[2])
s = spec.read_text()
needle = "p4a.bootstrap = sdl2"
if "p4a.source_dir =" not in s:
    s = s.replace(needle, needle + f"\np4a.source_dir = {root}")
spec.write_text(s)
PY
buildozer android clean
buildozer android debug
mkdir -p "$SRC/bin"
cp -f bin/*.apk "$SRC/bin/"
echo "APK copied to $SRC/bin/"

