# Changelog

## v0.9.4: remastered looks, a new text font, train speed and a wider view

**Save states made by 0.9.3 won't load in this version** (the new Text font needs a hook in the game's own code).
Your game's own save carries over as always.

**New looks** in Settings > Display, all off by default, after the "remastered" look of fan videos of these games.
They need the graphics card (Settings > Display > 3D: Graphics card).

- **Texture filter: HD 4x and HD 6x.** The port's own filter (not xBRZ's code). Each texture's areas of one colour
  become smooth rounded shapes with clean edges, its dither patterns become soft blobs, and its gradients stay
  gradients. Big textures are enlarged less (to 1024 a side). The work runs beside the game: on entering a new place
  the plain textures show for a moment (about a second on a fast PC) while the HD ones are made, instead of the game
  stopping. Details one texel wide (a dot of an eye) fade into what's around them, as in the remasters.
- **2D filter: Off, All, All but the HUD.** The same smoothing on the game's 2D pictures: text boxes, menus, maps,
  letters, the hearts, buttons and the minimap. "All but the HUD" keeps the field HUD (hearts, item button, Menu,
  minimap, keys, Rupees) as the DS's pixel art. **2D filter style** picks how: HD, xBR 4x, HQ4x, or **Crisp** (clean,
  even edges like the remasters, from the Phantom Hourglass port).
- **Text font: Game (DS) or RocknRoll One** (from the Phantom Hourglass port). The game's text (talk, signs, menus,
  answers) is drawn in RocknRoll One, a smooth font, at the picture's full resolution, each letter where the DS puts
  its own. The DS font is the default. Text already on screen changes with the next line.
- **Sun shadows: Off, On.** A sun above and to the left casts soft shadows from everything solid onto everything else:
  Link, Zelda, people, the mailbox, walls, trees, the train. The DS's round shadows under characters are left out
  while it's on.
- **Glow: Off, Soft, Strong** (from the Phantom Hourglass port). Small bright lights (sparkles, flames, magic) softly
  light up what's around them.

**Play:**

- **Train speed** (Settings > Gameplay: Normal, Fast 1.5x, Faster 2x). The Spirit Train runs, speeds up and slows down
  that much faster in every gear on the realms' tracks. The Dark Realm and the train fights keep the DS speed. Normal
  (the DS speed) is the default.
- **Widescreen: nothing pops in at the sides any more.** The game decided which people, signs, posts and plants to
  draw by the DS's 4:3 view, so at the left and right of a wide picture things appeared only once they reached the
  middle part. The camera's view now covers the whole wide picture (with widescreen off, the DS's own view).
- From the Phantom Hourglass port: in two-screen scenes, a frame the game ran late no longer shows one screen's picture
  in the other's place for a moment.

## v0.9.3: the title logo, and the Menu bar, Rail Map and shops by controller

**Save states made by 0.9.2 won't load in this version** (the engine's 2D drawing changed). Your game's own
save carries over as always. On Linux, a state from a build whose constant tables sit elsewhere is now refused
with the usual message instead of crashing on loading.

- **The Menu bar's buttons by controller, early in the game.** The lower row (Save, Collection, Map, Rail Map
  and the arrow that folds the bar) is now found from the game's own button sprites. Before the Rail Map is
  yours, Map, the empty space beside it and the arrow were one target whose middle was empty, so neither Map
  nor the arrow could be chosen; later in the game Collection and Map were each two targets. On the train,
  choosing Map opened the Rail Map.
- **The Rail Map from the Menu bar.** Three places on it were taken for an answer in a conversation, so the
  focus stayed on that one box and B ("go back") picked it, opening a place's map; B there came back to the
  rail map, so there was no way out with buttons. Now every place is a target (Action shows its map, as a tap
  does on the DS) and B goes back to the field.
- **Shops by controller.** In a shop (the counter view) the focus ring found nothing, so Quit could only be
  clicked and a controller couldn't leave. Quit, and Buy once a ware is chosen, are now focus targets, and B puts a
  chosen ware back and then leaves. Choosing a ware still needs the mouse, and where to click doesn't match the
  picture yet (the game takes the click for the red potion well above where the potion is drawn): being looked
  into.
- **The title logo is back.** Since the two-screen scenes became one picture, the title could be drawn from
  the wrong screen's picture once the game had shown anything before it (the boot screens), so "The Legend
  of Zelda: Spirit Tracks" was missing over the tower.
- From the Phantom Hourglass port: widescreen bars split between two panels at the seam where their colours
  change, so each panel keeps its frame (no change seen in Spirit Tracks' bars); the stairs iris covers the
  wide sides from its first frame when going into the stairs; Linux builds keep the engine's constants in
  place across versions.

## v0.9.2: our own ARM processor, Phantom Zelda's switches, and a Linux download

**Save states made by 0.9.0 and 0.9.1 won't load in this version** (the engine underneath changed). Your
game's own save (the file you continue from) carries over as always: save in the game before updating.
From this version on, the part of the program that keeps states loading in later versions also holds
its constant tables in place (before, a later build could move them and a state could then crash on
loading instead of being refused).

- **A Linux download.** Alongside the Windows zip there is now a Linux zip (64-bit, glibc 2.38 or newer:
  Ubuntu 24.04, Fedora 39, Debian 13, Arch or later; SDL2 installed). On Linux the game now asks for a
  missing ROM or BIOS file with the desktop's own file chooser (zenity or kdialog) and shows its messages
  in a window, as on Windows.
- **No more Unicorn: the port runs the DS's second processor itself.** The DS's ARM7 (sound,
  touch screen, clock, firmware) and the rare game code the translator never saw now run on the
  port's own ARM interpreter instead of the Unicorn library. It was checked against Unicorn
  through every test segment, slice by slice, with identical results, and the test segments
  ran 8-21% faster. `unicorn.dll` (9.6 MB) is no longer part of the
  download; an updated install removes the old one when it starts.
- **The DS's second processor is now compiled too.** The ARM7's program is turned into native code when
  the game is built (most of what it runs: 89% of its instructions in a test walk), and its share of the
  game's time drops from about 7% to about 4%. It runs exactly what the interpreter would, checked
  through every test segment slice by slice; code it hasn't seen still runs on the interpreter.
- **Phantom Zelda, Default move:** a press of the Zelda key now starts drawing her path: steer with the
  stick, and letting go of the stick sends her along it while the stick walks Link again. Before, the key
  had to be held while steering, which a controller can't do (the key is D-pad up, under the stick's
  thumb), and a press only showed her, so the stick then took the view back to Link. Holding the key and
  steering still works. Link no longer walks while her path is being drawn.
- **Phantom Zelda, Action:** pressing Action while Zelda had the stick still did Link's Action (a tap at
  whatever Link's prompt was on, or in front of him), and the game handed the view back to Link moments later.
  While Zelda has the stick, Action is hers only (Warp, Light, Grab, Hit), and Link's buttons wait.
- **Phantom Zelda strikes crystal switches.** On the DS a path drawn from her and ended on a crystal
  switch sends her to strike it. Now, with a switch in view, "Hit" shows over it: Action (Free move) draws
  that line, and in Default move her path shows "Hit" as it reaches the switch and letting go sends her.
  So far for the plain Phantom (the sword); other kinds of Phantom and other things her line can end on
  (enemies, for one) will follow once each is checked in the game.
- **Phantom Zelda after a stair:** on a new floor the port lost track of which kind of Phantom she was in,
  so Warp, Light and the new Hit were missing on that floor. The kind is now kept with her.
- **Link's buttons beside Phantom Zelda:** with her standing next to Link, Action (and the sword or a roll
  toward her) could put the port's touch on her, and a touch on her hands the game to her: control went to
  Zelda. Link's taps and strokes now keep off her (Action with nothing to act on does nothing there; the
  swing starts from Link's side; the roll's taps go past her).
- **Flat 3D sprites in two-screen scenes:** the game reads the 3D hardware's combined camera matrix back
  for its billboards (sprites that always face the camera); the port answered with its own widened view,
  so the widening was applied twice. It now answers what the DS would (from Phantom Hourglass, where it
  showed as flat discs instead of bombs).
- **The round iris at stairs and doors** no longer ends with black side bars for a few frames as it
  opens: the hole is followed over the whole wide picture until it passes the corners.
- **Building on Windows from source** (`BUILD-WINDOWS.ps1`) stopped at "The translator failed." since the
  ARM7 compile: the script now copies the profile tool the translator needs.
- **Letting go of a block:** Action, roll or the sword let go by touching the ground beside Link, as the DS
  does; that touch could land on the block's own arrow (moving it again) or on a wall (leaving Link
  holding it). It now picks a free square beside him, away from the block, and tries the next if he still
  holds on; pressed while the block slides, it waits for the slide to end.
- **Tower of Spirits' two-ringed doors:** "Grab" on a ring for Link, and for Zelda a "Grab" marker on the
  other ring (Action, as for Warp and Light); with both holding, the door opens.
- **Tears of Light and small keys under your hearts.** The DS keeps them in the map screen's corners,
  which in the corner map were only smudges; they now sit in a row under the hearts.
- **"Do you want to go back to the entrance?"** in the Tower's lobby: the gold ring jumped about and sat
  on the question's words instead of Yes / No. In scenes with 3D on both screens the answers were found
  on every other frame only, and the ring was placed by the wrong picture; it now stays on the answer.
- **Spirit Tracks now looks for updates when it starts** (Settings > "Look for updates at start"
  was on, but only Phantom Hourglass acted on it), and clears the files an update leaves behind.
- **3D quality no longer drops on fast graphics cards.** The automatic step-down of the 3D resolution
  read time spent waiting on the card as slowness; it now steps down only when frames are really late.
- **Nintendo-style button prompts** for Switch Pro Controllers and Joy-Cons (chosen automatically, or
  Settings > Controls > Button prompts > Nintendo), and **Settings > Controls > Switch pad layout**:
  "Nintendo style" puts Action on the right button and Roll / Back on the bottom one, as on a Switch.
- **Train cannon:** a shot at a creature drawn behind one of the train's touch-screen buttons (Route,
  Menu, the gear lever, the whistle, the track switch) pressed that button instead (Route opened the
  rail map mid-ride). The cannon now aims at a part of the creature that shows, as you would with the
  stylus.
- **Action while walking:** pressing Action on a prompt while still pushing the stick often did nothing
  (a rock showing "Lift" wasn't lifted, a carried one wasn't thrown). Link now stops, does it, and the
  stick takes him again once it's done (let go and push again to change your mind).
- **Throws** now go as far as the stylus throws them on the DS (they fell about a fifth short sideways).
- **Screenshots** (F12) are named `st-<date>.png`; they were named `ph-...` like Phantom Hourglass's.
- **Goron Target Range:** the cannon's marker no longer aims at signs with a Goron's face (they cost 30
  points each). A test run had 8 fewer penalties and scored 980 instead of 730. Boards that turn round
  can still turn to their Goron side while the ball is in the air; that's next.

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
