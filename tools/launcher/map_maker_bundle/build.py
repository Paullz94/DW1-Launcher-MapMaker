"""Build the paired test distribution from the unmodified December 15 ZIP."""
from pathlib import Path
import hashlib
import sys
import zipfile

HERE = Path(__file__).parent
ORIGINAL = "ee2d2b2551b3ae73a4ad06f3d493916a6a46455c93707d4ddf4f264e40707184"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def replace_once(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Unexpected launcher layout near {before.splitlines()[0].strip()!r}")
    return source.replace(before, after)


def pair(root):
    folder = root / "_internal/tools/launcher"
    editor = root / "Map Maker/DW1MapMaker.exe"
    module = (HERE / "paired_editor.py").read_text().replace("@EDITOR_SHA256@", digest(editor))
    (folder / "paired_editor.py").write_text(module)
    app = folder / "app.py"
    source = app.read_text(encoding="utf-8")
    before = '''            self.map_editor_placeholder = ttk.Button(self.hero,
                text="Map Editor", style="ComingLater.TButton", state="disabled")
            self.hero.set_extra_button(self.map_editor_placeholder)'''
    after = '''            self.map_editor_button = ttk.Button(self.hero, text="Map Editor", style="LibraryAction.TButton",
                command=lambda: self.launch_tool("map"))
            self.hero.set_extra_button(self.map_editor_button)'''
    source = replace_once(source, before, after)
    line = "            command = self.tools.map_maker() if kind == \"map\" else self.tools.model_viewer()"
    source = replace_once(source, line, '''            if kind == "map" and self.tools.game_only:
                from .paired_editor import editor_command
                command = editor_command()
            else:
    ''' + line)
    source = replace_once(source, '            self._schedule(100, self._drain_messages)\n        except Exception as exc:\n            self._show_error("Could not open tool"',
    '''            if label == "map-editor" and self.tools.game_only:
                self.map_editor_button.configure(text="Editor open", state="disabled")
            self._schedule(100, self._drain_messages)
        except Exception as exc:
            self._show_error("Could not open tool"''')
    source = replace_once(source, '        if event.label == "game":', '''        if event.label == "map-editor" and self.tools.game_only:
            self.map_editor_button.configure(text="Map Editor", state="normal")
        if event.label == "game":''')
    compile(source, str(app), "exec")
    app.write_text(source, encoding="utf-8")
    app.with_suffix(".pyc").unlink(missing_ok=True)


if __name__ == "__main__":
    archive, root = map(Path, sys.argv[1:])
    if digest(archive) != ORIGINAL or sys.version_info[:2] != (3, 12):
        raise SystemExit("Requires the original V1.0 TEST zip and Python 3.12.")
    output = root.with_name(root.name + ".zip")
    if output.exists():
        raise SystemExit(f"Choose a new output name. {output} already exists.")
    root.mkdir()
    with zipfile.ZipFile(archive) as bundle:
        bundle.extractall(root)
    from package_editor import rebuild
    rebuild(root / "Map Maker/DW1MapMaker.exe")
    pair(root)
    from presentation import install
    install(root)
    from instructions import update
    update(root, digest(root / "Map Maker/DW1MapMaker.exe"))
    with zipfile.ZipFile(output, "x", zipfile.ZIP_DEFLATED, compresslevel=3) as bundle:
        for path in sorted(root.rglob("*")):
            bundle.write(path, path.relative_to(root))
    with zipfile.ZipFile(output) as bundle:
        if bundle.testzip() is not None:
            raise ValueError("ZIP verification failed")
    print(output, digest(output))
