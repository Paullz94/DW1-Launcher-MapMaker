"""Run the trusted paired build's Python contracts without a disc or any game data."""
import hashlib
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

from PyInstaller.archive.readers import CArchiveReader


class BundledModules:
    def __init__(self, exe):
        self.archive = CArchiveReader(str(exe)).open_embedded_archive("PYZ.pyz")
        self.base = exe.parent / "_internal"

    def find_spec(self, name, *args):
        if name.startswith("tools.") or name == "tools":
            kind = self.archive.toc[name][0]
            return importlib.util.spec_from_loader(name, self, is_package=bool(kind))

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        module.__file__ = str(self.base / (module.__name__.replace(".", "/") + ".py"))
        exec(self.archive.extract(module.__name__), module.__dict__)


class ReleaseChecks(unittest.TestCase):
    def test_animation_catalogue(self):
        from tools.map_editor.qt.event_field_interaction_proof import proof, compile_synthetic
        from tools.map_editor.event_logic_compiler import compile_event_logic_fragment, EventLogicCompileUnavailable
        for kind in ("player_animation", "partner_animation"):
            with self.subTest(kind=kind):
                project = proof.node_project(kind)
                with self.assertRaises(EventLogicCompileUnavailable):
                    compile_event_logic_fragment(project)
                self.assertTrue(compile_synthetic(project).data)
                project["nodes"][0]["animation_slot"] = 1
                with self.assertRaises(EventLogicCompileUnavailable):
                    compile_synthetic(project)

    def test_mod_handoff(self):
        import subprocess
        from tools.launcher.package_export import export_dw1mod
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            room = root / "room.json"
            room.write_text('{"synthetic":true}')
            member = "content/rooms/test/room.json"
            manifest = {
                "format": "dw1mod", "format_version": 1,
                "id": "test.synthetic", "name": "Synthetic", "version": "0.1.0", "author": "Test",
                "game": {"region": "USA", "serial": "SLUS_010.32"},
                "content": {"expansion_rooms": [{"id": "test", "project": member}], "script_overrides": []},
            }
            output = root / "Synthetic.dw1mod"
            package = export_dw1mod(output, manifest, {member: room})
            # Use a separate interpreter to load the actual launcher's modules.
            subprocess.run([sys.executable, "-I", "-B", "-c", """
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from tools.launcher.mod_package import DW1ModPackage
mod = DW1ModPackage.inspect(Path(sys.argv[2]))
assert mod.package_sha256 == sys.argv[3]
assert mod.manifest.mod_id == "test.synthetic"
target = mod.install(Path(sys.argv[4]))
assert target.exists()
""", str(editor.parents[1] / "_internal"), str(output), package.package_sha256,
                            str(root / "mods")], check=True)

    def test_map_archive(self):
        from tools.map_editor import single_map_package as maps
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            digest = hashlib.sha256(b"synthetic disc identity").hexdigest()
            output = root / "Room.dw1map"
            data = b'{"name":"Room"}'
            options = dict(name="Room", map_type="exterior", map_kind="expansion",
                           source={"executable_sha256": digest, "game_files": {"SLUS_010.32": digest}},
                           links=[], pins={}, root=root, verify=lambda: None, generated={"room.json": data})
            maps.publish_single_map(output, **options)
            with self.assertRaises(FileExistsError):
                maps.publish_single_map(output, **options)
            maps.extract_single_map(maps.inspect_single_map(output), root / "unpacked")
            self.assertEqual((root / "unpacked/content/room.json").read_bytes(), data)
            damaged = root / "Changed.dw1map"
            with ZipFile(output) as original, ZipFile(damaged, "w") as changed:
                changed.writestr("manifest.json", original.read("manifest.json"))
                changed.writestr("content/room.json", b"changed")
            with self.assertRaises(maps.PackageValidationError):
                maps.inspect_single_map(damaged)


if __name__ == "__main__":
    editor = Path(sys.argv.pop(1)).resolve()
    sys.meta_path.insert(0, BundledModules(editor))
    unittest.main()
