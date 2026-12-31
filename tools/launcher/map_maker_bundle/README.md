# Studio R61 preview

The public Test 2 archive supplies the editor, runtime and launcher. This patch updates the interface, workflow and runtime integration and keeps the original map, profile and game data formats. No game files are bundled. Do not copy these files into an existing installation.

## Build and verification

Use Python 3.12 in a virtual environment. Download [Windows Test 2](https://github.com/Paullz94/DW1-Launcher-MapMaker/releases/download/v1.0-test.2/DW1-Paired-Test-2.zip) and run the following from the repository root. Choose a new output directory. The builder checks the published input SHA-256 before extraction and recalculates the paired editor identity after the editor changes. Only run verification on a trusted build because the tests import its modules.

```powershell
python -m pip install -r tools/launcher/map_maker_bundle/requirements.txt
python -m unittest discover -s tests/launcher -v
python tools/launcher/map_maker_bundle/upgrade.py DW1-Paired-Test-2.zip ../DW1-Island
python -I tools/launcher/map_maker_bundle/verify_package.py "../DW1-Island/Map Maker/DW1MapMaker.exe" -v
python tools/launcher/map_maker_bundle/verify_recovery.py "../DW1-Island/Map Maker/DW1MapMaker.exe" -v
python tools/launcher/map_maker_bundle/verify_preparation.py "../DW1-Island/Map Maker/DW1MapMaker.exe" -v
python tools/launcher/map_maker_bundle/verify_lifetimes.py "../DW1-Island/Map Maker/DW1MapMaker.exe" -v
python tools/launcher/map_maker_bundle/verify_autosave.py "../DW1-Island/Map Maker/DW1MapMaker.exe"
python tools/launcher/map_maker_bundle/verify_items.py "../DW1-Island/Map Maker/DW1MapMaker.exe" -v
python -I -B tools/launcher/map_maker_bundle/verify_launcher.py ../DW1-Island -v
python tools/launcher/map_maker_bundle/verify_ui.py "../DW1-Island/Map Maker/DW1MapMaker.exe" -v
python tools/launcher/map_maker_bundle/verify_navigation.py "../DW1-Island/Map Maker/DW1MapMaker.exe" navigation.json --cycles 60
& "../DW1-Island/Map Maker/DW1MapMaker.exe" --interaction-smoke event-fields --report "$PWD/event-fields.json"
```

## Map layers and catalog refresh

Open a map and press **Ctrl+K**. Search for **layers npcs** to toggle the NPC overlay. On a custom map with foreground art, search for **foreground artwork**. Hidden or disabled actions stay out of search. The command triggers the existing menu action and checks that it is still available when the search closes.

R59 defers automatic saves while a popup is active or original map item, property or colour edits are pending. It retries in ten seconds. The five settings and timer tests in `verify_autosave.py` use temporary homes. Settings over 4 KiB remain invalid. An explicit Save in the Autosave dialog can replace an unchanged, damaged regular file up to 1 MiB. Keep larger files for inspection and move them aside before reopening the dialog. These limits apply only to `autosave.json`.

The two private autosave tests below use the interaction fixtures on temporary projects, with a shortened timer and a separate check for each map type. The original map test simulates three pending inspector states. The menu search check in `verify_lifetimes.py` replaces actions while a search is open and checks the chosen command before acceptance.

Run `verify_panels.py` with the editor and an imported US filesystem to test the shortcuts and layout. Run `verify_lifetimes.py` with the pinned PySide version to check the Tools menu and the scene and asset trees. Four tests release 50 temporary objects each. The fifth opens ten temporary layer menus, exercises the wizard’s actual click handler, triggers the same action through search, checks its enabled state and verifies disposal at close. The offscreen Qt plugin may report that keyboard grabbing is unavailable.

The catalog now lists MAP and TFS files in one traversal per refresh. The index exists only during that call. The private disc suite compares the result with the original Test 2 catalog, tests file removal and replacement in a disposable library, and injects a directory read error to exercise the original fallback.

### Scenery library

R61 writes the expected 56-entry PNG palette for scenery finishes and lifts. The Freezeland heater and its four colour treatments have new versioned profiles for the bundled renderer. Their original disc source, size, depth contact and ground footprint are preserved. Existing IDs and fingerprints remain available for saved references. Regeneration of an older image still requires an exact match to its original fingerprint. The patch does not migrate or replace images in existing projects.

### Object previews and long sessions

R54 uses the imported texture data to draw static object reference layers. The editor reads visible rows, creates a separate lookup table for each palette used during that render and composites in draw order. The map compiler is unchanged. The two preview tests in `verify_package.py` cover clipping, visibility, invalid references, palette formats and blending. Pass `--all-layers` to the private `verify_disc.py` command below for a slower check of every available palette and both frame choices on all original maps. The default compares four maps. Each check requires identical pixels in both layers and identical object counts.

The sixth lifetime test checks the style refresh. After ten map closures, the editor can clear Qt's retained style data while the map library is idle. If a map is open, still loading or being removed, a menu or modal dialog is active, or the window is closing, the editor defers the refresh until another closure. The test checks the current row, scroll position, focus, palette, font and rendered view.

### Navigation stress

For a longer test with a private disc library, use the Windows interaction scenario `navigation-stress`. Inspect the samples for retained pages and memory growth separately. Run the scenario through `verify_interactions.py` for the additional memory check. Across openings 10 through 50, it checks that the range of private bytes stays within 64 MiB. If all private readings are zero, as on some Wine versions, it checks the resident set instead and identifies that measurement. Missing readings and partially unavailable private readings fail the check. This short run cannot establish a full-day memory bound.

The published Test 2 archive omits 555 standard library files listed in its RuntimeKit manifest. The build downloads the [official CPython 3.14.10 Windows x64 embeddable distribution](https://www.python.org/ftp/python/3.14.10/python-3.14.10-embed-amd64.zip). To build offline, pass the path to this ZIP as the third argument to upgrade.py. The builder checks the archive SHA-256, each missing file and the complete 6,812-file runtime inventory. The original manifest, Python license and launcher's verification remain intact.

For a separate private test, run `python tools/launcher/map_maker_bundle/verify_disc.py "../DW1-Island/Map Maker/DW1MapMaker.exe" "<path to the imported US filesystem>" -v`. The test uses a disposable editor home. It opens each of the 241 original maps in a temporary workspace. It checks the original map list, search and keyboard selection, opens map 0, verifies its warp endpoint and checks for blocked saves and stale files. It also checks the destination list width, follows its fourth warp to map 1 and checks read-only conversation text on map 88.

For the private building test, run `python tools/launcher/map_maker_bundle/verify_building.py "<editor exe>" "<imported US filesystem>" "<path to rooms/id/room.json>"`. Use a small, trusted exterior test project with a single editable ground floor, a central spawn surrounded by clear space, no services and a spare room slot. The test copies the rooms and original map edits to a temporary workspace. It uses a locally verified fixed-view PNG as a stand-in for the building. It tests cancellation, automatic save deferral, placement, resizing, history, save, reopen, service collision compilation, two imports into the same project and removal. It never starts the game.

Pass `--scenery` to the same building test to select all five heater entries from the library, place them, check their depth and footprints, undo and redo a placement and verify the assets and instances on reopening. The test also checks all five source files, the registry and placements after exporting and importing an editable map. This requires a room with clear ground visible between X = −550 and X = 1450, at Z = spawn Z − 600. Use an isolated copy of a trusted test project.

Run `python tools/launcher/map_maker_bundle/verify_scenery.py "<editor exe>" "<imported US filesystem>"` with the matching Windows image libraries to test the first and repeated preview of each available source object. The stored checks include PNG bytes. Other platforms may use different compression or palette ordering, even with the same Pillow version. Do not update the recorded fingerprints to accommodate a different encoder. Add `--import-room "<room.json>"` to import all entries into one temporary copy of a trusted test room with a visual.json file. This can take several minutes because each import refreshes the project library.

For a private two-way warp check, prepare a project with one original map and one custom room, each with a single free warp and a valid arrival. Run `python tools/launcher/map_maker_bundle/verify_warp_pair.py "../DW1-Island/Map Maker/DW1MapMaker.exe" "<imported US filesystem>" "<folder containing .dw1project>"`. The test uses a temporary copy. It compares both directions and checks that stale link and unlink requests leave the files unchanged.

The launcher test needs Tk and a desktop. It runs with a temporary user folder. Windows tests scan 40 deliberately unreadable packages. Other hosts supply the same error rows in memory because the Windows build validates a platform-specific ZIP example.

The older build.py path requires the private December 15 archive. Use upgrade.py for the public distribution. Output ZIP timestamps may vary.

## Play status

The top timer counts the whole preparation. For longer steps, the lower line shows the time spent on that step and when the last message arrived. A message can be a status update without a new file count. “Last reported” keeps the last confirmed count for the current build while the compiler reports other information. The count resets on a new build or phase. Open Details for the original messages.

## Private encounter in Play

For one stationary Enemy or Boss on a custom map, compare the saved population to the prepared MAP with the editor’s reader. Use the private MAP in the prepared room folder beside its expansion-room.json. This checks the model, position, facing, current and maximum HP and MP, attributes, Bits, attacks and weights. Escape is handled separately by the battle runtime and needs a live check.

```powershell
python tools/launcher/map_maker_bundle/verify_encounter_map.py $Editor $Filesystem $PopulationJson $PreparedMap
```

For an isolated test, place a single original Enemy on a Plain map and apply the matching Starting settings. Save the map and start Play. Press F3 before contact, turn it off again, then approach the Enemy. Check the dialogue on screen, finish the encounter and keep a private copy of that session’s game.log before the next test. The following example uses model 80 at X −550, Y 0, Z −50 on map 256.

```powershell
python tools/launcher/map_maker_bundle/verify_encounter_session.py $Log --room 256 --model 80 --position -550 0 -50
```

Use `--escape-to 204` for an escape back to map 204, `--defeat` after losing, or `--victory` after winning. For a victory, toggle F3 again before leaving the map to check that only the player and partner remain. The check connects the first battle in the log to the selected model and the observed coordinates. Check reward amounts, dialogue wrapping and the playable destination visually. The log alone cannot verify them.

## Repeated sections in original scripts

On the supported US disc, map 3 has two entries for section 6. Choose NPC 2 under **Scene**, expand **Conversation** and select **Compare entries…**. Maps 53 and 106 each have two entries for section 81. Choose **81 · Interact** under **Tile Events**. The selector shows the step count and its tooltips give the script offsets. On map 106 the two paths lead to the same visible steps. **Return to map** leaves the original selection intact.

The first entry keeps the original lookup. A temporary copy gives the second index record an unused key for inspection only. The reader retains the original target of calls to the shared number. Both graphs are read-only and the editor never publishes the temporary index. If either inspection is incomplete, the normal original view remains available. The comparison makes no claim about which entry the game would execute.

## Private map and script checks

The Test 2 installer references in the included guides have been updated for this portable build. Open **DW1 Launcher.exe** in the extracted folder. For launcher export, start with Exterior, M (640 × 512), Plain with its default colour and Amida Forest · Angled view. Forest remains available for supported editor tests. A playable pack must pass the normal export checks.

Single-map imports into new projects now write the chosen project folder name into staged metadata before publication. Duplicate folder names use the existing allocation rules. Importing into a project leaves its name and identity intact. Where the destination folder and project name differ, the import selector displays both. Existing projects named Imported are never renamed automatically.

Use the commands below for additional local checks. The paths in these examples stand for your own imported US data and a plain .dw1map you created without added items. Keep the fixture and any diagnostic output private. The scripts use temporary projects and write no changes to the game source. The item and project sharing test requires a plain fixture that you have permission to export.

```powershell
$Editor = "../DW1-Island/Map Maker/DW1MapMaker.exe"
$Filesystem = "<imported US filesystem>"
$PlainMap = "<your own plain .dw1map>"
python tools/launcher/map_maker_bundle/verify_exchange.py $Editor $Filesystem --all --plain-map $PlainMap -v
python tools/launcher/map_maker_bundle/verify_dialogue.py $Editor $Filesystem --all -v
python tools/launcher/map_maker_bundle/verify_titles.py $Editor $Filesystem -v
python tools/launcher/map_maker_bundle/verify_panels.py $Editor $Filesystem
python tools/launcher/map_maker_bundle/verify_autosave.py $Editor --filesystem $Filesystem --map original
python tools/launcher/map_maker_bundle/verify_autosave.py $Editor --filesystem $Filesystem --map custom
python tools/launcher/map_maker_bundle/verify_encounters.py $Editor $Filesystem $PlainMap --all -v
python tools/launcher/map_maker_bundle/verify_conversation.py $Editor --root $Filesystem --map $PlainMap -v
```

For the encounter test, use an empty Plain map with room near Player Spawn. The test imports temporary working copies for both roles. The Statistics dialog check covers cancelling, toggling Solo boss, blocking escape, undo, redo and reopening the saved map. For each of Enemy and Boss it checks one profile per original combat model by default. With `--all` it saves and reopens all 370 starting profiles in each role individually. This checks editing and persistence. Play has additional encounter limits.

The panel check opens an editor window on original map 0. Leave the test window active while it exercises the actual shortcuts, search dialog and second-window restore. Run it on a narrow display and again on a wide one.

Without `--all`, the first suite edits a sample of five original maps and the second checks one bounded text box on each applicable map. The full suites compare all 241 original maps after editing and reimport, and check 4,227 map-specific dialogue references covering 2,490 distinct byte ranges. The script tests exercise the underlying reader and writer on isolated copies. They do not enable new editing commands or change the game's data.

## NPC dialogue

Select a friendly NPC with a simple conversation. The Conversation panel shows how many pages the game will use. Hover over the count to see the first three pages. Check warnings about blank pages and wide lines in Play. If a character cannot be encoded, the editor underlines it and gives its line and column. Replace it yourself or press Escape to discard the draft. The 2,000-character limit still applies. Use Blueprint for branching dialogue. Battle interactions have separate controls.

For the private conversation test use an empty Plain map with room for a friendly NPC near Player Spawn. The test saves a two-branch conversation and imports it twice as a single map. It checks that each copy reads and writes its own progress flag. The editable project import must preserve the complete event. To check the runtime separately, speak to the NPC twice and again after leaving and returning to the map.

### Model variants in Play and launcher packages

For the isolated expansion test, the room entry script uses the disc's existing model mapping for friendly NPCs. Some model names occur twice on the disc. Older or imported maps can refer to a different variant from the one selected by the map writer. R36 resolves the model during the test build and keeps the project as authored. The regression test compares the model loading and placement instructions for all 180 IDs in the supported US input. It also checks that leaving the compiler restores the previous context after an exception.

A playable launcher package resolves the same friendly models when the export uses the local game files. Export an older map again and install the new revision. Select a test profile and check the version before pressing Play. A profile can keep an earlier revision enabled. The editor stages a temporary copy of the affected population file and checks the original project for concurrent edits. Editable packages and single maps keep the author's model IDs. Scheduled populations have a separate compiler. Combat encounters still require a matching source.

The layout diagnostic opens a second window from the saved preferences and requests a single close. It checks that the window actually disappears, its tasks finish and its preferences can be read again within the existing deadline. The report field `second_close_deferred` distinguishes a pending close from an immediate one.

## Item schedules and Play storage

The item suite checks every distinct pair of daily start and end hours and all two-item percentage splits, including leftover chances. It traces instructions decoded from the assembled entry script. For a live check, put the day and night points on opposite sides of Player Spawn. Start Play at 06:00, 21:00 and midnight to check a 06–21 day and its overnight complement. Pick up the item and inspect the inventory.

Keep enough space on the test drive for the build and the existing 2 GiB reserve. The early space check applies to a changed package when only its predecessor is published. Uncertain cases and final size checks remain with the compiler. If space runs out, free space outside the managed test folders and retry Play.

## Test map names

The portable US editor requests the bundled title renderer for isolated Play sessions with expansion rooms. The option participates in the build fingerprint and the original compiler checks the disc font and native callbacks. Existing explicit settings and original-only tests retain their current plans. The retail font can display a substitute for missing characters.

For a gameplay check, start an expansion map with a bidirectional link to an original map. Walk through both exits. Verify the destination after the return journey as well as the title during loading. The font tests alone cannot verify the rendered name.

### Verifying a private session

For the Brook Path check use one stationary NPC with an expansion progress branch. Add a second NPC with a single greeting for the second run. After the map loads, press F3 to capture an actor count. F4 cycles through the actors. Check their positions, speak to both characters and use both exits. Close the game and run the following command before starting another test. Replace the map numbers and expected count for your own test. Include the player and partner in the count.

```powershell
$Log = Join-Path $env:LOCALAPPDATA 'DW1Extended Map Maker/test-session/game.log'
python tools/launcher/map_maker_bundle/verify_play_session.py $Log --room 256 --actors 4 --via 0
```

Omit `--via` for a test without a return trip. The script reads the first actor sample, the exit and return destinations and the creation of the map title. Read the actual title and conversation text in the game. Keep logs private.

### Launcher trip with two guides

For the installed test use a new profile and the launcher package. Use the first two friendly NPC positions for the guides. Enter the test room from the original map. Complete the first conversation twice and the second once. Walk back to the original map, re-enter and speak to the first guide once more. Check the visible text at every step. Choose the log for that game session and pass both model IDs as resolved for the room. These example IDs are for the private Brook Path fixture.

```powershell
$Log = Get-ChildItem "$env:LOCALAPPDATA/DW1Extended/logs/game-*.log" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
python tools/launcher/map_maker_bundle/verify_launcher_trip.py $Log.FullName --room 256 --via 0 --models 151 30
```

The check requires both model loads on each arrival, the title registration, the exit destination and paired conversation starts and completions in order. It cannot confirm what appeared on screen or the content of a memory card. Keep these logs private.

### Continue from a custom room

Keep a separate test profile and test memory card. After the trip with both guides, use Sleep and Save and go in the custom room. Close the game and keep that first log as `$SaveLog`. Launch the same profile again and use Continue. Talk to the first guide, leave through the original map and return through the same warp. Finish a conversation with the first guide and then the second. Wait until control returns to the player before closing the game.

```powershell
python tools/launcher/map_maker_bundle/verify_launcher_resume.py $SaveLog.FullName $ContinueLog.FullName --room 256 --via 0 --models 151 30
```

This checks the private two-guide fixture, where the source warp matches the previous warp in the save. The checker compares the slot, map identity, exit, warp, checksum, fingerprint and committed progress revision. It expects two guide models in order, followed by complete conversations and a return trip. Confirm the dialogue and visible titles separately in the game. Keep both logs private.

### Launcher profile changes

A selected profile appears in the library as soon as the settings are saved. Package checks run in the background. If the launcher cannot save the selection, the selector returns to the current profile. If the subsequent check fails, press F5 or choose Refresh before playing or changing enabled mods. Names with literal numbers keep their own menu entries, even if several profiles share a name.

### Launcher trip with one boss

Use a private profile containing only the test mod. Enter the custom room through a two-way warp, return to its original map, enter again and defeat the stationary boss. Confirm the dialogue and the reward in the game. Use the launcher’s assigned room number, the original map ID, the source warp slot and the model ID from that session. For the private Gate Trial test these were 256, 0, 9 and 80. The editable project used 258 before the launcher assigned 256.

```powershell
$Log = Get-ChildItem "$env:LOCALAPPDATA/DW1Extended/logs/game-*.log" | Sort-Object LastWriteTime -Descending | Select-Object -First 1
python tools/launcher/map_maker_bundle/verify_launcher_battle.py $Log.FullName --room 256 --via 0 --warp 9 --model 80
```

This checks both transitions and the enemy contact sequence through victory and restoration of the player’s selection. It expects no other expansion visits before this trip. Keep the log private.

## Private Windows checks

To run the 27 interactive scenarios, choose a new output directory outside the installation and game files. Run one editor at a time. Reports can include local paths and game screenshots. Keep them private.

```powershell
python tools/launcher/map_maker_bundle/verify_interactions.py "../DW1-Island/Map Maker/DW1MapMaker.exe" "../LocalQA" --root "<imported US filesystem>" --cue "<private US cue file>"
```

Append `--only application camera-assets` to limit the run to specific scenarios. The tool checks both the exit code and the JSON result. It stops on timeout or changes to the native Windows source directory. Wine accepts Windows input paths and a host output directory with `--wine wine64`. Under Wine the individual diagnostics check their sources and the runner checks the reported result. The application scenario verifies that the wizard, saved room and reopened document agree even when an installed mod reserves ID 256.

## Play after building a launcher mod

The launcher can regenerate compiler inputs while the game installation stays the same. During a normal Play preparation the editor checks whether its previous build still uses those inputs. If the bootstrap is unchanged but the source fingerprint has changed, it verifies the old build inventory, editor home, both published builds and their private copies. It checks free space, takes the workspace locks and preserves the previous build in a sibling folder named `.previous-play-<fingerprint prefix>` under the runtime directory. The regular compiler then starts with a new workspace. This can take several minutes. The old build remains on disk even if the new build is cancelled.

Existing backups are never overwritten. If a folder for the same fingerprint already exists, close both applications and move that backup to another safe location before retrying. Do not move the active workbench, test session, memory cards or projects. An incomplete build, changed engine, unexpected file, or failed file check needs separate review. The editor does not reuse an obsolete build or alter the launcher's manifest.

## Design and controls

The button surfaces come from [Forest dark by rdbende](https://github.com/rdbende/Forest-ttk-theme/tree/4fdde9530267ffd42443622ce55c5aea2d8c8188/forest-dark), distributed under the [MIT license](island/Forest-LICENSE.txt). Each application includes a copy of the license. The launcher retains the original Test 2 banner. The editor's existing preview loader reads the user's own map data and project files when available. No generated illustrations or new game artwork are bundled.

* In the launcher, Ctrl+M opens Map Maker. You can also tab to Map Maker and press Enter. Ctrl+I installs a mod. Ctrl+P focuses the profile selector, then Down opens the list. Ctrl+N creates a profile. F5 refreshes the library. Ctrl+F searches installed mods. Enter or Down selects a result. Escape clears a search from the search field or the list. Space toggles a selected mod in a custom profile.
* With a map open, use Ctrl+1 for Scene and assets and Ctrl+2 for Inspector. Close both to expand the canvas. Below 910 logical pixels of editor width, the two panels share a vertical column on the right. Drag the divider to adjust their heights. The editor keeps the separate widths for wide windows. Choose Panels → Reset layout to restore the default arrangement, or find “reset layout” with Ctrl+K.
* In Map Maker, click Find on the toolbar or press Ctrl+K. Search for a task or an older tool name such as NPC, exit, Warps, TIM Browser or Room Readiness. In an item or character project, search for “save as” or “open project” to use the current project menu. Use Up and Down to select a result, Enter to run it and Escape to close the search.
* Choose Create custom items in the initial Game files window or on the home screen to try the editor without game files. Select New item and type the name. Ctrl+Enter or Apply Item updates the project in memory. Ctrl+S saves the JSON file. Use Ctrl+F to find an item.
* After the launcher validates a disc, Ctrl+M offers that disc to the editor on first use. A previous disc selection, an existing folder preference or a custom editor home takes priority. The editor runs its normal source validation and stores its own local copy.
* In Original maps, press Ctrl+F to search. Press Down to browse results, Enter to open the selection and Esc to clear your query. On the map library screen, Alt+G opens Game files. Alt+1 and Alt+2 select original and custom maps once available. Keep the .cue and .bin files together. Use a .dw1map to continue editing. Export a supported, connected map as a .dw1mod for the launcher.

## Remaining checks

Test on Windows 10 and 11 at 100%, 125% and 150% scaling. With your own supported US game, open an original map, create a custom room, set collisions, add a return exit and verify save, reopen, export and play. Test both directions of travel and reload the save. Observe a new user completing these tasks without coaching and check comfort over a long editing session.

## Testing the map workflow

With a disposable user profile and the imported US filesystem, run both navigation and vanilla-scripts using the same build. Keep all reports private.

```powershell
$Editor = "../DW1-Island/Map Maker/DW1MapMaker.exe"
& $Editor --interaction-smoke navigation --root $Filesystem --report "$PWD/navigation-private.json"
& $Editor --interaction-smoke vanilla-scripts --root $Filesystem --report "$PWD/scripts-private.json"
```

Set `$Filesystem` to the imported filesystem directory. Check the exit codes, the reported checks, task shutdown, and source integrity. For a live test use the normal disc import, since passing a filesystem alone does not register a disc for Play or package validation.

For the paired compiler use Exterior, M (640 × 512), Plain with the default colour, and Amida Forest angled camera. Save a warp to an original map. Use the arrow to open that map inside the project, place an unlinked warp pointing back, then save. Return through the arrow, choose the free warp under Arrival and click Link. Verify both directions before exporting. Other presets remain available for editing. The unmodified export checks make the final decision about a saved project.

The editor loads two runtime verification modules from the paired release during packaging. Both module fingerprints are pinned. The Wine 10 workaround for long paths uses the final handle's volume-relative and drive-qualified names and rejects inconsistent results. Only the editor test worker uses the alternative parent PID query. These fallbacks stay inactive on Windows.

The private disc check loads every resolved map in a temporary project and inspects the dimensions of each available time-of-day background. It also checks that typing a nonexistent destination disables travel and Escape restores the saved selection.

Under Wine, a new loopback connection can exist before the test game has accepted it. The editor test worker retries an empty ownership result for up to three seconds. Wrong or ambiguous owners are passed directly to the standard rejection logic. No commands are sent before ownership is verified.

## Editing checks in R28

The home screen shows a loading message and the shortcut guide in the preview slots. The recent list stays in place when artwork arrives. The UI test exercises this transition with a delayed task at each scale factor.

For an enemy or boss, select starting settings in the inspector first. The information control then opens statistics and drops. The tooltip and accessible description follow the selected variant. The spawn diagnostic chooses initial settings before exercising the real modal editor, checking undo and redo, moving the group and reopening the project. Timed population rules are still authoring previews under the paired compiler.

A standalone visual project can be inside an expansion room. If the editor finds unreadable owning metadata, Save As now reports which room needs attention and leaves the draft and existing file alone. The Windows Composer diagnostic opens a saved single-cell grid because the packaged application hides the technical resize controls. It checks placement, export, rereading the background, composite import, undo, redo, reopening and refusal of a stale save. The unfrozen diagnostic still exercises the developer grid controls.

The wizard diagnostic uses a selectable low camera and reads the actual source filename in Review. It checks the source digest, normalized pixels including alpha, saved image digest, full-canvas clearance cells, retained view, camera fit and the compiled spawn and collision data. Use Layers > Artwork to show or hide a map layer. The timed UI checks for the foreground and weather allow extra time on Wine. This does not change application timeouts.

The `vanilla-disc` option compares the original CUE and data track against the complete imported filesystem. It also checks read-only dialogue and the life cycle of an inactive extension. The four raw video files use full 2,352-byte sectors. Other files use Form 1 file data. The report lists the matched file counts and records that no disc export ran. The old diagnostic name implied that the editor produced a disc copy, even though its writer is hidden and inactive. Use **Playable mod for Launcher…** for supported exports. The updated runner rejects the old incomplete disc reports.

The private disc checks compile all 241 originals with no edits and require identical bytes. They check every direct destination against the resolved catalog and inspect the map entry and every actor script in read-only mode. On this US disc, map 3 contains duplicate section 6 and maps 53 and 106 contain duplicate section 81. These point to different offsets. Their original interaction views are available, while their ambiguous dialogue projects remain protected against writes.
