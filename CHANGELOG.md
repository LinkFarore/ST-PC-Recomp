# Changelog

## v0.9.10: Byrne by buttons, Clips that bring you back, and fixes

Save states made by 0.9.9 still load.

- Byrne's fight at the top of the Tower of Spirits can be played by buttons. When his gauntlet misses and sticks in the floor, press the Zelda key and then the action button on "Grab": Zelda goes and pulls it, as a line drawn to it does on the DS, and Byrne comes down for Link's sword. While the gauntlet and Zelda are both on screen the view stays on Link, so the gauntlet doesn't slide out of sight. Before, the port offered nothing for the gauntlet, the Zelda key was often ignored in this arena, and its prompts were placed for the wrong half of the picture: the arena is drawn across both DS screens, and the port lost Zelda's icons on every other frame and sometimes read the upper screen's camera. When the gauntlet holds Link, one press of the Zelda key now hands her the stick so she can free him.
- Clips: when a clip ends or is stopped, you are back where you were before you played it, with your save as it was. Before, the game went on from the clip's last moment. Picking another clip while one plays keeps the same return point. During an export only Select is taken. Importing a save during a replay checks the file first, so a file that isn't a save leaves the replay as it was. Paused, a frame back is , or LB (the controls text said L).
- On the rail map, the selection starts on GO! once a route is drawn. On some routes (one to the Snow Sanctuary, for example) the GO! button touches Link's train icon just below it, the port took the two for one bigger shape, and the selection started on CANCEL, so the action button dropped the route instead of setting off.
- The self-test (Run self-test.bat) takes a save downloaded for a cheat device, such as an Action Replay .duc renamed to SpiritTracks.sav. The game itself plays such a file, but the self-test copied only its first megabyte, cut off the end of the save, and reported "Loads file 1 of your save: FAIL".

## v0.9.9: every Lokomo duet by buttons and a tidier Spirit Flute

Save states made by 0.9.8 still load.

- The Sand Sanctuary's duet with Rael can be passed by buttons. His song starts on the LB pipe, and each of his turns puts the pipes back at rest while the port's pen stays down where the last note left it, so after a last note on LB the first pipes were out of the pen's reach and no note of Link's turn counted. The pen is now put down again where the pipes stand whenever a pipe is out of its reach. All five Lokomo duets (Gage, Steem, Carben, Embrose and Rael) were played through by buttons.
- The Spirit Flute's button row no longer stays over the scene that follows a Lokomo duet: it shows only while the game shows the pipes.

## v0.9.8: a train crosshair, Malladus's last fight on one screen, Clips, screen filters and fixes

Save states made by 0.9.7 still load.

- The train has a crosshair on a controller. The left stick moves it over the view and A fires the cannon where it points. Over an enemy it slows, turns orange and settles on it, follows the enemy while you rest the stick, and aims the shot so it hits; over a rabbit it shows "Catch". The D-pad now works the gear lever (up / down) and the track switch (left / right), and the right stick still looks around. The whistle, Route and Menu buttons are unchanged, and so is keyboard and mouse play. The game's own lines about the gear box, the rail switch and the cannon name the D-pad and the left stick on a controller (English, French and Spanish).
- Malladus's last fight shows on one screen the way Crayk's fight does in Phantom Hourglass. Once you have Link, the arena fills the screen at full resolution and widescreen, and the DS's top-screen close shot of Malladus, seen from behind Link and Zelda, sits in a round bubble in the top right. Zelda's lines during the fight appear beside the bubble. In the talk before the fight, the screen shows Link and Zelda with the text box below them; before, the two DS screens were stacked and the text box covered their faces. Mouse clicks on the arena go where you click.
- Beedle's Air Shop shows the prices you pay. Beedle takes his Point Club discount off at the counter, but the shop board showed the full price (300 Rupees for a Dark Pearl Loop that cost 150). The board now asks the game for the price the same way the counter does.
- New screen filters in Settings > Display: Screen look (Scanlines, LCD grid or CRT, lined up with the DS's pixels), Screen look strength, Colours (DS screen: the softer colours of a DS's own screen) and Edge smoothing. They are all off by default and need the graphics card to draw the window.
- With Sun shadows on, glows and pools of light (such as the light in the Forest Sanctuary) no longer cast dark patches on the ground.
- A quick tap on a Spirit Flute note button now plays the note. The game counts a note only after the pipe has slid under the mouthpiece and it has heard about a sixth of a second of blowing, so taps shorter than that were lost, and the Lokomo duets could fail ("Don't get distracted by my part.") when you played in time. A tap now plays its whole note; holding a button works as before.
- The Menu bar's items can all be chosen by buttons again on later saves: with some sets of items the row was read as one piece (so neither the stick nor Action could pick an item, and the Spirit Flute at its end was out of reach), and the chosen item's ring could join it to its neighbours.
- Clips: record a stretch of play and watch it again. Settings > Game > Record a clip (or Ctrl+F12) starts one, and Enter there (or Ctrl+F12 again) stops it; clips are kept in the clips folder beside your save. Play shows the clip as it happened, at any window size and with any look settings. While it plays, Start / Enter pauses; paused, R or . steps a frame, L or , steps a frame back, [ and ] (or the D-pad) jump a second; Select / Backspace stops. Export writes every picture as a PNG at the window's size and the sound as a WAV into clips/NAME-export. A clip plays only in the build that made it. Playing or exporting a clip leaves your save file as it was (the game saving during the clip is replayed, not written), and closing the game while recording keeps the clip.
- The Anouki Village general store's wares can now be picked. The shop board took the wares' screen places from both of the game's shop cameras, so on that store the places came from the shopkeeper's view and picking a ware did nothing. It now takes them only from the close-up of the counter. The Goron Village store and the Castle Town shop work as before.

## v0.9.7: train customization on one screen, smoother menus, a better train cannon and fixes

Save states made by 0.9.6 still load.

**Train boards: Alfonzo's Arrange Cars and Linebeck's Purchase Car on one screen.** On the DS these split the train,
the speaker and the choices across both screens, a page at a time. Each is now one board built from the game's own
pieces (read from your game file) and the cars' own 3D models:
- **Arrange Cars (Alfonzo, Aboda):** your whole train on the Collection's parchment with the chosen kind of car glowing,
  a card with the car's name and description, the four kinds in a row and every style of that kind on a tray (cars you
  don't have yet as silhouettes). Choosing a style puts it on the train at once, as the game does; OK asks "Is this
  good?", Back puts everything back.
- **Purchase Car (Linebeck's Trading Post):** the chosen car turning in the window (a silhouette until you own it),
  Linebeck's words, the price in the game's treasure panel with how many of each you have and need, Buy (only when you
  have the treasures) and Quit, and the kinds as tabs over the list with its scroll bar. After buying, "Later / Yes"
  asks whether to fit it now.
- Keys: the stick or arrows choose, Action is OK / Buy, Roll is Back, and the item bar's and item's buttons (Q / E,
  LB / RB) change the kind. Everything takes a click too.
- The game still does the buying and swapping: the board works the game's own screens underneath, so your save is
  changed exactly as on the DS.
- On Alfonzo's tray the chosen car (the one turning) keeps its gold ring and takes a click, and turns at the same size
  as the cars beside it.

**Shops: a price not yet known shows "..."**. The board gets each ware's price from the game's own price calculation,
which runs while the shopkeeper speaks; right after loading a save state at the counter (in a new session) the prices
were blank until he next said something. They now show "..." until then (choosing a ware makes him speak).

**Train boards: the green check marks the car on the train** (the grey swirl is gone), on Alfonzo's tray and on the
card ("On your train"). Cars you own already show in colour.

**Train boards: no glimpse of the DS screens.** Opening a board showed the game's own two screens for about 13 frames,
and closing it for about 30, while the game changed screens. The board now stays up through those frames (its keys wait
until the game has finished changing).

**Choosing a station on the rail map:** the route is drawn from the little train icon, which was looked for at one place
in sprite memory only; it is now also found by its picture. Each Action, look and Route press on the train and its rail
map is noted in st-native.log (up to 150 a session), to track down presses that seem to do nothing.

**Menus no longer lag with the text font on.** The Collection and its letters ran at 5-15 frames a second with Settings >
Display > Text font on RocknRoll One: the font looked for each set of the game's letters in every picture on screen and,
with 16 sets over 4 pictures and room to remember only 32 places, searched most pictures again every frame. It now
remembers every place, and doesn't search again where nothing has changed. The pictures are the same as before, frame
for frame.

**Train boards: smoother.** Choosing another kind of car, a car in Linebeck's list, or opening a board froze the game for
0.1-0.3 s: each car's picture was drawn while the game waited (8 of them for a new kind), the turning car's first picture
too, and the text font searched the boards' own art for the game's letters. Car pictures are now drawn in the
background ahead of time (every kind's, as soon as a board opens), the board waits for one without drawing itself again
every frame, and the text font leaves the boards' art alone. A whole board is drawn 3-4 times faster (Linebeck's window
light is worked out once). Also fixed: the strips in Linebeck's list read past the end of their picture, which could
draw stray dots along their lower edges.

**Starting from a launcher.** A game file handed over at start, `--game=PATH` or the variables RECOMP_GAME /
RECOMP_BIOS7 / RECOMP_BIOS9 that RecompLauncher sets, is used before the usual places (settings.ini, the folders near
the program). When RecompLauncher starts the game (RECOMPLAUNCHER=1), the game doesn't check for or install updates
itself, and Settings says the launcher keeps it up to date. (The release files RecompLauncher reads come later.)

**Tears of Light and keys under the hearts:** the map screen's own copies are hidden while the row is drawn. They are
now checked again right before each picture is drawn, so when the game moves its sprites to other slots that frame the
copy is still the one hidden, not whatever sprite took its slot.

**Building on Linux from a download or clone:** GitHub keeps the build scripts without the "executable" mark, so
`./BUILD-LINUX.sh` said "Permission denied" (and `bash player_build.sh` stopped at its own call of `build.sh`). The
scripts now run each other through `bash`, and the instructions say `bash BUILD-LINUX.sh`.

**The train no longer sticks in reverse.** While the right stick was held to look round (as when backing up), or
even tilted a little, moving the lever did nothing: the lever's stroke carried on from the look's drag, which the
game took as more looking. The pen now comes up first, for the lever, the track switch and the whistle, and the look
picks up again after. **Left-handed**, the lever couldn't be moved out of reverse at all: there the game draws the
reversed handle further in than a mirror of the right-handed one, so the port lost sight of it and ignored every push
(D-pad and stick). The handle is now found anywhere in the gear box. Each lever push is also noted in st-native.log
(`[train-lever]`, up to 200 a session).

**The train's cannon hits more.** The ball flies to where the tap's line meets the ground, and the port tapped a
creature 0.6 above its feet, so shots went over the boars. Creatures are now tapped just above their feet, as Phantom
Hourglass's sea cannon does (the Target Range's signs, boards and balloons keep the old spot). On the same Forest
Realm ride the train now ends with every heart; before, with three of eight. Near creatures are preferred over far
ones near the middle of the view, and a press while a ball is still flying is kept and fired as soon as the cannon is
ready (it was lost).

**A lighter file screen.** Its wooden board is drawn once and kept, not rebuilt from dozens of scaled strips every
frame: about 40% less drawing time there.

**Pictures stuck for seconds with the text font and the xBR / HQ 2D filter (both games).** With Settings > Display >
Text font on and the 2D filter's style xBR 4x or HQ4x, a picture with letters in it was only redrawn when its letters
moved: on the file screen Adventure and Battle took seconds to appear after Start, the sword stopped mid-swing and
Erase stayed half off the bottom. The enlarged picture is now redrawn whenever anything in it changes.

**The file screen's frieze wraps round** as on the DS: it is two layers, and the second (the part that has come round)
was left out, so one piece slid off into the ornament behind it.

**Fixes from the release review.** A rare crash on Alfonzo's board when the window's size changed while a new train
was being drawn (the old picture was freed while still on screen); a cannon press kept on the train could fire much
later, after a station or the rail map; the tears and keys under the hearts (and Phantom Hourglass's item counts) could
show for a frame when the game moved its sprites; the train board drew itself whole on every tap the port made for you;
after loading an older save state, the text font could leave some messages in the DS's letters for minutes; a car
picture that couldn't be drawn no longer keeps the board redrawing.

**Sun shadows reach 60 units from the camera** (40 on the train): what is near casts and takes shadows, the sky and far
scenery don't. The sky in this game is real geometry, and it took the long shadows of near things as dark wedges across
it (seen in the opening and on the title screen); on the train the shadow map, fitted out to the horizon, was coarse.
Towns and rooms lie well within the reach (Aboda's whole view is within 40).

## v0.9.6: the settings menu in the game's own look, languages, left-handed play and steadier shadows

**Save states made by 0.9.5 won't load in this version** (a change in the 3D engine's core, for the shadows
below). Your game's own save carries over as always.

**The settings menu in the game's own look.** The menu is now built from Spirit Tracks' own Options and file screen:
the wood Options board with its yellow arrows (orange on the chosen setting), the file screen's bars as the pages, the
sword pointing at what is chosen, the Collection's scroll bar, a file's parchment plaque for each setting's help, and
the file screen's green pattern behind. The pieces are read from your own game file when the menu first opens; nothing
of the game ships with the program. Settings > Game > Menu look switches back to the plain menu. A click on a setting's
left arrow steps it back. A changed or damaged game file can't crash the menu: any piece that doesn't read right
gives the plain menu.

**Sun shadows** (Settings > Display, off by default)
- **No more shadows jumping at the picture's edges.** Things just off the picture (a house's roof above the top, a wall
  past the side) cast no shadow, because the 3D engine drops whatever is wholly outside the view, and the game itself
  stops drawing people and objects past the sides. As the camera moved, their parts came and went, so shadows near the
  edges changed shape (seen walking around Castle Town). They are now kept for the shadows only, and with shadows on the
  game draws things a little past each side too.
- **The shadow map changes size less often.** It used to resize whenever what was in view grew or shrank a little,
  moving every shadow edge slightly; now it grows when needed and shrinks only after a few seconds.

**Shops**
- **"Continue" shows while the shopkeeper hands over what you bought.** In Whittleton's and Papuchia's shops the board
  showed Buy / Put back under "You got 10 prize postcards!" (pressing Action only moved the talk on, so nothing was
  bought twice). The game's page arrow is found the same way in every shop now. Whittleton's and Papuchia's shops were
  checked by buttons: the board, the list, a purchase, a refused one ("You can't carry any more") and leaving.
- **The shop board shows the game's own rupee** for your wallet and the prices, instead of a drawn one.

**Speed**
- **The file screen runs faster.** The gold selection ring round a file was the slowest thing on that screen (it worked
  out every pixel of the panel five times a frame); it now skips the flat inside. The new text font also looks for the
  game's letters less often while they keep changing.
- **Very slow frames are written to st-native.log** (any frame over half a second, with where its time went, how much of
  it the port was actually working, and how many times the PC had to read memory back from disk), so a freeze can be
  tracked down from the log.

**Left-handed play**
- **The train works with a left-handed save.** The game moves the train's lever, whistle cord and buttons to the other
  side when you choose Left Hand in its Options; the port's train keys and buttons now follow them there (before, the
  lever and whistle did nothing and Route opened the menu bar), and the corner map moves to the right side.

**Languages** (Settings > Game > Language)
- **Play in English, French or Spanish.** The North American cartridge holds all three; the port used to always pick
  English. "Automatic" follows your computer's language. Choose one and press Enter: the game restarts at the title in
  that language (your saves are the same in every language). A language chosen but not taken with Enter is forgotten
  when the menu closes (from the Phantom Hourglass port).
- **The game's text about the touch screen and stylus is rewritten in French and Spanish too**, with your keys and
  buttons named in that language. The port's own menus are still in English.

**Controls**
- **Train keys and buttons** (Settings > Controls > Train keys / Train buttons): give the train its own keys and pad
  buttons for speed up, slow down, left, right, whistle, cannon and the route map. Unset ones work as on foot, as before.
- **Item button: Hold or Toggle** (Settings > Gameplay): with Toggle, one press takes out the held item's aim and the next
  press puts it away, instead of holding the button down.
- **Dizziness: As on the DS or Off** (Settings > Gameplay, from the Phantom Hourglass port): about seven rolls or spin
  attacks in a row leave Link dazed with stars for a few seconds. Off lets him roll and spin as long as you like.
- **Aim speed: Slow, Normal or Fast** (Settings > Gameplay) for the aiming reticle of the boomerang, bow, whip and others.
- **Answers can't be chosen by accident.** When the game asks a question, the answer button now has to be let go for a
  moment first, so pressing through a conversation no longer picks an answer you didn't read.

**Display**
- **Long settings pages scroll** instead of shrinking their text (the Display page's text had become a few pixels high
  at 720p). A scroll bar shows where you are; the arrows, the stick and the mouse wheel move through it.
- **The Display page's last settings are back.** A page could hold only 16 settings, so the Display page's last ones
  (texture pack, saving textures, the frame counter, two-screen scenes, V-sync) never showed; v0.9.5 already missed
  most of them. All 21 show now.
- **Cutscene focus** (Settings > Display, off by default): in cutscenes, things far behind the nearest people blur a
  little, like a camera's focus.

**Reporting a problem**
- **Settings > Game > Report a bug** saves a report file with the port's version, your game's version, your settings and
  the end of the log (with your folder names and your user name taken out, also on other drives), opens its folder, and
  opens the bug form on GitHub with the version and computer filled in. Attach the file to the form. On Linux the folder
  opens even when its name has an apostrophe in it.

**For developers**
- **Developer > Inspector** shows where you are (scene, room, entrance), Link's position, hearts, rupees, held item, keys,
  and which story flags changed since entering the area.
- **Developer > Go to any scene** lists every area by name.
- **tools/ci_check.sh** builds the port without the game (to catch build errors) and checks the Python tools and
  dialogue rules; `dot-github/workflows/checks.yml` runs it on GitHub for every push.
- **tools/dialogue/dlgtool.py --no-rom** checks the dialogue rules' syntax without a ROM.

## v0.9.5: a shop board, Phantom Zelda's talk and switches, the Spirit Flute and steadier shadows

Save states from 0.9.4 still load (only the port's own button and picture code changed).

**The Spirit Flute**
- **Notes land on the middle of each pipe.** The mouthpiece's line stood on the edge between two pipes, so a held note
  could slip to the pipe next to it. The pen now goes where the chosen pipe sits right under the line, measured from
  the game's own picture, and the note is blown only once the pipe has stopped there.
- **The flute screen is widescreen and at your resolution.** It showed the DS's 4:3 picture at the DS's size. Link
  playing is now drawn like the rest of the game: wide, with the 3D at the resolution you chose.
- **"Put away" shows on the flute screen** with your Menu button, beside the notes.
- **The notes' legend goes away with the flute.** It stayed on screen after the flute was put away.

**Phantom Zelda**
- **Zelda talks to other Phantoms.** While she has the stick, a "Talk" prompt shows over a Phantom near her, and Action
  makes her walk over and talk to it, as drawing her line to it does on the DS (she distracts them, and some give hints).
  A Wrecker Phantom can't talk, as on the DS. It also works right after loading a save state.
- **"Hit" shows by crystal switches after loading a save state.** With Zelda in a Phantom whose kind the floor no longer
  knew (after a save state's load or a stair), Action had nothing to offer by a crystal switch. It now shows "Hit", and
  she walks over and strikes it.

**Text font**
- **RocknRoll One shows while the text is still typing.** The game's DS letters showed until a page had finished
  typing, then turned into the new font.
- **No DS letters on a page's first frames.** As a page began, its first letters could show in the DS font for a frame
  or two before the new font took their place.

**The top screen in conversations**
- **When a character points you to the top screen, it is shown.** Some lines ("Look, my dear. The closest one is
  here...", "South of the Forest Temple is a sanctuary...") show a picture on the DS's top screen, such as the realm
  map with an arrow. The picture now appears framed at the top right while those lines are up, and fades when the
  conversation moves on.

**The rail map**
- **The rail map's first lesson can be read before you plan a route.** The lesson's pages showed over a map that already
  took your input, so the pages couldn't be turned with buttons. The map now waits until the lesson is over, and its
  key legend stays hidden meanwhile.

**Shops: a shop board of the port's own**
- **The shop is now a board, as in the Phantom Hourglass port, built from the game's own data:** the shopkeeper,
  what they say (the game's words, with the price filled in, in the game's font or the text font you chose), and a
  list of the wares, each with its own 3D model from your game files, its name in the game's words and its price
  as the game works it out. Your wallet is at the bottom. Up and down go through the list, Action picks a ware
  and then buys it, B puts it back or leaves, and the mouse can click any of it. Purchases go through the game's
  own shop as before.
- **The highlighted ware turns, and a picked ware comes forward.** The ware under the cursor turns slowly in its row;
  picking it brings it forward over the list, enlarged and still turning, with its name and price under it, and
  putting it back sends it home (the cursor stays on it). The enlarged pictures are drawn in the background while a
  ware is highlighted, so the game doesn't stutter.
- **The board opens straight away.** For about a third of a second after talking to the shopkeeper, the game's own
  view of the counter from above showed before the board. The board now shows from the first frame, its list filling
  in as the wares appear.
- **A picked ware is sharp from its first frame.** The enlarged ware could show a blurry, enlarged copy of its small
  picture the first time it was picked. Only full-size pictures are shown now.
- **The Ruto Crown's model is no longer flattened.** Some joints of the game's models were turned the wrong way when
  their pictures were drawn, which squashed the crown.
- **Item pictures draw about nine times faster at large sizes** (their dark outline). They look exactly the same.
- **Wares could only be chosen with the mouse, and only by clicking well above where they were drawn.** Fixed by the
  board; where the board isn't used, the counter is now shown at the DS's framing, so clicks land on the wares,
  and the wares are focus targets for the D-pad.

**The Lokomo duets**
- **The flute lesson is shown and can be read with buttons.** Before a duet the Lokomo teaches you the Spirit Flute in
  a text box on the touch screen, which the flute's view left out, and the pen held on the pipes kept the page from
  turning: the lesson couldn't be read or passed without the mouse. The box now shows at the foot of the picture and
  Action (or B) turns its page.
- **The key row no longer covers the song's notes.** In a duet the row of pipe keys moves below the staff.
- **Notes play sooner after their key, and always after the same delay.** A key press now takes the pipe straight
  to the mouthpiece, so the note sounds about a sixth of a second after the press whichever pipe it is (it took up to a
  third of a second for far pipes before). This matters for keeping time in a duet.

**Sun shadows** (Settings > Display; off by default)
- **Steadier shadow edges.** The shadow map was fitted afresh every frame to whatever was in view, so its size and
  grid changed with every camera step and object that came or went, and shadow edges could crawl and flicker (seen
  by the train in the Tower of Spirits). The map now keeps its size until the scene needs another, moves in whole
  steps of its own grid, holds its depth range steady, and is offset so surfaces don't shadow themselves.
- **Things at the picture's edge cast their whole shadow.** A thing partly out of view used to cast only the shadow
  of its visible part, so the shadow changed shape as the camera moved.
- **Shadows stay put when the camera turns.** The sun shone from a fixed direction on the screen, so wherever the camera
  turns (the Tower of Spirits' hall, as you walk round the train) every shadow swung round with it. The sun now keeps
  its direction in the world; with the usual camera the shadows look exactly as before.
- **Lights and see-through things take no shadow.** Glows, light beams and see-through surfaces were darkened too, so
  the glowing light below the Tower's rim had shadows across it.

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
