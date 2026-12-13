# Changelog

## v0.9.1: folder names in any language

- **Folders named in any language.** The Windows programs now use UTF-8 for file names (Windows 10
  version 1903 or later), so the game, BIOS, saves, save states, screenshots and the self-test work
  from a folder with letters outside your PC's language setting (for example Chinese, Russian or
  Japanese on an English Windows, or names mixing them). Before, the program couldn't see the game
  files next to it there and asked for them. If you keep your game files in a folder with accented
  letters away from the program, it may ask for them once after updating. Save states from 0.9.0
  still load.

## v0.9.0: first public release

Spirit Tracks on one screen and on buttons (Windows; Linux by building it).

- **Native recompilation** of every ARM9 function of Spirit Tracks (USA), Rev 0 and Rev 1:
  `st-native.exe` plays Rev 0 and starts `st-native-rev1.exe` for a Rev 1 dump.
- **One 16:9 picture**: the field and the train fill the window with the map in a corner (five
  sizes or hidden); menus, the map view, the rail map and the Collection take the screen;
  two-screen fights and cutscenes are one view from a camera placed where the screens meet
  (Stagnox's and Malladus's rooms keep the DS's tall view: the game draws those bosses' upper
  halves on the top screen only).
- **Every touch action on a button**, with a prompt for what the action button will do:
  walking, sword, rolling, items (quick or aimed), talk and answers, menus, the map and its notes,
  the rail map (routes, waypoints at forks and stations, GO!), the train (gear, track switches,
  whistle, cannon aimed at the nearest enemy), the Spirit Flute, Phantom Zelda (free move or the
  DS's drawn paths; Warp, Torch and Wrecker Phantoms; riding her shield), push blocks, Crested
  Doors, rabbit catching, the Goron Target Range (which never aims at a Goron's face).
  Keyboard and mouse, Xbox and PlayStation controllers; the mouse is still the stylus.
- **The game's text in PC wording**: 81 pages that explain the stylus or microphone rewritten for
  the keyboard or the controller in use.
- Widescreen 3D, high-resolution 3D on the graphics card, texture filters (Smooth, xBR, HQx),
  frame rates above 60 with in-between pictures, music and sound volume, rumble, text speed,
  rebindable keys and buttons, ten save-state slots (states keep loading in later
  versions unless an update changes the game's core; its notes will say so), an updater
  and a self-test.
