"""Rebuild from the public Windows Test 2 distribution, never in place."""
from pathlib import Path
import sys
import zipfile

from build import HERE, digest
from package_editor import rebuild
from presentation import install
from portable_guide import install_guide
from runtime_files import restore_runtime

TEST2 = "da320ecc648de62c480cf4fd74730ccd90ce53bdbf429303e85e60701dcddd88"


def upgrade(archive, root, python_zip=None):
    if sys.version_info[:2] != (3, 12) or digest(archive) != TEST2:
        raise ValueError("Requires Python 3.12 and the official DW1-Paired-Test-2.zip")
    output = root.with_name(root.name + ".zip")
    if output.exists():
        raise FileExistsError(output)
    root.mkdir()
    with zipfile.ZipFile(archive) as source:
        source.extractall(root)
    print("RuntimeKit files verified", restore_runtime(root, python_zip))
    editor = root / "Map Maker/DW1MapMaker.exe"
    rebuild(editor, test2=True)
    identity = digest(editor)
    manifest = editor.parent / "application-version.tsv"
    manifest.write_text(f"1.0.11.0\tDW1MapMaker.exe\t{identity}", encoding="utf-8")
    paired = root / "_internal/tools/launcher/paired_editor.py"
    paired.write_text((HERE / paired.name).read_text(encoding="utf-8").replace("@EDITOR_SHA256@", identity),
                      encoding="utf-8")
    install(root)
    install_guide(root)
    for name in ("00 - START HIER.txt", "README.txt", "Map Maker/README.txt"):
        path = root / name
        text = path.read_text(encoding="utf-8").replace("Map Editor", "Map Maker").replace("Choose game", "Choose disc")
        text = text.replace("Expansion > New map", "File > New map")
        text = text.replace("The launcher opens to Mod Manager.", "The launcher opens to the mod library.")
        text = text.replace("tick the mod", "click Off to turn the mod on")
        text = text.replace("Click Map Maker to open Map Maker.", "Press Ctrl+M to open Map Maker.")
        text = text.replace("activate it, and select Play.", "switch to a custom profile, click Off to turn it on, then select Play.")
        text = text.replace("To play an exported map:", """Keyboard shortcuts
Launcher    Ctrl+M opens Map Maker. Ctrl+N creates a profile. Ctrl+I installs a mod.
Map Maker   Ctrl+K finds commands. Try "items", "exit" or "game files".
            You can create custom items without connecting a game.

To play an exported map:""")
        text = text.replace("To play an exported map:", """For a playable launcher mod, choose Exterior, M (640 x 512), Plain with the
default colour and Amida Forest angled view. Link the return warp and check
both directions. Editable .dw1mod projects open in Map Maker. Only the
playable export can be installed in the launcher.

To play an exported map:""")
        path.write_text(text, encoding="utf-8")
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED, compresslevel=3) as bundle:
        for path in sorted(root.rglob("*")):
            bundle.write(path, path.relative_to(root))
    with zipfile.ZipFile(output) as bundle:
        if bundle.testzip() is not None:
            raise ValueError("ZIP verification failed")
    print(output, digest(output))


if __name__ == "__main__":
    upgrade(*map(Path, sys.argv[1:]))
