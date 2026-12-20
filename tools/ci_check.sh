#!/usr/bin/env bash
# Checks that need no ROM (GitHub Actions: dot-github/workflows/checks.yml; also by hand).
#
#   tools/ci_check.sh linux            compile every runtime file with the Linux build's flags
#   tools/ci_check.sh win <SDL2 dir>   the same with MinGW-w64 and the Windows build's flags (SDL2's
#                                      x86_64-w64-mingw32 folder from its MinGW development package)
#   tools/ci_check.sh tools            the dialogue rules' syntax and tokens, and every Python tool compiles
#
# The game's own code is translated from the player's ROM (recomp/), so the program itself can't be linked
# here; what can break without a ROM (the runtime, the menus, the dialogue rules, the tools) is checked.
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
VER=$(tr -d ' \r\n' < "$HERE/VERSION")
WHAT=${1:?usage: tools/ci_check.sh linux | win <SDL2 dir> | tools}
OUT=$(mktemp -d)
trap 'rm -rf "$OUT"' EXIT
FLAGS=(-fno-stack-protector -fno-reorder-functions -fno-reorder-blocks-and-partition -O2 -Wall -Wno-unused-function
       -fno-strict-aliasing -DPH_SDL -DGAME_ST "-DPH_VERSION=\"$VER\"" "-DPH_DLG_FILE=\"$HERE/runtime/data/dialogue.txt\""
       -I"$HERE/runtime/include")
compile_all() {   # $1: the compiler; the rest: extra flags
    local cc=$1; shift
    local n=0 bad=0
    for f in "$HERE"/runtime/src/*.c; do
        n=$((n + 1))
        if ! "$cc" "${FLAGS[@]}" "$@" -c "$f" -o "$OUT/$(basename "$f" .c).o" 2> "$OUT/err.txt"; then
            bad=$((bad + 1)); echo "FAILED: $(basename "$f")"; cat "$OUT/err.txt"
        fi
    done
    echo "$n runtime files compiled with $cc, $bad failed"
    [ "$bad" -eq 0 ]
}
case "$WHAT" in
linux) compile_all gcc ;;
win)
    SDL=${2:?usage: tools/ci_check.sh win <SDL2 x86_64-w64-mingw32 dir>}
    CC=x86_64-w64-mingw32-gcc-posix; command -v "$CC" >/dev/null || CC=x86_64-w64-mingw32-gcc
    compile_all "$CC" -I"$SDL/include" ;;
tools)
    python3 "$HERE/tools/dialogue/dlgtool.py" check --no-rom
    (git -C "$HERE" ls-files "*.py" 2>/dev/null || (cd "$HERE" && find recomp tools tests -name "*.py")) | while read -r f; do python3 -m py_compile "$HERE/$f"; done
    echo "the Python tools compile" ;;
*) echo "unknown check: $WHAT"; exit 2 ;;
esac
