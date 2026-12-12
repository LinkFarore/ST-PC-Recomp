#!/usr/bin/env python3
"""Keep the save states' memory at the same addresses from build to build.

A save state copies the runtime's memory between snap_begin.c and snap_end.c (state.c). It only loads where that
memory sits at the same address, but the linker puts it after the code and constants: a build that only changes the
button layer still grows them and pushes the memory along. So the build links pin.o last, with padding in the code
and in the section just before the copied .bss, and this script sizes the padding until the two markers
(snap_data_begin, snap_bss_begin) land on the addresses tools/layout_pins.txt fixes for this program.

  pin_layout.py <build dir> <exe name> <nm|map>

nm: read the addresses with nm (Linux); map: from the linker's map file link.map (Windows, the exe is stripped).
The first run for a program with no pins writes them (its addresses plus room to grow). When a build has grown past
the room left, it says so and links without padding: that build's states are its own (say so in its notes).
"""
import os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
PINS = os.path.join(HERE, "layout_pins.txt")
ROOM_TEXT, ROOM_B = 0x100000, 0x40000   # room to grow: code 1 MiB, the section before .bss 256 KiB


def read_pins():
    pins = {}
    if os.path.exists(PINS):
        for ln in open(PINS):
            f = ln.split("#")[0].split()
            if len(f) == 3: pins[f[0]] = (int(f[1], 16), int(f[2], 16))
    return pins


def write_pin_c(d, a, b, win):
    with open(os.path.join(d, "pin.c"), "w") as f:
        f.write("/* made by tools/pin_layout.py: padding that keeps the save states' memory in place */\n")
        f.write(f'__asm__(".text\\n.globl layout_pad_text\\nlayout_pad_text:\\n.skip {a}, 0xCC\\n");\n')
        if win:   # (Windows: .rdata comes before .bss)
            f.write(f"__attribute__((used)) const unsigned char layout_pad_b[{b + 1}] = {{1}};\n")
        else:     # (Linux: .data comes before .bss)
            f.write(f"__attribute__((used)) unsigned char layout_pad_b[{b + 1}] = {{1}};\n")


def addrs(d, exe, how):
    if how == "nm":
        out = subprocess.run(["nm", os.path.join(d, exe)], capture_output=True, text=True).stdout
        get = lambda s: int(re.search(rf"^([0-9a-f]+) \w {s}$", out, re.M).group(1), 16)
    else:
        out = open(os.path.join(d, "link.map")).read()
        get = lambda s: int(re.search(rf"^\s+0x([0-9a-f]+)\s+_?{s}\s*$", out, re.M).group(1), 16)
    return get("snap_data_begin"), get("snap_bss_begin")


def main():
    d, exe, how = sys.argv[1], sys.argv[2], sys.argv[3]
    win = how == "map"
    key = exe
    pins = read_pins()
    state = os.path.join(d, "pin.txt")   # (the last sizes, so a rebuild starts close)
    a, b = (map(int, open(state).read().split()) if os.path.exists(state) else (0, 0))
    a, b = int(a), int(b)
    make = lambda: subprocess.run(["make", "-C", d, "-s", exe], check=True)
    for it in range(8):
        write_pin_c(d, a, b, win); make()
        dat, bss = addrs(d, exe, how)
        if key not in pins:   # (first build: fix the addresses this one has, plus room)
            if a or b:
                a = b = 0; continue
            pins[key] = (dat + ROOM_TEXT, bss + ROOM_TEXT + ROOM_B)
            with open(PINS, "a") as f:
                if os.path.getsize(PINS) == 0 if os.path.exists(PINS) else True:
                    f.write("# where each program keeps the save states' memory (tools/pin_layout.py): program, snap_data_begin, snap_bss_begin\n")
                f.write(f"{key} {pins[key][0]:x} {pins[key][1]:x}\n")
            print(f"pin_layout: {exe}: pinned the states' memory at {pins[key][0]:x} / {pins[key][1]:x}")
            continue
        td, tb = pins[key]
        if dat == td and bss == tb:
            open(state, "w").write(f"{a} {b}")
            print(f"pin_layout: {exe}: states' memory in place ({td:x} / {tb:x}; padding {a:#x} + {b:#x})")
            return 0
        na, nb = a + (td - dat), b + (tb - bss) - (td - dat)
        if na < 0 or nb < 0:
            write_pin_c(d, 0, 0, win); make(); open(state, "w").write("0 0")
            print(f"pin_layout: WARNING {exe} has outgrown the room in tools/layout_pins.txt: states saved by earlier "
                  f"builds won't load in this one (re-pin and say so in the build's notes)")
            return 0
        a, b = na, nb
    print(f"pin_layout: WARNING {exe}: couldn't place the states' memory (last {dat:x} / {bss:x}); states from earlier builds won't load")
    return 0


if __name__ == "__main__":
    sys.exit(main())
