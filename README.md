<p align="center"><img src="docs/images/banner.png" alt="Spirit Tracks PC Recomp" width="100%"></p>

<p align="center">
  <a href="https://github.com/LinkFarore/ST-PC-Recomp/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/LinkFarore/ST-PC-Recomp?style=flat-square&color=e8c46a&labelColor=0f362e"></a>
  <a href="https://github.com/LinkFarore/ST-PC-Recomp/releases"><img alt="Downloads" src="https://img.shields.io/github/downloads/LinkFarore/ST-PC-Recomp/total?style=flat-square&color=e8c46a&labelColor=0f362e"></a>
  <img alt="Windows and Linux" src="https://img.shields.io/badge/platform-Windows%20%7C%20Linux-e8c46a?style=flat-square&labelColor=0f362e">
  <a href="LICENSE"><img alt="Licence: GPL-2.0-or-later" src="https://img.shields.io/badge/licence-GPL--2.0--or--later-e8c46a?style=flat-square&labelColor=0f362e"></a>
</p>

# Spirit Tracks PC Recomp

A native Windows and Linux version of **The Legend of Zelda: Spirit Tracks** (Nintendo DS, USA), made by translating the
game's own code into C and running it on a runtime that stands in for the DS. The game plays on
one screen, in widescreen, with a keyboard and mouse or a controller, and every touch-screen
action has a button.

> **You need your own copy of the game.** Apart from the screenshots on this page, no ROM,
> graphics, sound or text of the game is in this repository or in the release: the program reads them from your own dump of the USA
> cartridge, with the DS BIOS files from your own DS. This project is not made or endorsed by Nintendo.

Sister project: [PH-PC-Recomp](https://github.com/LinkFarore/PH-PC-Recomp), the Phantom
Hourglass port, which shares this runtime.

## What's different from the DS

- **One screen.** The two DS screens become one 16:9 picture: the field or the train fills the
  window, the map sits in a corner (five sizes, or hidden), menus and the rail map take the
  screen when they are open. Scenes the DS shows across both screens (boss fights, cutscenes,
  the title) are drawn as one view by a camera placed where the screens meet; rooms where the
  game stages the boss across both screens as one tall view (Stagnox, Malladus) keep that tall
  view, widened.
- **Every touch action on a button.** Walking, the sword (slash, spin), rolling, items (quick
  use or aimed), talking and answers, menus and the menu bar, the map and notes on it, the rail
  map (routes, with waypoints at forks and stations), driving the train (gear, switches, whistle,
  cannon), the Spirit Flute, Phantom Zelda (free move or the DS's drawn paths, Warp / Torch /
  Wrecker Phantoms, riding her shield), pushing blocks, Crested Doors (drawing the symbol),
  rabbit catching, the Goron Target Range. A prompt shows what the action button will do.
  The mouse still works as the stylus.
- **The game's text speaks PC.** Pages that explain the stylus or microphone are rewritten for
  your keyboard, Xbox or PlayStation controller, following what you last pressed (rules in
  `runtime/data/dialogue.txt`, applied to your own ROM's messages as they load), in English,
  French and Spanish (Settings > Game > Language).
- **Widescreen 3D**, high-resolution 3D on the graphics card, texture filters (Smooth, xBR,
  HQx), higher frame rates with in-between pictures (off by default), music and sound volume,
  rumble, rebindable keys and buttons, ten save-state slots (F5 / F8) that keep working across
  updates, and an updater.

All controls: [docs/CONTROLS.txt](docs/CONTROLS.txt) (also in the release as CONTROLS.txt).

## See the difference

<p align="center"><img src="docs/images/compare-field.jpg" alt="Exploring: the DS's two screens and the port's one widescreen picture" width="100%"></p>
<p align="center"><img src="docs/images/compare-train.jpg" alt="Riding the train on the DS and in the port" width="100%"></p>
<p align="center"><img src="docs/images/compare-zelda.jpg" alt="Phantom Zelda steered with the stick" width="100%"></p>
<p align="center"><img src="docs/images/compare-railmap.jpg" alt="The rail map with waypoints, by buttons" width="100%"></p>
<p align="center"><img src="docs/images/compare-boss.jpg" alt="A two-screen boss scene as one view" width="100%"></p>

## Download and play

1. Download the latest `Spirit-Tracks-PC-v*-windows-x64.zip` from
   [Releases](https://github.com/LinkFarore/ST-PC-Recomp/releases) and unzip it anywhere.
2. You need:
   - your dump of **Spirit Tracks (USA)**, Rev 0 or Rev 1 (either works: `st-native.exe` plays
     Rev 0 and starts `st-native-rev1.exe` for a Rev 1 dump; keep both in the folder),
   - `bios7.bin` and `bios9.bin` from your own DS.
3. Put them next to `st-native.exe` (or in the folder above, or a `BIOS` folder), or just start
   the program: it asks for each file once and remembers it.
4. Double-click `st-native.exe`.

Settings: **Esc**, the controller's Guide / PS button, or Back + Start. Updates: Settings >
Game > Updates. If something goes wrong, run `Run self-test.bat` and attach the `selftest`
folder and `st-native.log` to an [issue](https://github.com/LinkFarore/ST-PC-Recomp/issues).

**Linux** (64-bit, glibc 2.38 or newer: Ubuntu 24.04, Fedora 39, Debian 13, Arch or later; SDL2):
download `Spirit-Tracks-PC-v*-linux-x64.zip` from the same page, unzip it, put your files next to
`st-native` as above and double-click it (or run `./st-native`). Its `README.txt` says how to add SDL2
if it's missing. Updates: download the new zip and replace the two programs. Older systems: build it
yourself (below); the program and controls are the same.

## Building from your own game

The translated code is made from your ROM, so it is built on your computer:

- **Windows:** double-click `BUILD-WINDOWS.bat`. It downloads the tools it needs into
  `C:\STBuild` (nothing is installed), checks your ROM, translates and compiles
  `dist\st-native-win\`.
- **Linux:** `bash BUILD-LINUX.sh` (asks before installing missing packages); the program ends up
  in `dist/st-native-linux/`.

Details, and what is downloaded: [docs/BUILDING.md](docs/BUILDING.md). For development builds
(`build.sh`, `build_win.sh`, the playtest harness) see [docs/RELEASING.md](docs/RELEASING.md)
and [docs/RUNTIME.md](docs/RUNTIME.md).

## How it works

- `recomp/` reads the function list, symbols and relocations of the
  [zeldaret/st](https://github.com/zeldaret/st) decompilation project (Rev 1 addresses from
  `tools/rev1/`) and turns every ARM9 function of your ROM (32,530 of them) into a C function.
  Overlays that share an address are told apart at run time.
- `runtime/` replaces the DS: memory and I/O, both 2D engines, the 3D engine (in software or on
  the graphics card), sound, the game card and its save, timers, DMA and IPC. The DS's second
  processor (ARM7) runs its own code too: compiled at build time where test runs reached it
  (`recomp/arm7gen.py`), on the port's own ARM interpreter elsewhere (`runtime/src/armcore.c`).
- `runtime/src/single.c` composes the one-screen picture; `runtime/src/assist_st.c` turns
  buttons into the touches the game expects (it reads where things are from the game's own
  memory: actors, map objects, the camera, the rail map's tracks).
- The playtest harness (`tools/harness/st_playthrough.py`) plays segments of the game with port
  inputs only (no mouse) and checks each step: 18 segments, from the title to the rabbits, the
  Goron Target Range and route waypoints.

The notebook of findings (what each DS behaviour turned out to be, and how the port handles it)
is [docs/RUNTIME.md](docs/RUNTIME.md) and [docs/single-screen-design.md](docs/single-screen-design.md).

## Known issues

- Multiplayer (wireless battles, tag mode, item trading) isn't supported.
- The whip race and other minigames not listed above play with the aimed item use or the mouse;
  they haven't been checked one by one yet.
- The opening's night scene shows a tree appear at the right edge in widescreen (the DS does the
  same at its own edge).
- In Malladus's last fight the picture is the DS's two views stacked (a close shot of him above,
  the arena below), as on the DS.
- Only the North American versions (Rev 0 and Rev 1) are supported. European and Japanese
  versions need a build made from that version's ROM (planned, once the port can build itself on
  your own PC).
- Every area and boss loads and plays in testing, but not every boss has been beaten and the game
  hasn't been played from start to finish on this version yet. Reports are welcome: Settings >
  Game > Report a bug fills in most of the form.

## Legal

The code in this repository is GPL-2.0-or-later ([LICENSE](LICENSE)); third-party parts and
their licences are listed in [THIRD-PARTY.md](THIRD-PARTY.md). Apart from the screenshots in
`docs/images`, the repository holds no Nintendo code, assets or ROM data. The released programs contain the game's code translated to C (as
other recompilation ports do) and nothing else from the game: graphics, sound, text and levels
are read at run time from your own dump. "The Legend of Zelda" and "Spirit Tracks" are
trademarks of Nintendo.

## Thanks

The zeldaret/st decompilation team, whose symbol and layout data the translator reads;
StraDaMa's D-Pad Patch, which showed which fields of Link's touch control a stick can drive;
the Unicorn project (the ARM7 ran on it up to 0.9.1), the SDL, stb, hqx and dsd projects; and
melonDS, used as the reference in tests.
