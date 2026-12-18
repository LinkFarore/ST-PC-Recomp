#!/usr/bin/env bash
# The release zips: the Windows builds of both cartridge revisions (build/win: st-native.exe, Rev 0;
# build/win-rev1: st-native-rev1.exe, Rev 1) and the Linux builds (build/native: st-native,
# build/native-rev1: st-native-rev1), each with the player's documents and the licences.
#   tools/package_release.sh            -> dist/release/Spirit-Tracks-PC-v<VERSION>-windows-x64.zip
#                                          dist/release/Spirit-Tracks-PC-v<VERSION>-linux-x64.zip
# Never put a ROM, BIOS, save, state or anything from build/ other than the programs in it.
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
VER=$(tr -d ' \r\n' < "$HERE/VERSION")
NAME="Spirit-Tracks-PC-v$VER"
OUT="$HERE/dist/release"; STAGE="$OUT/$NAME"
rm -rf "$STAGE"; mkdir -p "$STAGE/licenses"
for f in st-native.exe SDL2.dll; do cp "$HERE/build/win/$f" "$STAGE/"; done
cp "$HERE/build/win-rev1/st-native-rev1.exe" "$STAGE/"
cp "$HERE/docs/CONTROLS.txt" "$STAGE/"
cp "$HERE/LICENSE" "$STAGE/LICENSE.txt"
cp "$HERE/THIRD-PARTY.md" "$STAGE/licenses/THIRD-PARTY.md"
cp "$HERE/runtime/third_party/hqx/COPYING" "$STAGE/licenses/hqx-LGPL-2.1.txt"
cp "$HERE/runtime/data/fonts/OFL-RocknRollOne.txt" "$STAGE/licenses/RocknRollOne-OFL-1.1.txt"
SDLL=$(ls "$HERE"/third_party/win/sdl/SDL2-*/LICENSE.txt 2>/dev/null | head -1 || true); [ -n "$SDLL" ] && cp "$SDLL" "$STAGE/licenses/SDL2-LICENSE.txt"
printf '@echo off\r\nrem Plays the game for a minute on a copy of your save and writes selftest\\report.html\r\nstart "" "%%~dp0st-native.exe" --selftest\r\n' > "$STAGE/Run self-test.bat"
cat > "$STAGE/README.txt" <<TXT
Spirit Tracks PC Recomp $VER
============================

A native PC port of The Legend of Zelda: Spirit Tracks (Nintendo DS, USA).

You need your own copy of the game: your dump of the USA cartridge (.nds; Rev 0 or Rev 1, either
works) and the DS BIOS files bios7.bin and bios9.bin from your own DS. No ROM, graphics, sound or
text of the game comes with this program (it reads them from your dump), and this program is not
made or endorsed by Nintendo.

1. Put the .nds file and bios7.bin / bios9.bin next to st-native.exe (or in the folder above
   it, or in a BIOS folder). Or skip this: the game asks for each file once.
2. Double-click st-native.exe. (A Rev 1 dump is played by st-native-rev1.exe, which
   st-native.exe starts for you: keep both in this folder.)

Settings: Esc (keyboard), the Guide / PS button, or Back + Start (controller).
All the controls: CONTROLS.txt.  Your save: SpiritTracks.sav (next to the program).
Problems: run "Run self-test.bat", then report it at
https://github.com/LinkFarore/ST-PC-Recomp/issues with the selftest folder and st-native.log.
Updates: Settings > Game > Updates.

Licence: GPL-2.0-or-later (LICENSE.txt); other parts: licenses\\. Source code:
https://github.com/LinkFarore/ST-PC-Recomp
TXT
sed -i 's/$/\r/' "$STAGE/README.txt" "$STAGE/CONTROLS.txt"
cd "$OUT"; rm -f "$NAME-windows-x64.zip"
python3 - "$NAME" <<'PY'
import sys, zipfile, os
name = sys.argv[1]
with zipfile.ZipFile(name + "-windows-x64.zip", "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, _, files in os.walk(name):
        for f in sorted(files):
            p = os.path.join(root, f); z.write(p, os.path.relpath(p, name))
print("wrote", name + "-windows-x64.zip")
PY
ls -la "$OUT/$NAME-windows-x64.zip"

# ---- Linux: both programs (stripped), a self-test script, the same documents with Unix line endings
LNAME="$NAME-linux"; LSTAGE="$OUT/$LNAME"
rm -rf "$LSTAGE"; mkdir -p "$LSTAGE/licenses"
strip --strip-all -o "$LSTAGE/st-native" "$HERE/build/native/st-native"
strip --strip-all -o "$LSTAGE/st-native-rev1" "$HERE/build/native-rev1/st-native-rev1"
chmod 755 "$LSTAGE/st-native" "$LSTAGE/st-native-rev1"
cp "$HERE/docs/CONTROLS.txt" "$LSTAGE/"
cp "$HERE/LICENSE" "$LSTAGE/LICENSE.txt"
cp "$HERE/THIRD-PARTY.md" "$LSTAGE/licenses/THIRD-PARTY.md"
cp "$HERE/runtime/data/fonts/OFL-RocknRollOne.txt" "$LSTAGE/licenses/RocknRollOne-OFL-1.1.txt"
cp "$HERE/runtime/third_party/hqx/COPYING" "$LSTAGE/licenses/hqx-LGPL-2.1.txt"
printf '#!/bin/sh\n# Plays the game for a minute on a copy of your save and writes selftest/report.html\ncd "$(dirname "$0")" && exec ./st-native --selftest\n' > "$LSTAGE/run-self-test.sh"; chmod 755 "$LSTAGE/run-self-test.sh"
cat > "$LSTAGE/README.txt" <<TXT
Spirit Tracks PC Recomp $VER (Linux, 64-bit)
============================================

A native PC port of The Legend of Zelda: Spirit Tracks (Nintendo DS, USA).

You need your own copy of the game: your dump of the USA cartridge (.nds; Rev 0 or Rev 1, either
works) and the DS BIOS files bios7.bin and bios9.bin from your own DS. No ROM, graphics, sound or
text of the game comes with this program (it reads them from your dump), and this program is not
made or endorsed by Nintendo.

What your system needs: a 64-bit Linux with glibc 2.38 or newer (Ubuntu 24.04, Fedora 39,
Debian 13, Arch or later) and SDL2, which most desktops already have. If the game doesn't
start, install SDL2 from your distribution's software centre, or in a terminal:
    Ubuntu / Debian:  sudo apt install libsdl2-2.0-0
    Fedora:           sudo dnf install SDL2
    Arch:             sudo pacman -S sdl2

1. Put the .nds file and bios7.bin / bios9.bin next to st-native (or in the folder above
   it, or in a BIOS folder). Or skip this: the game asks for each file once (with zenity
   or kdialog, if one is installed; otherwise put the files next to the program).
2. Double-click st-native (or run ./st-native in a terminal in this folder). If the file
   manager opens it as a document instead, right-click it > Properties > Permissions and
   tick "Allow executing file as program", or run: chmod +x st-native st-native-rev1
   (A Rev 1 dump is played by st-native-rev1, which st-native starts for you: keep both
   in this folder.)

Settings: Esc (keyboard), the Guide / PS button, or Back + Start (controller).
All the controls: CONTROLS.txt.  Your save: SpiritTracks.sav (next to the program).
Problems: run ./run-self-test.sh, then report it at
https://github.com/LinkFarore/ST-PC-Recomp/issues with the selftest folder.
Updates: download the new zip from https://github.com/LinkFarore/ST-PC-Recomp/releases and
replace st-native and st-native-rev1 (your save, settings and states stay where they are).

Licence: GPL-2.0-or-later (LICENSE.txt); other parts: licenses/. Source code:
https://github.com/LinkFarore/ST-PC-Recomp
TXT
cd "$OUT"; rm -f "$NAME-linux-x64.zip"
python3 - "$LNAME" "$NAME-linux-x64.zip" <<'PY'
import sys, zipfile, os
stage, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, _, files in os.walk(stage):
        for f in sorted(files):
            p = os.path.join(root, f); a = os.path.relpath(p, stage)
            zi = zipfile.ZipInfo.from_file(p, a); zi.compress_type = zipfile.ZIP_DEFLATED
            zi.create_system = 3; zi.external_attr = (os.stat(p).st_mode & 0xFFFF) << 16   # (keeps the programs executable)
            with open(p, "rb") as fh: z.writestr(zi, fh.read(), compresslevel=9)
print("wrote", out)
PY
ls -la "$OUT/$NAME-linux-x64.zip"
