#!/usr/bin/env bash
# Build the PC port of Spirit Tracks from YOUR OWN game, on Linux, in one go.
# Run it from a terminal (or double-click it and choose "Run in Terminal"):
#
#   bash BUILD-LINUX.sh ["/path/to/Spirit Tracks (USA).nds"]
#
# Without a path it looks for your ROM (USA, Rev 0 or Rev 1) next to this folder and in a roms/
# folder, then asks with a file picker (zenity / kdialog) or in the terminal. It asks before
# installing any missing packages. Result: dist/st-native-linux/ (double-click st-native there,
# or st-native-rev1 for a Rev 1 dump; put bios7.bin / bios9.bin next to it, or it asks for them).
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
REV0=1f0921b5e99db9d92d24710f1b004e4f3c997b73
REV1=9953bce6ce32c35d084300c32b555b40aa013047
ROM=${1:-}
if [ -z "$ROM" ]; then
    for d in "$HERE" "$HERE/.." "$HERE/roms" "$HERE/../roms"; do
        for f in "$d"/*.nds; do
            [ -f "$f" ] || continue
            [ "$(stat -c %s "$f")" = 134217728 ] || continue
            case "$(sha1sum "$f" | cut -d' ' -f1)" in $REV0|$REV1) ROM=$f; break 2 ;; esac
        done
    done
fi
if [ -z "$ROM" ]; then
    if command -v zenity >/dev/null && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
        ROM=$(zenity --file-selection --title="Your Spirit Tracks (USA) ROM" --file-filter="DS ROM | *.nds" || true)
    elif command -v kdialog >/dev/null && [ -n "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
        ROM=$(kdialog --getopenfilename "$HOME" "*.nds" || true)
    else
        read -r -p "Path to your Spirit Tracks (USA) .nds: " ROM
    fi
fi
[ -n "$ROM" ] || { echo "No ROM chosen."; exit 1; }
exec bash "$HERE/player_build.sh" "$ROM" --linux
