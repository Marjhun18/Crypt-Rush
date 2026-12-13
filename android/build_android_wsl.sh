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

# P4A's stock startup overlay displays its own "Loading..." artwork/text.
# CRYPT RUSH has its own opening sequence, so keep that native overlay hidden.
activity = root / "pythonforandroid/bootstraps/sdl2/build/src/main/java/org/kivy/android/PythonActivity.java"
source = activity.read_text()
source, create_count = re.subn(
    r"(?m)^\s*this\.showLoadingScreen\(this\.getLoadingScreen\(\)\);\s*$",
    "        // Native presplash overlay disabled; CRYPT RUSH owns its intro.",
    source,
    count=1,
)
source, resume_count = re.subn(
    r"(?m)^\s*mActivity\.showLoadingScreen\(getLoadingScreen\(\)\);\s*$",
    "            // Native presplash overlay disabled; CRYPT RUSH owns its intro.",
    source,
)
source, delay_count = re.subn(
    r"loadingScreenRemovalTimer\.schedule\(removalTask,\s*5000\);",
    "loadingScreenRemovalTimer.schedule(removalTask, 0);",
    source,
    count=1,
)
if create_count != 1 or delay_count != 1:
    raise SystemExit(f"Could not disable P4A loading overlay in {activity}")
activity.write_text(source)
PY
buildozer android clean
buildozer android debug
mkdir -p "$SRC/bin"
latest_apk="$(find bin -maxdepth 1 -type f -name '*.apk' -printf '%T@ %p\n' | sort -nr | head -n 1 | cut -d' ' -f2-)"
if [[ -z "$latest_apk" ]]; then
    echo "Build succeeded but no APK was found in $BUILD/bin" >&2
    exit 3
fi
cp -f "$latest_apk" "$SRC/bin/"
latest_name="$(basename "$latest_apk")"
find "$SRC/bin" -maxdepth 1 -type f -name '*.apk' ! -name "$latest_name" -delete
echo "APK copied to $SRC/bin/"

