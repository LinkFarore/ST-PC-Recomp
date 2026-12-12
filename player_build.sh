#!/usr/bin/env bash
# Build the PC port of Spirit Tracks from YOUR OWN game, on YOUR OWN computer.
#
# Nothing made from the game is downloaded: this script translates the game code from your
# ROM file into C and compiles it here. Run it in Ubuntu on Windows (WSL) or on Linux:
#
#   ./player_build.sh "/mnt/c/Users/you/Games/Spirit Tracks (USA).nds" [--linux]
#
# Your dump: Spirit Tracks (USA), Rev 0 or Rev 1, as dumped from the cartridge. (An
# anti-piracy-patched "_apfix" Rev 0 file plays in the released program, but building needs
# the clean dump: the patch changed the game's own code.)
#
# Result: dist/st-native-win/ (Windows: st-native.exe or st-native-rev1.exe + DLLs +
# CONTROLS.txt), or with --linux dist/st-native-linux/. Put bios7.bin / bios9.bin next to it
# or in the folder above (the game asks for them on first start otherwise).
#
# What it uses (installed with apt / pip if missing, asking first): git, curl, python3 + pyyaml
# + unicorn 2.1.4, gcc, make, mingw-w64 (Windows build), SDL2; downloads dsd (the ROM
# extractor) and the zeldaret/st decomp's layout files.
set -euo pipefail
ROM=${1:?usage: ./player_build.sh <your Spirit Tracks (USA) .nds> [--linux]}
TARGET=${2:-}
HERE=$(cd "$(dirname "$0")" && pwd)
TP="$HERE/third_party"
DECOMP_REPO=https://github.com/zeldaret/st
DECOMP_COMMIT=00c6fc7e5799b0f5cafeca1a2313c13e292f00b4   # the decomp the translator was tested with
DSD_VER=v0.12.0
UNICORN_TAG=2.1.4
SDL_VER=2.32.10
REV0=1f0921b5e99db9d92d24710f1b004e4f3c997b73    # Spirit Tracks (USA), Rev 0
REV1=9953bce6ce32c35d084300c32b555b40aa013047    # Spirit Tracks (USA), Rev 1
APFIX=9c48c25a44c11e16956cd69612bde5564b0ddd91   # Rev 0 with an anti-piracy patch
mkdir -p "$TP"

say() { printf '\n== %s\n' "$*"; }

say "1/6 checking your ROM"
SUM=$(sha1sum "$ROM" | cut -d' ' -f1)
case "$SUM" in
    $REV0) REV=0 ;;
    $REV1) REV=1 ;;
    $APFIX) echo "This is a Rev 0 dump with an anti-piracy patch (\"_apfix\"). The released program plays it,"
            echo "but building from source needs the clean dump of your cartridge (Rev 0 or Rev 1)."; exit 1 ;;
    *) echo "This isn't a Spirit Tracks (USA) ROM this port is made for (SHA-1 $SUM)."
       echo "Dump your own cartridge of the USA release (Rev 0 or Rev 1) and try again."; exit 1 ;;
esac
echo "Spirit Tracks (USA), Rev $REV"

say "2/6 tools"
NEED=()
for t in git curl python3 gcc make; do command -v $t >/dev/null || NEED+=($t); done
[ "$TARGET" = --linux ] || command -v x86_64-w64-mingw32-gcc-posix >/dev/null || NEED+=(mingw-w64)
[ "$TARGET" != --linux ] || [ -e /usr/include/SDL2/SDL.h ] || NEED+=(libsdl2-dev)
python3 -c 'import yaml' 2>/dev/null || NEED+=(python3-yaml)
if [ ${#NEED[@]} -gt 0 ]; then
    PKGS=$(printf '%s\n' "${NEED[@]}" | tr '\n' ' ')
    echo "Missing: $PKGS"
    read -r -p "Install them now with 'sudo apt-get install $PKGS'? [y/N] " a
    [ "$a" = y ] || exit 1
    sudo apt-get update && sudo apt-get install -y $PKGS
fi
python3 -c 'import unicorn' 2>/dev/null || python3 -m pip install --user "unicorn==$UNICORN_TAG" || python3 -m pip install --break-system-packages --user "unicorn==$UNICORN_TAG"
if [ ! -x "$TP/dsd" ]; then
    curl -sSL -o "$TP/dsd" "https://github.com/AetiasHax/ds-decomp/releases/download/$DSD_VER/dsd-linux-x86_64" && chmod +x "$TP/dsd"
fi

say "3/6 the game code's layout (zeldaret/st for Rev 0; this repository's tools/rev1 for Rev 1)"
if [ ! -d "$TP/st/.git" ]; then git clone -q "$DECOMP_REPO" "$TP/st"; fi
git -C "$TP/st" fetch -q origin && git -C "$TP/st" checkout -q "$DECOMP_COMMIT"
if [ $REV = 0 ]; then ROOT="$TP/st"; VER=usa
else
    ROOT="$TP/rev1"; VER=usa1
    mkdir -p "$ROOT/config"; rm -rf "$ROOT/config/usa1"; cp -r "$HERE/tools/rev1/config-usa1" "$ROOT/config/usa1"
fi

say "4/6 extracting your ROM (stays on this computer)"
rm -rf "$ROOT/extract/$VER"; mkdir -p "$ROOT/extract"
"$TP/dsd" rom extract --rom "$ROM" --output-path "$ROOT/extract/$VER" >/dev/null

say "5/6 the Unicorn headers (the ARM7 is still emulated)"
if [ ! -d "$TP/unicorn/include" ]; then
    git clone -q --depth 1 --branch "$UNICORN_TAG" https://github.com/unicorn-engine/unicorn "$TP/unicorn"
fi

say "6/6 translating and compiling (a few minutes)"
SUFFIX=; [ $REV = 1 ] && SUFFIX=-rev1
if [ "$TARGET" = --linux ]; then
    "$HERE/build.sh" "$ROOT" "$TP/unicorn/include"
    OUT="$HERE/dist/st-native-linux"; mkdir -p "$OUT"
    cp "$HERE/build/native$SUFFIX/st-native$SUFFIX" "$OUT/"
else
    # Windows: unicorn.dll from the official wheel, SDL2 from its release
    if [ ! -f "$TP/win/uc/unicorn/lib/unicorn.dll" ]; then
        mkdir -p "$TP/win/uc" && ( cd "$TP/win/uc" && python3 -m pip download -q "unicorn==$UNICORN_TAG" --platform win_amd64 --only-binary=:all: --no-deps -d . && python3 -m zipfile -e unicorn-*.whl . )
    fi
    if [ ! -d "$TP/win/sdl/SDL2-$SDL_VER" ]; then
        mkdir -p "$TP/win/sdl" && ( cd "$TP/win/sdl" && curl -sSL -o sdl.tgz "https://github.com/libsdl-org/SDL/releases/download/release-$SDL_VER/SDL2-devel-$SDL_VER-mingw.tar.gz" && tar xzf sdl.tgz )
    fi
    ST_ROM="$ROM" "$HERE/build_win.sh" "$ROOT" "$TP/unicorn/include" "$TP/win/uc/unicorn/lib" "$TP/win/sdl/SDL2-$SDL_VER/x86_64-w64-mingw32"
    OUT="$HERE/dist/st-native-win"; mkdir -p "$OUT"
    cp "$HERE/build/win$SUFFIX/st-native$SUFFIX.exe" "$HERE/build/win$SUFFIX/unicorn.dll" "$HERE/build/win$SUFFIX/SDL2.dll" "$OUT/"
fi
cp "$HERE/docs/CONTROLS.txt" "$OUT/" 2>/dev/null || true
rm -rf "$ROOT/extract/$VER"   # (your ROM's files: no longer needed)
say "done: $OUT"
echo "This build contains code translated from your copy of the game: it's for you only. Don't share it."
