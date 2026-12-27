#!/usr/bin/env bash
# Cross-compile a Windows st-native.exe with MinGW-w64 (run on Linux / WSL).
#   ./build_win.sh <decomp root (see build.sh)> <SDL2 mingw dir>
# (the form of up to 0.9.1, <root> <unicorn include> <unicorn.dll dir> <SDL2 mingw dir>, still works: the
# Unicorn arguments are ignored)
# A Rev 0 root builds build/win/st-native.exe; a Rev 1 root (config/usa1) builds
# build/win-rev1/st-native-rev1.exe. The release ships both; each hands the other revision's dump on.
# SDL2: SDL2-devel-2.32.x-mingw.tar.gz from github.com/libsdl-org/SDL releases,
#   its x86_64-w64-mingw32 directory
# The icon is made from the ROM's banner when ST_ROM names the ROM (or build/rom.nds exists).
set -euo pipefail
DECOMP=${1:?usage: ./build_win.sh <decomp root> <SDL2 mingw dir>}
if [ $# -ge 4 ]; then SDL=$4; else SDL=${2:?usage: ./build_win.sh <decomp root> <SDL2 mingw dir>}; fi
HERE=$(cd "$(dirname "$0")" && pwd)
if [ -d "$DECOMP/config/usa1" ]; then GENDIR=gen_rev1; OUT=win-rev1; EXE=st-native-rev1.exe; else GENDIR=gen; OUT=win; EXE=st-native.exe; fi
python3 "$HERE/recomp/recomp.py" "$DECOMP" --out "$HERE/$GENDIR"
mkdir -p "$HERE/build/$OUT"
# the icon (from the ROM's banner) and the version resource
VER=$(tr -d ' \r\n' < "$HERE/VERSION"); IFS=. read -r VA VB VC <<< "$VER"
ROM=${ST_ROM:-$HERE/build/rom.nds}
ICON=; if [ -f "$ROM" ] && python3 "$HERE/tools/make_icon.py" "$ROM" "$HERE/build/$OUT/ph.ico" >/dev/null; then ICON=-DPH_ICON; fi
x86_64-w64-mingw32-windres $ICON -DGAME_ST -DPH_VA=$VA -DPH_VB=$VB -DPH_VC=${VC:-0} -DPH_VSTR='\"'$VER'\"' \
    -I "$HERE/build/$OUT" -I "$HERE/runtime/include" -I "$HERE/runtime/win" "$HERE/runtime/win/ph.rc" -O coff -o "$HERE/build/$OUT/ph_res.o"
cat > "$HERE/build/$OUT/Makefile" <<MK
CC := x86_64-w64-mingw32-gcc-posix
GEN := $HERE/$GENDIR
RT := $HERE/runtime/src
GOBJS := \$(patsubst \$(GEN)/%.c,gen_%.o,\$(wildcard \$(GEN)/*.c))
ROBJS := \$(patsubst \$(RT)/%.c,rt_%.o,\$(wildcard \$(RT)/*.c))
INC := -I$HERE/runtime/include -I$SDL/include
include $HERE/runtime/link_order.mk
$EXE: \$(LINKOBJS) ph_res.o pin.o
	\$(CC) -mwindows -o \$@ \$^ -Wl,-Map=link.map -L$SDL/lib -lSDL2 -lcomdlg32 -lwinhttp -Wl,-Bstatic -lwinpthread -Wl,-Bdynamic -static-libgcc -Wl,--stack,16777216 -Wl,--disable-dynamicbase,--disable-high-entropy-va -s
gen_%.o: \$(GEN)/%.c
	\$(CC) -O1 -fno-stack-protector -w -fno-strict-aliasing \$(INC) -c \$< -o \$@
rt_%.o: \$(RT)/%.c \$(wildcard $HERE/runtime/include/*.h) \$(wildcard \$(RT)/*.inc)
	\$(CC) -fno-stack-protector -fno-reorder-functions -fno-reorder-blocks-and-partition -O2 -Wall -Wno-unused-function -fno-strict-aliasing -DPH_SDL -DGAME_ST -DPH_VERSION='"$VER"' -DPH_DLG_FILE='"$HERE/runtime/data/dialogue.txt"' \$(INC) -c \$< -o \$@
rt_dialogue.o: $HERE/runtime/data/dialogue.txt
pin.o: pin.c
	\$(CC) -c \$< -o \$@
pin.c:
	printf '' > \$@
MK
# the version is compiled into update.c and clips.c only through a flag, which make does not track: always rebuild them
rm -f "$HERE/build/$OUT/rt_update.o" "$HERE/build/$OUT/rt_clips.o"
make -C "$HERE/build/$OUT" -j"$(nproc)" -s
python3 "$HERE/tools/pin_layout.py" "$HERE/build/$OUT" "$EXE" map   # (pin.o last: the save states' memory stays put)
cp "$SDL/bin/SDL2.dll" "$HERE/build/$OUT/"
rm -f "$HERE/build/$OUT/unicorn.dll"
echo "built $HERE/build/$OUT/$EXE (+ SDL2.dll)"
