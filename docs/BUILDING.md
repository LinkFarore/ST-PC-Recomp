# Building the port from your own game

The port is a translation of the game's own code. This repository holds the translator, the
runtime and the tools; each player can build the game on their own computer from their own ROM
with one script. (The release on GitHub is the same program, built by the project from a
cartridge dump; building it yourself is only needed on Linux or to change the code.)

Your dump: **The Legend of Zelda: Spirit Tracks (USA)**, Rev 0 (SHA-1 `1f0921b5…`) or Rev 1
(SHA-1 `9953bce6…`), as dumped from the cartridge. An anti-piracy-patched "_apfix" Rev 0 file
plays in the released program, but building needs the clean dump.

## On Windows: double-click BUILD-WINDOWS.bat

1. Get this repository (the green "Code" button on GitHub > Download ZIP, then unzip; or
   `git clone`).
2. Put your dump next to the repository folder (or in a `roms` folder beside it), or let the
   script ask you where it is.
3. Double-click `BUILD-WINDOWS.bat`. It checks the ROM, downloads the tools it needs into
   `C:\STBuild` (portable Python, the WinLibs GCC compiler, SDL, Unicorn, the decomp's layout
   files and its `dsd` extractor; nothing is installed and nothing changes outside that folder),
   translates the game's code to C and compiles `dist\st-native-win\` (`st-native.exe` for Rev 0,
   `st-native-rev1.exe` for Rev 1). The first run downloads about 400 MB and takes a while; later
   runs reuse the downloads.
4. Put your `bios7.bin` / `bios9.bin` next to the program (or let it ask on first start) and
   double-click it.

To start over: `BUILD-WINDOWS.bat -Clean`. Another work folder: `BUILD-WINDOWS.bat -Work D:\STBuild`
(no spaces in its path). With Ubuntu in WSL, `./player_build.sh "/mnt/c/.../game.nds"` works too.

## On Linux: ./BUILD-LINUX.sh

```
./BUILD-LINUX.sh                      # finds your ROM nearby, or asks
./BUILD-LINUX.sh "/path/to/Spirit Tracks (USA).nds"
```

It asks before installing missing packages (git, python3-yaml, gcc, make, ninja-build,
libsdl2-dev) and installs Unicorn with pip. The program is in `dist/st-native-linux/`.

## What's downloaded

- the zeldaret/st decomp at the commit the translator was tested with (symbols and section
  layout, no game code); a Rev 1 dump uses `tools/rev1/config-usa1` from this repository instead,
- dsd v0.12.0 (extracts the ROM's files for the translator),
- Unicorn 2.1.4 (the DS's ARM7 processor is still emulated; the official Python wheel provides
  the Windows DLL),
- SDL 2.32 (window, sound, controllers),
- Ubuntu packages if missing: git, python3-yaml, gcc, make, ninja-build, mingw-w64,
  libsdl2-dev,
- on Windows instead: Python 3.12 (embeddable), WinLibs GCC 16.2 (UCRT), all into the work folder.

Nothing derived from the game is downloaded or uploaded. The ROM's files are extracted into the
decomp's `extract/` folder only for the translation and removed afterwards.

## Development builds

`./build.sh <decomp root> <unicorn include dir>` builds `build/native/st-native` (Rev 0) or
`build/native-rev1/st-native-rev1` (Rev 1, from the root `tools/rev1` makes);
`ST_ROM=<dump> ./build_win.sh <root> <unicorn include> <unicorn.dll dir> <SDL2 mingw dir>`
cross-compiles the Windows program. Both end with `tools/pin_layout.py`, which pads the program
so save states keep loading in later builds (see `tools/layout_pins.txt`). The checks run before
a release are in [RELEASING.md](RELEASING.md).
