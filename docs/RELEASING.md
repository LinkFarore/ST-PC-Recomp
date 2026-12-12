# Making a release

The program is published as a zip of the Windows builds: `st-native.exe` (made from the USA
Rev 0 cartridge) and `st-native-rev1.exe` (Rev 1); each starts the other when given the other
revision's dump. They contain code translated from the game (like other recompilation ports),
never the ROM, the BIOS, or anything else read from them at run time; players bring their own.

## Once: the public repository

With GitHub Desktop, signed in as the publishing account (LinkFarore):

1. Name the folder exactly like the repository, `ST-PC-Recomp`: Desktop names the
   repository after the folder.
2. Rename `dot-github` to `.github` (the issue forms).
3. Desktop > File > Options: *Accounts* shows LinkFarore; *Git* has the name `LinkFarore`
   and the noreply address from GitHub > Settings > Emails ("Keep my email addresses
   private"), ending in `LinkFarore@users.noreply.github.com`.
4. File > **Add local repository**, choose the folder; Desktop says it isn't a repository
   yet: click **create a repository** and keep the name and path it fills in (changing the
   name makes a new empty folder inside this one). No README, Git ignore *None*, License
   *None*. **Create repository**.
5. **Publish repository**: name `ST-PC-Recomp`, untick *Keep this code private*.
6. On github.com, the repository's About (gear icon): a description and the topics
   `zelda`, `spirit-tracks`, `nintendo-ds`, `recompilation`, `static-recompilation`,
   `pc-port`. Settings > General: Social preview = `docs/images/social-preview.jpg`;
   Features: Issues on, Discussions on, Wiki off.

The in-game updater asks `api.github.com/repos/LinkFarore/ST-PC-Recomp/releases/latest`
(`GAME_REPO` in `runtime/include/game_names.h`); if the repository gets another name, change it
there before building.

## Every release

1. Set the version in `VERSION` (e.g. `0.9.1`) and add its notes at the top of
   `CHANGELOG.md`.
2. Build both revisions and check them:
   ```
   ./build.sh <zeldaret/st root> && python3 tools/harness/st_playthrough.py
   ./build.sh <Rev 1 root>                                    # (config/usa1 from tools/rev1/config-usa1)
   ST_PORT=build/native-rev1/st-native-rev1 ST_ROM=<Rev 1 .nds> python3 tools/harness/st_playthrough.py
   ST_ROM=<Rev 0 .nds> ./build_win.sh <zeldaret/st root> <unicorn include> <unicorn.dll dir> <SDL2 mingw dir>
   ST_ROM=<Rev 1 .nds> ./build_win.sh <Rev 1 root> <unicorn include> <unicorn.dll dir> <SDL2 mingw dir>
   ST_PORT=<wine wrapper> python3 tools/harness/st_playthrough.py
   ```
   and run the Windows exe's self-test (`st-native.exe --selftest`) under Wine or Windows, with a
   Rev 0 and a Rev 1 dump.
3. `tools/package_release.sh` writes `dist/release/Spirit-Tracks-PC-v<version>-windows-x64.zip`.
   The name must end in `-windows-x64.zip`: the updater looks for that.
4. GitHub > Releases > **Draft a new release**: tag `v<version>` (the updater compares the
   tag with its own version), title `v<version>`, the CHANGELOG section as the notes, attach
   the zip, **Publish**.
5. Players get it from the Releases page or through Settings > Game > Updates.
