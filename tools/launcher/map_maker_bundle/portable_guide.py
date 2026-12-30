"""Align the included Test 2 instructions with the portable paired build."""

CONFIGURATION = ("Choose **Exterior**, **M (640 × 512)**, **Plain** with the default colour "
                 "and **Amida Forest · Angled view** for a launcher mod.")
PORTABLE = """Extract the entire ZIP into a writable folder and run **DW1 Launcher.exe**.
Select your own supported US CUE, keep the BIN files beside it and choose **Prepare game**.
Press **Ctrl+M** to open Map Maker. From the map library, **Alt+G** opens Game files.
First preparation can take several minutes. Keep your original game files available."""
LINKS = """Save the custom map with an exit to an original map in the same project.
Use the destination arrow to open the original map. Add a free return warp and save.
Back on the custom map, select the matching arrival and choose **Link**.
Check for **Paired · both directions** and test the route before sharing."""
INSTALL = """Choose **File → Export → Playable mod for Launcher…** and let the editor check the project.
Open **DW1 Launcher.exe** in the extracted folder. Use **Ctrl+I** to install the playable
package, enable it in a custom profile and enter through the connected original map."""


def install_guide(root):
    folder = root / "Map Maker" / "_internal" / "User Guide"

    def edit(filename, start, end, replacement):
        path = folder / (filename + ".md")
        text = path.read_text(encoding="utf-8")
        first = text.index(start)
        last = text.index(end, first + len(start)) if end else len(text)
        path.write_text(text[:first] + replacement.rstrip() + "\n\n" + text[last:], encoding="utf-8")

    edit("README", "Keep the complete", "You must supply", PORTABLE)
    edit("README", "An editable", None, """Keep a backup of your editable project. Use **File → Open or import…** to
open an editable .dw1mod in Map Maker. For a playable package, use the
[launcher export steps](SAVING_AND_SHARING.md).""")
    edit("QUICK_START", "1. Run Setup", "The managed", PORTABLE + """

In a narrow window, **Scene and assets** sits above **Inspector**.
Use **Ctrl+1** and **Ctrl+2** to toggle them. To restore the layout, choose
**Panels → Reset layout** or press **Ctrl+K** and search for “reset layout”.

Press **Ctrl+N** to create a map. Pick a project folder and a map name.
""" + CONFIGURATION + """
Finish the wizard and save with **Ctrl+S**. To try other designs, check
the summary before creation for the available export options.""")
    edit("FIRST_MAP", "For a first playable test", "New map asks", CONFIGURATION + """

Use the following exercise to practise editing and **Play** inside Map Maker.
Other ground styles and your own images are available for authoring.
The wizard and exporter check which settings the launcher supports.""")
    edit("FIRST_MAP", "8. To play without", "## Ground, camera", """## Playing through the launcher

""" + LINKS + "\n\n" + INSTALL + """

An editor preview does not qualify every biome, object or event for release.
See [Saving and Sharing](SAVING_AND_SHARING.md).""")
    edit("SAVING_AND_SHARING", "Long project lists", "The editor checks", """When creating a project, Map Maker uses the available folder name. If
Brook Path already exists, a second import creates Brook Path (2). The map
inside keeps its chosen name. Existing projects keep their names and IDs.
When the project and folder names differ, **Add to** shows both.
Hover over a destination to see its folder path.""")
    edit("SAVING_AND_SHARING", "1. Save all maps.", "### Editable and diagnostic",
         CONFIGURATION + "\n\n" + LINKS + "\n\n" + INSTALL + """

**File → Share editable project…** creates a local .dw1mod for Map Maker.
The launcher accepts only the playable export. Both formats use the same
extension. Keep the two packages in separate folders or use distinct names.""")
    edit("LIMITATIONS", "Windows testing covers", "Public distribution", CONFIGURATION + """

A verified route connects an original map to a new map and back.
Check each project's export feedback. **Play** in the editor can test
additional configurations. A new combination of characters can take longer
to prepare. Test progress is temporary. Keep independent project backups.""")
    edit("RELEASE_NOTES", "The separate **DW1Extended", "Export checks cover",
         "Use **DW1 Launcher.exe** from the extracted folder.\n" + CONFIGURATION)
    edit("ALPHA_0_1_QUICK_START", "Open **DW1MapMaker.exe**", "The portable application", PORTABLE)
    edit("ALPHA_0_1_QUICK_START", "The **Solo boss** checkbox", "Enemy alternatives/group battles",
         """Open **Statistics and drops… → Statistics → Run from battle** for a custom
Enemy or Boss. **Allowed** lets the player run. **Blocked** prevents escape
without changing which Digimon can appear.

**Solo boss** blocks escape and keeps other Digimon off the encounter map.
Its entry chances and hours still apply. After switching Solo boss off, check
**Run from battle** before saving.

For older maps, select the encounter in **Scene**. If Play asks for updated
spawn rules, choose **Use spawn settings** or **Update spawn rules** in the
properties panel. Review **Spawn rules**, save the map and try **Play** again.""")
    edit("ALPHA_0_1_QUICK_START", "For a checked playable pack", "Some event repeat",
         CONFIGURATION + "\n\n" + LINKS + "\n\n" + INSTALL)
    edit("TROUBLESHOOTING", "- **Missing game data", "- **Import fails",
         "- **Missing game data** — On the map library screen press **Alt+G** to select your "
         "supported US CUE. Keep the matching BIN files beside it. Leave validation enabled.")
