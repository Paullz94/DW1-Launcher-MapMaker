"""Private map round trips. Work only in a fresh editor home and library."""
from argparse import ArgumentParser
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from verify_package import BundledModules


class Exchange(unittest.TestCase):
    def setUp(self):
        base = self.enterContext(tempfile.TemporaryDirectory())
        self.base = Path(base).resolve()
        self.enterContext(patch.dict(os.environ, {"DW1EXT_MAP_MAKER_HOME": str(self.base)}))
        self.library = self.base / "library"
        self.library.mkdir()

    def workspace(self, number):
        return VanillaWorkspace(filesystem_root=root, projects_root=self.base / "source", map_id=number,
                                catalog_entries=entries, registry_by_id=registry)

    def export_layer(self, number):
        work = self.workspace(number)
        payload, record = work.source_map_payload, work.map_file.registry
        grid = work.map_file.collision
        cells = ((x, y) for x in range(100) for y in range(100) if grid.cell(x, y).raw in (0, 128))
        x, y = min(cells, key=lambda pair: sum(abs(t - 50) for t in pair))
        before = grid.cell(x, y).blocks_movement
        changed = edits.override_vanilla_tile(work.project, payload, record, x=x, y=y, blocked=not before)
        edits.save_vanilla_map_edit_project(work.project_path, changed)
        saved = self.workspace(number)
        self.assertEqual(changed, saved.project)
        built = edits.compile_vanilla_map_edit_project(payload, record, changed)
        self.assertEqual(len(built.changed_offsets), 1)
        self.assertNotEqual(parse_map_file(built.data, record).collision.cell(x, y).blocks_movement, before)
        artifact = vanilla.export_vanilla_map(saved, self.base / f"map-{number}.dw1map", map_type="exterior")
        return artifact, saved, built.data

    def import_layer(self, artifact, **options):
        return exchange.import_single_map(artifact.source_path, self.library, root,
                                          expected_package_sha256=artifact.package_sha256, **options)

    def test_edit_save_export_and_import(self):
        numbers = [e.map_id for e in entries if e.status == "resolved"] if full else [0, 3, 53, 88, 106]
        if full:
            self.assertEqual(len(numbers), 241)
        for number in numbers:
            with self.subTest(map_id=number):
                artifact, saved, expected = self.export_layer(number)
                label = f"Original {number}"
                result = self.import_layer(artifact, name=label)
                project = storage.load_project(result.path.parents[3])
                self.assertEqual(project.name, label)
                variant = vanilla.load_vanilla_variant(result.path, project.workspace)
                self.assertEqual(variant.map_id, number)
                loaded = edits.load_vanilla_map_edit_project(result.path.with_name(vanilla.LAYER_FILE))
                self.assertEqual(loaded, saved.project)
                built = edits.compile_vanilla_map_edit_project(
                    saved.source_map_payload, saved.map_file.registry, loaded)
                self.assertTrue(built.data == expected)
                self.assertTrue(saved.source_map_path.read_bytes() == saved.source_map_payload)

    @staticmethod
    def point():
        return dict(id="item_one", name="Night", tile=[48, 50], enabled=True,
                    items=[dict(item_id=0, chance=70), dict(item_id=1, chance=20)], hours=[21, 6])

    def test_item_rules(self):
        from tools.map_editor import item_spawn_project as items

        project = items.with_point(items.new_project(256), self.point())
        self.assertTrue(items.entry_instructions(project, scratch_pstat_base=12))
        for change in (dict(hours=[6, 6]), dict(hours=[23, 24]), dict(tile=[100, 50]),
                       dict(items=[dict(item_id=0, chance=81), dict(item_id=1, chance=20)]),
                       dict(items=[dict(item_id=0, chance=50), dict(item_id=0, chance=50)])):
            with self.subTest(change=change), self.assertRaises(ValueError):
                items.validate_project(dict(project, points=[dict(self.point(), **change)]))
        points = [dict(self.point(), id=f"spawn_{i}", tile=[20 + i, 50]) for i in range(12)]
        items.validate_project(dict(project, points=points[:11]))
        with self.assertRaises(ValueError):
            items.validate_project(dict(project, points=points))

    def test_original_scheduled_item(self):
        from dataclasses import replace
        from tools.map_editor import item_spawn_project as items, vanilla_item_spawns as original

        work = self.workspace(0)
        point = dict(self.point(), tile=[20, 20])
        timed = items.with_point(items.new_project(0), point)
        project = replace(work.project, item_spawns=timed)
        original.preflight(work, project)
        edits.save_vanilla_map_edit_project(work.project_path, project)
        work = self.workspace(0)
        self.assertEqual(work.project.item_spawns, timed)
        artifact = vanilla.export_vanilla_map(work, self.base / "items.dw1map", map_type="exterior")
        result = self.import_layer(artifact)
        layer = edits.load_vanilla_map_edit_project(result.path.with_name(vanilla.LAYER_FILE))
        self.assertEqual(layer.item_spawns, timed)

    def test_custom_map_and_editable_project(self):
        if not fixture:
            self.skipTest("Pass --plain-map with your own plain test export to include custom maps.")
        import json
        from tools.map_editor import community_project_package as packages
        from tools.map_editor import item_spawn_project as items, room_item_spawns as saved
        from tools.map_editor import single_map_expansion as custom, single_map_package as single

        def number(path):
            return json.loads(path.read_bytes())["logical_map_id"]

        artifact = single.inspect_single_map(fixture)
        self.assertEqual(artifact.manifest["map_kind"], "expansion")
        original = self.import_layer(artifact, name="Test Grove")
        identity = number(original.path)
        item_path = original.path.with_name(items.FILENAME)
        self.assertFalse(item_path.exists(), "Use a fresh plain map without added items.")
        timed = items.with_point(items.new_project(identity), self.point())
        item_path.write_text(json.dumps(timed), encoding="utf-8")
        self.assertEqual(saved.load(item_path, identity), timed)
        exported = custom.export_expansion_map(original.path, self.base / "copy.dw1map", root)
        self.assertEqual(exported.manifest["links"], artifact.manifest["links"])
        self.assertEqual(exported.manifest["files"]["content/background.png"],
                         artifact.manifest["files"]["content/background.png"])
        copied = self.import_layer(exported, name="Test Grove")
        new_id = number(copied.path)
        self.assertNotEqual(new_id, identity)
        self.assertEqual(copied.detached_names, original.detached_names)
        self.assertEqual(saved.load(copied.path.with_name(items.FILENAME), new_id),
                         dict(timed, logical_map_id=new_id))
        package = self.base / "test.dw1mod"
        editable = packages.export_project_package(
            original.path, package, filesystem_root=root, artwork_rights_confirmed=True,
            author="Local QA", version="1.0.0")
        dest = self.base / "copy"
        dest.mkdir()
        imported = packages.import_project_package(
            package, dest, filesystem_root=root, expected_package_sha256=editable.package.package_sha256)
        self.assertEqual(imported.name, "Test Grove")
        (restored,) = imported.workspace.rglob(items.FILENAME)
        self.assertEqual(saved.load(restored, identity), timed)
        self.assertEqual(single.inspect_single_map(fixture).package_sha256, artifact.package_sha256)

    def test_editable_revision(self):
        if not fixture:
            self.skipTest("Pass --plain-map for automatic export revision checks.")
        import json
        from tools.map_editor import community_project_package as packages
        from tools.map_editor import item_spawn_project as items, single_map_package as single

        result = self.import_layer(single.inspect_single_map(fixture), name="Revision test")
        logical_id = json.loads(result.path.read_bytes())["logical_map_id"]

        def export(name):
            path = self.base / f"{name}.dw1mod"
            package = packages.export_project_package(
                result.path, path, filesystem_root=root, artwork_rights_confirmed=True,
                author="Local QA", version="0.1.0", automatic_revision=True)
            return str(package.package.manifest.version), path.read_bytes()

        before = export("first")
        self.assertEqual(before[0], "0.1.1")
        self.assertEqual(before, export("second"))
        point = items.with_point(items.new_project(logical_id), self.point())
        with result.path.with_name(items.FILENAME).open("x", encoding="utf-8") as stream:
            json.dump(point, stream)
        after = export("third")
        self.assertEqual(after[0], "0.1.2")
        self.assertEqual(after, export("fourth"))
        self.assertTrue(before[1] != after[1])
        with self.assertRaises(FileExistsError):
            export("first")
        self.assertTrue((self.base / "first.dw1mod").read_bytes() == before[1])

    def test_same_name_and_attempted_duplicate_layer(self):
        artifact, _, _ = self.export_layer(0)
        first = self.import_layer(artifact, name="Grove")
        second = self.import_layer(artifact, name="Grove")
        one = storage.load_project(first.path.parents[3])
        two = storage.load_project(second.path.parents[3])
        self.assertEqual((one.name, two.name), ("Grove", "Grove (2)"))
        self.assertNotEqual(one.project_id, two.project_id)
        before = first.path.read_bytes()
        with self.assertRaises(FileExistsError):
            self.import_layer(artifact, project=one)
        self.assertEqual(first.path.read_bytes(), before)
        self.assertEqual(one, storage.load_project(one.directory))

    def test_changed_package_and_failed_metadata_are_not_published(self):
        artifact, _, _ = self.export_layer(0)
        with self.assertRaises(exchange.MapPackageChangedError):
            exchange.import_single_map(artifact.source_path, self.library, root, expected_package_sha256="0" * 64)
        with patch.object(exchange, "update_project", side_effect=OSError("write failed")):
            with self.assertRaisesRegex(OSError, "write failed"):
                self.import_layer(artifact, name="Interrupted")
        # A persistent advisory lock belongs to the library itself. Every
        # staging directory must be gone, and the same name must be reusable.
        self.assertLessEqual({p.name for p in self.library.iterdir()}, {".room-creation.lock"})
        retry = self.import_layer(artifact, name="Interrupted")
        self.assertEqual(retry.path.parents[3], self.library / "Interrupted")
        self.assertEqual(storage.load_project(retry.path.parents[3]).name, "Interrupted")

    def test_project_folder_names(self):
        artifact, _, _ = self.export_layer(0)
        long_name = "x" * 120
        for requested, expected in (("Meadow", "Meadow"), ("meadow", "meadow (2)"),
                                    ("São Paulo", "São Paulo"), ("湖と森", "湖と森"),
                                    (long_name, long_name), (long_name, long_name[:116] + " (2)"),
                                    ("AUX", "Imported map"), ("1: Paths", "Imported map (2)")):
            with self.subTest(name=requested):
                imported = self.import_layer(artifact, name=requested)
                project = storage.load_project(imported.path.parents[3])
                self.assertEqual(project.name, expected)
                self.assertEqual(project.directory.name, expected)

    def test_stale_destination_rejected(self):
        artifact, _, _ = self.export_layer(0)
        original = storage.create_project(self.library, "Existing")
        newer = storage.update_project(original, name="Renamed")
        with self.assertRaisesRegex(ValueError, "destination project changed"):
            self.import_layer(artifact, project=original)
        self.assertEqual(storage.load_project(original.directory), newer)
        self.assertFalse(list(original.workspace.rglob(vanilla.LAYER_FILE)))

    def test_select_same_name_projects_in_dialog(self):
        from tools.map_editor.qt.single_map_exchange import MapImportDialog

        def wait(predicate):
            end = time.monotonic() + 90
            while not predicate():
                if time.monotonic() > end:
                    self.fail("Import timed out. " + dialog.feedback.text())
                app.processEvents()
                time.sleep(0.01)

        first, second = [storage.update_project(storage.create_project(self.library, folder), name="Imported")
                         for folder in ("Alpine", "Treetop")]
        artifact, _, _ = self.export_layer(0)
        dialog = MapImportDialog(None, artifact.source_path, self.library, root)
        self.addCleanup(dialog.close)
        dialog.show()
        wait(dialog.action.isEnabled)
        choices = dialog.projects
        self.assertEqual({choices.itemText(i) for i in range(choices.count())},
                         {"New project", "Alpine · Imported", "Treetop · Imported"})
        choices.setCurrentIndex(choices.findText("Treetop · Imported"))
        self.assertEqual(choices.currentData(), second)
        dialog.action.click()
        wait(lambda: dialog.result is not None)
        self.assertTrue(dialog.result.path.is_relative_to(second.directory))
        self.assertFalse(list(first.workspace.rglob(vanilla.LAYER_FILE)))
        for project in (first, second):
            self.assertEqual(storage.load_project(project.directory), project)
        app.processEvents()


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("filesystem", type=Path)
    parser.add_argument("--all", action="store_true", help="Exercise all 241 resolved US maps")
    parser.add_argument("--plain-map", type=Path,
                        help="Private .dw1map with your own plain ground and no items, for local sharing tests")
    args, unittest_args = parser.parse_known_args()
    root = args.filesystem.resolve(strict=True)
    full = args.all
    fixture = args.plain_map.resolve(strict=True) if args.plain_map else None
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    from PySide6.QtWidgets import QApplication
    from tools.map_editor import single_map_exchange as exchange, single_map_vanilla as vanilla
    from tools.map_editor import vanilla_map_edit_project as edits, map_project_storage as storage
    from tools.map_editor.map_binary import parse_map_file
    from tools.map_editor.vanilla_workspace import VanillaWorkspace, build_catalog, parse_usa_registry
    app = QApplication([])
    entries = build_catalog(root).entries
    registry = dict(enumerate(parse_usa_registry((root / "SLUS_010.32").read_bytes())))
    unittest.main(argv=[sys.argv[0], *unittest_args])
