# Studio R63 preview

[Build the preview from Test 2](../../tools/launcher/map_maker_bundle/README.md) · [R61 test report](R61-Testverslag.md) · [R57](R57-Testverslag.md) · [R54](R54-Testverslag.md) · [R52](R52-Testverslag.md)

R63 reads two asset files at a time on Windows and keeps both full source checks. It falls back to sequential reads if the workers cannot start. The public Windows download remains Test 2.

All 27 Windows interaction scenarios passed under Wine (295 checks). In two runs of 25 custom map openings each, the median was 8.42 seconds in R61 and 8.58 seconds in R63. These runs did not establish a speedup for opening a complete map. The remaining R63 regression tests and native Windows verification are still pending.

---

# Studio R50

The [Dutch test report](R50-Testverslag.md) covers comparing repeated original script entries, the private disc check and long editing sessions. To inspect a repeated script, select the second NPC in Native Forest · Upper path (map 3), expand **Conversation** and choose **Compare entries…**. In Grey Lord’s Mansion (53) and Beetle Land (106), choose **81 · Interact** under **Tile Events**. Switching entries changes only the read-only view.

The private R50 Windows ZIP SHA-256 is `19deb5f70d9ae44d7bb7848b91732eb3b39819a32120e309fab41c5a90f18c29`.

---

# Studio R47

The [Dutch test report](R47-Testverslag.md) covers linking and unlinking a custom map from an original map, switching between maps and running Play. To connect two free warps, save both maps in the same project, choose the destination and its free warp, then click **Link**. **Show on map** focuses the selected warp. The editor releases temporary Tools menu entries and discarded scene rows when you change maps. See the [build and test instructions](../../tools/launcher/map_maker_bundle/README.md).

The private R47 Windows ZIP SHA-256 is `a78309b16a086d7460df1ab1d0803fc1dced1de0a799e92877bc8c42610959fc`.

---

# Studio R42

The [Dutch test report](R42-Testverslag.md) covers the encounter editor and a private Boss map. For a custom Enemy or Boss, open **Statistics and drops… → Statistics → Run from battle**. Solo boss always blocks escape. During Play preparation, click **Cancel test** below the map or press **Alt+C**. See the [build and test instructions](../../tools/launcher/map_maker_bundle/README.md).

The private R42 Windows ZIP SHA-256 is `8ae051266b3e64313e9a94eb0a28e1563ab2044a0d0b8ecc90c6ed56fa9fd655`.

---

# Studio R40

The [Dutch test report](R40-Testverslag.md) covers Play feedback, a private encounter test and a longer navigation run. The [build instructions](../../tools/launcher/map_maker_bundle/README.md) include a new progress and cancellation check.

The private R40 Windows ZIP SHA-256 is `9d322963a42010d8513a3e8f84b2a6f13dc23088e67c66282cc287b5d2ab6673`.

---

# Studio R39

The [Dutch test report](R39-Testverslag.md) covers the compact editor, panel shortcuts and layout restoration on original and custom maps. See the [build and test instructions](../../tools/launcher/map_maker_bundle/README.md) for the private keyboard check.

The private R39 Windows ZIP SHA-256 is `82dd607576b9d0f5b71346e100f4013ab8554ca4b3ee0affe439da61d53e63a2`.

---

# Studio R38

The [Dutch test report](R38-Testverslag.md) covers the R37 launcher export fix for friendly NPCs and the R38 check for deferred shutdown after layout restoration. For existing installed maps, export and install a new revision and check which revision is active in your profile. See the [build and test instructions](../../tools/launcher/map_maker_bundle/README.md).

The private R38 Windows ZIP SHA-256 is `84e02bdf641a4a7a565eb7bdcb320999acf4bd1bb8cb30499fd6012fae4448c2`.

---

# Studio R36

The [Dutch test report](R36-Testverslag.md) covers the restored friendly NPC, a repeat conversation across a return trip and the checks for all 180 model IDs. The [build instructions](../../tools/launcher/map_maker_bundle/README.md) include a private Play log check. The model adjustment applies to isolated editor tests. Launcher exports are unchanged.

The private R36 Windows ZIP SHA-256 is `5ac8b79a9f928f5ceebb16c30153c3eb08b87eab911580de32d3c93d41e0269a`.

---

# Studio R35

The [Dutch test report](R35-Testverslag.md) covers the restored loading title for an event map and a discrepancy between the NPC variant in the map and its entry script. See the [build instructions](../../tools/launcher/map_maker_bundle/README.md) for private session checks.

The private R35 Windows ZIP SHA-256 is `cfa39c2f490c5fe5eb5b69c2e8af436a822db8839cc778e17ac18fdba3ad9683`.

---

# Studio R34

The [Dutch test report](R34-Testverslag.md) covers NPC conversations, progress flags and private checks. See the [build instructions](../../tools/launcher/map_maker_bundle/README.md) to reproduce them.

The Conversation panel now identifies the first character the game cannot display and suggests a replacement when possible. It keeps the original text and cursor position. The page count, preview and warnings use the existing game text layout. Blueprint events keep their original editing workflow.

The private R34 Windows ZIP SHA-256 is `cdc921c2a840ff101fa46ab691df27b45b8f924873e563fbbb57ef4c541b38b4`.

---

# Studio R33

The [Dutch test report](R33-Testverslag.md) covers item schedules at five in-game times and recovery after a disk space failure. The [build instructions](../../tools/launcher/map_maker_bundle/README.md) include the additional script and inspector tests.

The item inspector updates the remaining probability as you type. Disabled points, zero chances and overnight schedules have distinct explanations. Play reports insufficient disk space before starting a new build when the only existing map build belongs to a different package and the required reserve is already unavailable. The compiler retains its normal publication checks.

The private R33 Windows ZIP SHA-256 is `98a905cad500797bd23ece0938ff652824a5ab88888e8c41d6baa0137adc9db5`.

---

# Studio R31

The [Dutch test report](R31-Testverslag.md) covers the project import fix, title rendering, test coverage and outstanding limitations. Follow the [build instructions](../../tools/launcher/map_maker_bundle/README.md) to create the paired preview.

Play now requests the existing title renderer when testing expansion rooms with the supported US disc. Earlier portable builds could show the underlying original location during a transition into a custom map. Project names, saves and launcher profiles are unchanged. The first Play after updating can take several minutes.

The private R31 Windows ZIP SHA-256 is `8601ed3ae6991f334f1ec78fd1007dfe49c676ff02a6978f460a377420ff5a8d`.

---

# Studio R30

See the [Dutch test report](R30-Testverslag.md) and [build instructions](../../tools/launcher/map_maker_bundle/README.md).

R29 fixes new project names during single-map import. Two projects created from the same package now have separate names in the library and exported metadata. Existing projects keep their identities. The destination picker shows both folder and project names when they differ.

R30 updates the start document and eight help pages for the portable build and the supported launcher export route. Its executables match R29 byte for byte. The R30 Windows ZIP SHA-256 is `08aba1edf8540a5f9d2bfbf35996242837e0e5bb9065edcbf831ce1cbb4de95f`.

---

# Studio R28

The editor now checks whether a launcher rebuild invalidated its previous test build. With verified ownership, the same engine installation and a complete inventory, it preserves the old build before preparing a new one. The first run can take several minutes. The test session's temporary memory card and its backup can be recreated. The preserved build is separate from those saves.

Recent maps stay in place during preview loading. The enemy inspector explains how to unlock statistics and drops. Visual Composer reports unreadable map metadata when choosing where to save. On Wine the path support is active during exit checks as well as export.

The [Dutch private test summary](R28-Testverslag.md) covers 27 packaged scenarios and 292 checks across R16 through R28, including creation, camera changes, foreground editing and map removal. Windows binaries ran under Wine. The final package also passed four private disc checks, including byte-identical compilation of all 241 original maps without edits. The complete package does not include user game data, saves, screenshots of original maps or personal projects.

Use the [build and verification instructions](../../tools/launcher/map_maker_bundle/README.md) with the public Test 2 archive. The R28 Windows ZIP SHA-256 is `3193a5e45e878b8ee71892d056da614bb8c0a6e943cb05800c7d6473054c14c1`.

---

# Studio R15

Use the [build instructions](../../tools/launcher/map_maker_bundle/README.md) to create the paired preview. The public Test 2 download remains unchanged.

## Editing and testing maps

The original asset comparison now updates grouped property rows correctly. In the warp inspector, choosing a destination enables the arrow to open the other map. Escape cancels a typed destination. The inspector explains whether to save, add a free warp on the destination map, link, or unlink. Linking updates both maps. The new-map wizard checks the selected recipe and compiler identity against the reviewed capabilities. The export window explains the supported configuration and how to return to the editor for disc import.

The Windows Test 2 editor bundled an older runtime validator than its launcher. The build now uses the matching modules from the same pinned distribution and checks both source fingerprints. The suite validates all runtime files and rejects invalid patch metadata. No runtime manifest or playable map approval is changed.

The Windows navigation and dialogue checks now use the visible inspector controls. They exercise linked and inactive transitions, undo and redo, save and reopen, switching between original and custom maps, extension editing, and access to read-only graphs. The test for double-clicking a warp sends Qt mouse events so the frozen executable needs no separate test library.

See [the workflow and test commands](../../tools/launcher/map_maker_bundle/README.md#testing-the-map-workflow). The Windows ZIP SHA-256 is `dcaf05ff6828a550353dcc1eaba622eacde31ceb952006acad3dc54c72f4649a`.

## R15 verification

The Windows package passed the 4 path checks, 7 package checks, 3 launcher checks and 14 Qt checks at each of four scale factors. The 3 private tests loaded all 241 resolved maps through VanillaWorkspace, checked that the available time-of-day images had positive dimensions, exercised keyboard navigation and verified read-only dialogue. Both imported game directories retained the same 818 files with identical bytes.

Windows integration tests ran under Wine 10. The navigation, dialogue, original map, custom map and panel persistence suites passed 57 checks in R13. The R14 editor changed the single map export window size. The only module changed between R14 and R15 in the editor archive was the Wine test session handler. A separate export from the real editor produced a single map and a playable package. The launcher installed the latter unchanged, kept the test profile active after restart, compiled 387 build steps and entered File City with one mod enabled.

A copied runtime directory retained absolute CMake paths. Rerunning from the original location resolved that test failure. A later change to the launcher's generated code invalidated the previous editor workspace. The test preserved the old temporary workspace separately and prepared a new one. The build does not automatically remove or rewrite an existing workspace. Native Windows and audio still need a separate check.

On the disposable profile, starting a game without a memory card allowed two complete round trips from the original Native Forest map 0 to a new plain room 256. The return destination was an existing entrance on map 0, separate from the newly placed trigger. The R15 editor loaded a separate Forest test map from Play, placed the character and returned to the editor on exit. A second launch loaded the same checkpoint in about 53 seconds including file checks. First-time setup took over 15 minutes on this host. The game intro showed a brief visual defect near the top edge.

The R15 standalone weather preview suite passed six checks in a single editor process in about 170 seconds. It covered snow, grid and actor retention, undo and redo, save and reopen and restoring the original weatherless output. An earlier concurrent test exceeded its deadline. One subsequent attempt exited without producing a report. Weather rendering in the game remains unverified.

## Connected library and first use

The launcher passes the validated disc through the normal editor import flow on first use. Both existing folder preferences and imported discs take priority. After connecting the disc, the home screen shows a local map preview. A project shortcut guide fills the second preview area until a custom preview is available. The map browser distinguishes loading from missing files. Ctrl+F selects the query, Down focuses results, Enter opens the selection and Escape clears the text. If a filter removes the current selection the first matching map is selected.

## Runtime repair

The Test 2 runtime manifest expects 6,812 files. Its ZIP contains 6,257 of those files and lacks 555 CPython library modules. The builder restores the exact files from the official Windows embeddable distribution before packaging. The original component identity and launch-time checks remain unchanged. The new [asset audit](Asset-audit.txt) also checks the runtime files inside the completed ZIP.

## R11 verification history

The R11 package passed 4 path tests, 3 launcher checks, 3 package checks and 13 Qt checks at each of four scale factors. The two private checks in verify_disc.py passed using a supported US filesystem and an isolated project folder. They cover 241 original maps, filtering, empty results, opening the current result, following a warp from map 0 to map 1 and viewing read-only dialogue on map 88.

The Windows executables were exercised under Wine. In the initial R9 diagnostics, the built-in original map, custom map, panel restoration and weather suites passed 42 checks. At that point the old navigation and dialogue diagnostics failed. One reads a missing open_target attribute and the other expects the Conversation control to open a graph. The R11 tests exercise the visible destination and conversation controls. They do not establish coverage of all routes or advanced graph editing. Some setup and model diagnostics are Windows-specific. During first setup on this host the launcher spends several minutes compiling local files.

No private game files, screenshots of retail maps, private test outputs or local paths are included. Native Windows, extended gameplay and independent beginner usability remain unverified.

## End-to-end test under Wine

After restoring the matching Python files to a disposable copy of R9, Prepare game completed all 429 compilation steps. R11 recognized the prepared installation. The local Wine 10 prefix requires the native Windows UCRT for executable paths that use crealf. The initial attempt to start Vanilla without the pythonw.exe override terminated in Wine. With native UCRT selected for the local Wine test, the R11 launcher reached the intro, title screen and main menu. Exiting returned to Vanilla with mods off. Audio was unavailable. No Wine settings are shipped.

R10 opened File City from the search results. R11 retained it in Recent maps. On the R11 test machine, Ctrl+N created a disposable exterior room using the Forest preset. We dragged the start marker, saved with Ctrl+S, closed the editor, opened it again via Ctrl+M and loaded the project from Recent maps. The marker remained at the new location. The project preview replaced the shortcut guide. Both extracted filesystems contained the same 818 files with identical bytes. The two original input files were unchanged.

---

# Studio R9 review

Based on public Test 2 at 1872e9f. See the [build instructions and controls](../../tools/launcher/map_maker_bundle/README.md). The published GitHub release is unchanged.

![Launcher and a test mod in Vanilla](Launcher.png)

![Map Maker without connected game files](Map-Maker.png)

![Search for a command](Commands.png)

![Creating an item](Custom-items.png)

![Game file setup](Game-files.png)

## Asset provenance

The [file audit](Asset-audit.txt) compared the Windows ZIP with Test 2. All 19 existing image files match the original bytes. The two sets of six new button surfaces match the external Forest theme. The software adds no newly rendered game assets. Test 2 artwork has not been independently cleared for redistribution.

## Typing and keyboard focus

Tab now reaches Find in the toolbar and skips the empty recent list placeholder. The project name, item list, search and item name expose distinct accessible names. Creating or duplicating an item selects its name. Ctrl+F focuses item search and Ctrl+Enter applies changes. Ctrl+S writes the project. The editor returns to the relevant field for empty names and descriptions and invalid whole-number prices.

The previous active Delete label had a 2.56 to 1 contrast ratio against its Forest surface. It now measures 7.00 to 1 in the normal state. The Qt suite checks five controls in normal, hover, focus, pressed and disabled states. It compares the effective label color with the rendered surface. The launcher checks the configured ink against the six styles’ Forest image samples in those five states. The threshold is 4.5 to 1. These checks cover button text, not every pixel or the contrast of control boundaries.

![Keyboard focus on Map Maker](Launcher-focus.png)

![Item name validation](Item-error.png)

## Earlier interface tests

The four launcher path checks and three package checks passed. Thirteen Qt tests passed at each of four scale factors (100%, 125%, 150% and 200%) on Linux using Python 3.12 and PySide6 6.9.3. Checks include the two setup routes, four home window sizes, synthetic local preview layout, live menu availability, legacy search terms and switching between Original and Custom maps. The item test applies a name change, checks undo and redo, saves, opens the file in another window and compares the name. The suite records unhandled Qt callback exceptions.

The [navigation test](Navigation.json) switched between 14 workspaces 840 times and opened 840 searches. Each of the 60 rounds ended with 257 Qt widgets and 4 pages on the stack. Resident memory changed by +2.27 MiB between the first and last samples. These measurements cover repeated interactions in an offscreen Linux session. They cannot establish memory use during hours of live map editing.

The Windows executables ran under Wine 10 using native UCRT in the test prefix. Ctrl+M opened Map Maker. The Game files link led straight to Custom items. A search for “warps” found Map connections. Attempting to switch with a new item opened the unsaved-changes warning. Keep editing retained the item. Discard changes opened the requested workspace. In R9, Tab and Enter opened Map Maker from the launcher. Ctrl+Enter applied the test item and Ctrl+S saved a local JSON project. A later update to the HP field was verified in the file. The item was never played in the game. During development a synthetic mod was installed, toggled, filtered and retained across restarts. Vanilla prevented activation. Local test data is absent from the ZIP.

![Leaving an unsaved project](Unsaved.png)

The original map library previously showed “Loading maps…” after a missing-file error and printed a long local path. It now shows a recovery link, with the original diagnostic available on hover. The custom library uses its own empty state. Switching pages clears the recovery link.

![Original library without disc files](Original-maps.png)

![Empty custom library](Custom-maps.png)

At the launcher's minimum size of 920 × 680 the Windows Tk test scanned 40 deliberately unreadable packages in a disposable library. Selection and scrolling followed the last record after refresh. A search reduced 40 rows to one. Enter focused the result. Escape restored all rows while keeping that selection. A search without results hid the unused details pane. Linux used error rows in memory to test the same presentation.

![Filter without results](Filter.png)

See the [Windows event field report](Event-tests.json) for all 66 node kinds and 10 templates. Separate tests exercised [event interactions](Events.json), a [201-node graph](Performance.json) and a [branched graph with 181 nodes and 240 wires](Graph.json). Rendering times are local measurements under concurrent load.

## Earlier review limits

See the [Dutch practical test](Praktijktest.md) for tasks and review criteria.

The earlier interface review used no retail game files. A complete 9/10 assessment still needs native Windows display scaling, long sessions and first-time user testing. The screenshots use the fonts available in the Wine test environment.

The earlier interface ZIP SHA-256 was `dff4644c87c31516c9a2cb546a0288c4a5c19aa58ee701aa495de2936b8addf9`.
