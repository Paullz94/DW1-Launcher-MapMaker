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

## Verification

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

## Review limits

See the [Dutch practical test](Praktijktest.md) for tasks and review criteria.

A complete 9/10 assessment is still pending. Native Windows display scaling, real map editing, export, travel, long sessions and first-time user testing remain open. No retail game files were used. The screenshots use the fonts available in the Wine test environment.

The reviewed ZIP SHA-256 is `dff4644c87c31516c9a2cb546a0288c4a5c19aa58ee701aa495de2936b8addf9`.
