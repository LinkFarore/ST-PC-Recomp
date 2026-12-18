# Third-party parts

| Part | Used for | Licence |
|---|---|---|
| [zeldaret/st](https://github.com/zeldaret/st) | function list, symbols, relocations and section layout read by the recompiler at build time (no game code); `tools/rev1/config-usa1` is the same data moved to the USA Rev 1 addresses | CC0-1.0 |
| [SDL 2](https://github.com/libsdl-org/SDL) 2.32 (`SDL2.dll`) | window, sound, keyboard, mouse, controllers | zlib |
| [stb_image](https://github.com/nothings/stb) 2.30 (`runtime/third_party/stb_image.h`) | texture packs (PNG), the updater's zip reader | public domain / MIT |
| [hqx](https://github.com/grom358/hqx) (`runtime/third_party/hqx/`, changed: see its README) | the HQ2x / HQ3x / HQ4x texture filters (Settings > Display) | LGPL-2.1-or-later |
| xBR (Hyllian's shader, MIT) | written again in C for the xBR texture filters (`runtime/src/texfilter.c`) | MIT |
| [stb_truetype](https://github.com/nothings/stb) (`runtime/third_party/stb_truetype.h`) | draws the Text font (Settings > Display) | public domain / MIT |
| [RocknRoll One](https://github.com/fontworks-fonts/RocknRoll) by Fontworks (`runtime/data/fonts/RocknRollOne-Latin.ttf`, the Latin letters only; built into the program) | the Text font | SIL OFL 1.1 (`runtime/data/fonts/OFL-RocknRollOne.txt`) |
| [dsd](https://github.com/AetiasHax/ds-decomp) | extracts the ROM when building from source; its `dsd init` found the Rev 1 function bounds | MIT |

Since 0.9.2 the program has its own ARM interpreter (`runtime/src/armcore.c`) for the DS's second
processor and for game code the recompiler never saw; up to 0.9.1 it used the
[Unicorn Engine](https://github.com/unicorn-engine/unicorn) (GPL-2.0) for both. The developer
tests in `tests/` still compare recompiled code with Unicorn's ARM946 (installed with pip when
running them; nothing of it is in the program).

The runtime is shared with [PH-PC-Recomp](https://github.com/LinkFarore/PH-PC-Recomp), the
Phantom Hourglass port (same licence).

Ideas, never code, were taken from these projects (their licences don't apply to this code):
[melonDS](https://github.com/melonDS-emu/melonDS) (GPL-3.0; used as the reference the port is
compared with in tests) and StraDaMa's D-Pad Patch for Spirit Tracks (which fields of Link's
touch control a stick can drive).
