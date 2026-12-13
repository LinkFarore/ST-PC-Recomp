#!/usr/bin/env bash
# Build st-native: recompile the game's ARM9 code to C, then compile it with
# the runtime. Linux or WSL. Needs: python3 (+pyyaml), gcc, make, SDL2 (libsdl2-dev)
# and the Unicorn library (pip install unicorn; headers from the Unicorn 2.1.4 source).
#
#   ./build.sh <decomp root> [unicorn-include-dir]
#
# <decomp root> holds config/<version>/arm9 and extract/<version>/ (a dsd extract of the ROM):
#  - USA Rev 0 (the standard): a zeldaret/st checkout with its config/usa and the clean Rev 0 ROM
#    (SHA-1 1f0921b5...) extracted to extract/usa (dsd rom extract, or the decomp's own ninja setup).
#  - USA Rev 1: the config root tools/rev1 builds (config/usa1, extract/usa1).
# The recompiler reads the game code / revision from extract/<version>/header.yaml and the build
# only runs that exact ROM. The ROM itself never enters this repository.
set -euo pipefail
DECOMP=${1:?usage: ./build.sh <decomp root> [unicorn include dir]}
UCINC=${2:-third_party/unicorn/include}
HERE=$(cd "$(dirname "$0")" && pwd)
UCLIB=$(python3 -c "import unicorn,os; print(os.path.join(os.path.dirname(unicorn.__file__),'lib'))")

# the revision decides the names: Rev 0 gen/ build/native/st-native, Rev 1 gen_rev1/ build/native-rev1/st-native-rev1
if [ -d "$DECOMP/config/usa1" ]; then GENDIR=gen_rev1; OUT=native-rev1; EXE=st-native-rev1; else GENDIR=gen; OUT=native; EXE=st-native; fi
python3 "$HERE/recomp/recomp.py" "$DECOMP" --out "$HERE/$GENDIR"   # Rev 0: the zeldaret/st checkout; Rev 1: the tools/rev1 config root
VER=$(tr -d ' \r\n' < "$HERE/VERSION")

mkdir -p "$HERE/build/$OUT"
cat > "$HERE/build/$OUT/Makefile" <<EOF
GEN := $HERE/$GENDIR
RT := $HERE/runtime/src
GSRCS := \$(wildcard \$(GEN)/*.c)
RSRCS := \$(wildcard \$(RT)/*.c)
GOBJS := \$(patsubst \$(GEN)/%.c,gen_%.o,\$(GSRCS))
ROBJS := \$(patsubst \$(RT)/%.c,rt_%.o,\$(RSRCS))
INC := -I$HERE/runtime/include -I$UCINC
GFLAGS := -O1 -fno-stack-protector -w -fno-strict-aliasing \$(INC)
RFLAGS := -fno-stack-protector -fno-reorder-functions -fno-reorder-blocks-and-partition -DPH_DLG_FILE='"$HERE/runtime/data/dialogue.txt"' -O2 -g -Wall -Wno-unused-function -fno-strict-aliasing -DPH_SDL -DGAME_ST -DPH_VERSION='"$VER"' \$(INC)
include $HERE/runtime/link_order.mk
$EXE: \$(LINKOBJS) pin.o
	gcc -no-pie -Wl,-Ttext-segment=0x40000000 -o \$@ \$^ -L$UCLIB -l:libunicorn.so.2 -Wl,-rpath,$UCLIB -lm -lpthread -lSDL2
gen_%.o: \$(GEN)/%.c
	gcc \$(GFLAGS) -c \$< -o \$@
rt_%.o: \$(RT)/%.c \$(wildcard $HERE/runtime/include/*.h) \$(wildcard \$(RT)/*.inc)
	gcc \$(RFLAGS) -c \$< -o \$@
rt_dialogue.o: $HERE/runtime/data/dialogue.txt
pin.o: pin.c
	gcc -c \$< -o \$@
pin.c:
	printf '' > \$@
EOF
# the version is compiled into update.c only through a flag, which make does not track: always rebuild it
rm -f "$HERE/build/$OUT/rt_update.o"
make -C "$HERE/build/$OUT" -j"$(nproc)" -s
python3 "$HERE/tools/pin_layout.py" "$HERE/build/$OUT" "$EXE" nm   # (pin.o last: the save states' memory stays put)
echo "built $HERE/build/$OUT/$EXE"
