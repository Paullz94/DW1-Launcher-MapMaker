# Studio R6 review

Based on public Test 2 at 1872e9f. See the [build instructions and controls](../../tools/launcher/map_maker_bundle/README.md). The published GitHub release is unchanged.

![Launcher and a test mod in Vanilla](Launcher.png)

![Map Maker without connected game files](Map-Maker.png)

![Search for a command](Commands.png)

![Creating an item](Custom-items.png)

![Game file setup](Game-files.png)

## Asset provenance

The [file audit](Asset-audit.txt) compared the Windows ZIP with Test 2. All 19 existing image files match the original bytes. The two sets of six new button surfaces match the external Forest theme. The software adds no newly rendered game assets. Test 2 artwork has not been independently cleared for redistribution.

## Verification

The four launcher path checks and three package checks passed. The seven Qt tests passed three consecutive times on Linux with Python 3.12 and PySide6 6.9.3. They cover action availability, local preview layout using a synthetic swatch, four home window sizes, command search and navigation through 14 workspaces. The suite records unhandled Qt callback exceptions. An earlier revision intermittently returned stale layout items when event fields were recreated. The event editor now skips that layout traversal.

The Windows executables ran under Wine 10 using native UCRT in the test prefix. Ctrl+M opened Map Maker. Ctrl+K opened the search and led to Custom items. A disposable item was created and the unsaved-changes warning was checked. During development a synthetic mod was installed, toggled, filtered and retained across restarts. Vanilla prevented activation. Local test data is absent from the ZIP.

See the [Windows event field report](Event-tests.json), [event interactions](Events.json) and [branched event graph report](Graph.json). Synthetic tests do not establish gameplay compatibility. Native Windows, real map editing, export, travel, long sessions and first-time user testing remain open.

The reviewed ZIP SHA-256 is `a973134d8e01c1591de347c8b217b71cdd3ff3389ebdee04cb6f8676148d9615`.
