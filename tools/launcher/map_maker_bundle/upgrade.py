"""Rebuild from the public Windows Test 2 distribution, never in place."""
from pathlib import Path
import sys
import zipfile

from build import HERE, digest
from package_editor import rebuild
from presentation import install

TEST2 = "da320ecc648de62c480cf4fd74730ccd90ce53bdbf429303e85e60701dcddd88"


def upgrade(archive, root):
    if sys.version_info[:2] != (3, 12) or digest(archive) != TEST2:
        raise ValueError("Requires Python 3.12 and the official DW1-Paired-Test-2.zip")
    output = root.with_name(root.name + ".zip")
    if output.exists():
        raise FileExistsError(output)
    root.mkdir()
    with zipfile.ZipFile(archive) as source:
        source.extractall(root)
    editor = root / "Map Maker/DW1MapMaker.exe"
    rebuild(editor, test2=True)
    identity = digest(editor)
    manifest = editor.parent / "application-version.tsv"
    manifest.write_text(f"1.0.11.0\tDW1MapMaker.exe\t{identity}", encoding="utf-8")
    paired = root / "_internal/tools/launcher/paired_editor.py"
    paired.write_text((HERE / paired.name).read_text(encoding="utf-8").replace("@EDITOR_SHA256@", identity),
                      encoding="utf-8")
    install(root)
    for name in ("00 - START HIER.txt", "README.txt", "Map Maker/README.txt"):
        path = root / name
        text = path.read_text(encoding="utf-8").replace("Map Editor", "Map Maker").replace("Choose game", "Choose disc")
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
