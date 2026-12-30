# Studio R7 review

Based on public Test 2 at 1872e9f. See the [build instructions and controls](../../tools/launcher/map_maker_bundle/README.md). The published GitHub release is unchanged.

![Launcher and a test mod in Vanilla](Launcher.png)

![Map Maker without connected game files](Map-Maker.png)

![Search for a command](Commands.png)

![Creating an item](Custom-items.png)

![Game file setup](Game-files.png)

## Asset provenance

The [file audit](Asset-audit.txt) compared the Windows ZIP with Test 2. All 19 existing image files match the original bytes. The two sets of six new button surfaces match the external Forest theme. The software adds no newly rendered game assets. Test 2 artwork has not been independently cleared for redistribution.

## Verification

The four launcher path checks and three package checks passed. Eight Qt tests passed at each of four scale factors (100%, 125%, 150% and 200%) on Linux using Python 3.12 and PySide6 6.9.3. They cover action availability, local preview layout using a synthetic swatch, four home window sizes, command search and navigation through 14 workspaces. The item test edits a name, applies it, checks undo and redo, saves, then opens the file in a fresh window and compares the stored name. The suite records unhandled Qt callback exceptions.

The Windows executables ran under Wine 10 using native UCRT in the test prefix. Ctrl+M opened Map Maker. The home link opened Custom items. Ctrl+K found Save As. After closing the editor and launching it again, “open project” selected the project command ahead of the generic map importer. The saved item appeared in the list and could be selected again. During development a synthetic mod was installed, toggled, filtered and retained across restarts. Vanilla prevented activation. Local test data is absent from the ZIP.

At the launcher's minimum size of 920 × 680 the Windows Tk test scanned 40 deliberately unreadable packages in a disposable library. Selection and scroll position followed the last record after refresh. An unmatched search hid the details and clearing it restored the list. Linux used error rows in memory to test the same presentation.

![Filter without results](Filter.png)

See the [Windows event field report](Event-tests.json) for all 66 node kinds and 10 templates. Separate tests exercised [event interactions](Events.json), a [201-node graph](Performance.json) and a [branched graph with 181 nodes and 240 wires](Graph.json). Rendering times are local measurements under concurrent load.

## Review limits

The UI has verified keyboard routes and working offline tasks. The screenshots also show open space at full screen and a setup dialog that must be closed to reach the offline tools. A complete 9/10 assessment is still pending. Native Windows display scaling, real map editing, export, travel, long sessions and first-time user testing remain open. No retail game files were used.

The reviewed ZIP SHA-256 is `36f84f6da8eec39b21bdd3b8e92aea28b0812e648d5c5f8a9fb92015bdf12f7e`.
