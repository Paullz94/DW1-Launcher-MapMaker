"""Align first-run instructions with the paired, portable layout."""


def update(root, editor_digest):
    maker = root / "Map Maker"
    (maker / "application-version.tsv").write_text(f"1.0.11.0\tDW1MapMaker.exe\t{editor_digest}")
    start = root / "00 - START HIER.txt"
    text = start.read_text(encoding="utf-8").replace("V1.0 |", "V1.0 paired test |")
    text = text.replace("To edit or export a map, open Map Maker\\DW1MapMaker.exe separately.",
                        "Click Map Editor in the Launcher, or open Map Maker\\DW1MapMaker.exe directly.")
    text = text.split("This package pairs")[0] + """
Open Game files in Map Maker to select your own US disc or extracted folder.
The Launcher and Map Maker may each ask for the game location.
This test build changes the editor interface and Launcher button. In-game
export and play still require verification on Windows with a supported disc.
For the Microsoft Visual C++ x64 prerequisite see Map Maker\\README.txt.
"""
    start.write_text(text, encoding="utf-8")
    readme = root / "README.txt"
    text = readme.read_text(encoding="utf-8").replace("Standalone Windows", "Paired Windows")
    text = text.replace("No Map Maker or Model Viewer\n   is included.", "Map Maker is included.")
    text = text.replace("Map Editor is unavailable in this standalone edition.", "Click Map Editor to open Map Maker.")
    readme.write_text(text, encoding="utf-8")
    readme = maker / "README.txt"
    text = readme.read_text(encoding="utf-8")
    text = text[:text.index("1. EXTRACT")] + """1. EXTRACT AND OPEN
Extract the entire ZIP into a short writable folder. Open DW1 Launcher.exe
and click Map Editor, or run Map Maker\\DW1MapMaker.exe directly.
Keep all supporting folders in place. There is no installer.

""" + text[text.index("2. CONNECT"):]
    text = text[:text.index("To add one of")] + "Use Add assets for your own artwork. " + text[text.index("Match the camera"):]
    text = text.replace("before running Setup. Setup does not download or install this prerequisite.", "before opening Map Maker.")
    readme.write_text(text, encoding="utf-8")
