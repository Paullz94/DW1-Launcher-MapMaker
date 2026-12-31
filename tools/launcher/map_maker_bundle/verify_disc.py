"""Private, read-only UI tests. No screenshots, saves, names or source paths in results."""
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

from verify_package import BundledModules


class OriginalFiles(unittest.TestCase):
    def compare_layers(self, workspace):
        from tools.map_editor import map_overlay_renderer as renderer

        for index in range(workspace.tfs.palette_count):
            period = ("day", "evening", "night")[min(2, index)]
            floor = workspace.time_backgrounds.get(period, workspace.base_pil)
            image = renderer.RGBImage(floor.width, floor.height, floor.convert("RGB").tobytes())
            for frame in ("first_drawable", "initial"):
                with self.subTest(palette=index, frame=frame):
                    args = image, workspace.map_file, workspace.tfs
                    expected = renderer.original.render_static_object_layers(
                        *args, palette_index=index, frame_mode=frame)
                    actual = renderer.render_static_object_layers(
                        *args, palette_index=index, frame_mode=frame)
                    self.assertEqual(actual.stats, expected.stats)
                    # Avoid printing any private image data on a failed comparison.
                    self.assertTrue(actual.over_floor == expected.over_floor, "Over-floor image differs")
                    self.assertTrue(actual.without_floor == expected.without_floor, "Isolated image differs")

    def test_single_catalog_pass_matches_import(self):
        from tools.map_editor import catalog, base_catalog
        from unittest.mock import patch
        expected = base_catalog.build_catalog(root)
        with patch.object(catalog, "_inventory", wraps=catalog._inventory) as scan:
            self.assertEqual(catalog.build_catalog(root), expected)
            scan.assert_called_once_with(root)
        for suffix, actual in catalog._inventory(root).items():
            self.assertEqual(actual, base_catalog._relative_files(root, suffix))

    def test_refresh_after_replacement(self):
        from tools.map_editor import catalog, base_catalog
        # A temporary library only needs the registry and the names of the files.
        # The catalog does not read the contents of rooms or textures.
        entry = next(e for e in catalog.build_catalog(root).entries if e.status == "resolved")
        with tempfile.TemporaryDirectory() as temp:
            library = Path(temp)
            (library / "SLUS_010.32").write_bytes((root / "SLUS_010.32").read_bytes())

            def check(status):
                fresh = catalog.build_catalog(str(library))
                self.assertEqual(fresh, base_catalog.build_catalog(library))
                self.assertEqual(fresh.entries[entry.map_id].status, status)

            check("stale_registry_reference")
            room, texture = library / entry.map_path, library / entry.tfs_path
            room.parent.mkdir(parents=True, exist_ok=True)
            texture.parent.mkdir(parents=True, exist_ok=True)
            room.touch()
            check("missing_tfs")
            texture.touch()
            check("resolved")
            changed = room.with_suffix(".BAK")
            room.rename(changed)
            check("missing_map")
            # A directory ending in .MAP is not a room. Scan its children.
            room.mkdir()
            for name in ("extra.MAP", "extra.TFS", "extra.map", ".TFS", "área.MAP", "extra.TFS.tmp"):
                (room / name).touch()
            check("missing_map")
            room.rename(room.with_suffix(".saved"))
            changed.rename(room)
            check("resolved")
            texture.unlink()
            check("missing_tfs")

    def test_catalog_uses_original_fallback_on_io_error(self):
        from tools.map_editor import catalog, base_catalog
        from unittest.mock import patch
        expected = base_catalog.build_catalog(root)
        scan = os.scandir
        failed = False

        def fail_once(path):
            nonlocal failed
            if not failed:
                failed = True
                raise PermissionError("Temporary read failure")
            return scan(path)

        with patch.object(os, "scandir", fail_once):
            self.assertEqual(catalog.build_catalog(root), expected)
        self.assertTrue(failed)

    def test_all_original_workspaces(self):
        from tools.map_editor.vanilla_workspace import VanillaWorkspace, build_catalog, parse_usa_registry
        entries = build_catalog(root).entries
        registry = dict(enumerate(parse_usa_registry((root / "SLUS_010.32").read_bytes())))
        resolved = [entry.map_id for entry in entries if entry.status == "resolved"]
        self.assertEqual(len(resolved), 241)
        self.assertEqual(len(set(resolved)), len(resolved))
        from collections import Counter
        entry_status, actor_status = Counter(), Counter()
        # The retail US data has repeated IDs at distinct offsets. Reading
        # remains supported. Editing an ambiguous section must stay blocked.
        duplicates = {3: 6, 53: 81, 106: 81}
        for map_id in resolved:
            with self.subTest(map_id=map_id):
                workspace = VanillaWorkspace(filesystem_root=root, projects_root=home / "projects",
                                             map_id=map_id, catalog_entries=entries, registry_by_id=registry)
                self.assertEqual(workspace.entry.map_id, map_id)
                if all_layers or map_id in (0, 3, 53, 106):
                    self.compare_layers(workspace)
                self.assertIn("day", workspace.time_backgrounds)
                for background in workspace.time_backgrounds.values():
                    self.assertGreater(min(background.size), 0)

                self.assertIsNone(workspace.override_source_error)
                if map_id in duplicates:
                    self.assertEqual(workspace.script_source_error,
                                     f"duplicate script section {duplicates[map_id]}")
                    self.assertIsNone(workspace.script_project)
                else:
                    self.assertIsNone(workspace.script_source_error)
                entry = workspace.original_map_entry()
                self.assertFalse(entry.issues)
                entry_status[entry.status] += 1
                for index in range(len(workspace.map_file.elements.digimon)):
                    view = workspace.original_interaction(index)
                    self.assertFalse(view.issues)
                    actor_status[view.status] += 1
        self.assertEqual(entry_status, {"decoded": 236, "not_assigned": 5})
        self.assertEqual(actor_status, {"decoded": 846, "not_assigned": 143})

    def test_original_compiler_and_exits(self):
        from collections import Counter
        from tools.map_editor.vanilla_workspace import build_catalog, parse_usa_registry
        from tools.map_editor.map_binary import parse_map_file
        from tools.map_editor.vanilla_map_edit_project import (
            compile_vanilla_map_edit_project, new_vanilla_map_edit_project,
        )
        from tools.map_editor.warps import classify_warps

        entries = [e for e in build_catalog(root).entries if e.status == "resolved"]
        ids = {e.map_id for e in entries}
        registry = dict(enumerate(parse_usa_registry((root / "SLUS_010.32").read_bytes())))
        counts = Counter()
        for entry in entries:
            with self.subTest(map_id=entry.map_id):
                payload = (root / entry.map_path).read_bytes()
                record = registry[entry.map_id].record
                elements = parse_map_file(payload, record).elements
                project = new_vanilla_map_edit_project(
                    source_map_id=entry.map_id, source_filename=entry.filename, source_map_payload=payload)
                result = compile_vanilla_map_edit_project(payload, record, project)
                self.assertFalse(result.changed_offsets)
                self.assertTrue(result.data == payload, "Recompiled map differs from its unedited source.")
                for warp in classify_warps(elements):
                    counts[warp.kind] += 1
                    if warp.kind == "direct":
                        self.assertIn(warp.target_map_id, ids)
                        self.assertIn(warp.target_spawn_id, range(10))
        self.assertEqual(counts, {"direct": 446, "spawn_only": 297, "special_or_scripted": 12})


class DiscLibrary(unittest.TestCase):
    def wait_for(self, condition):
        until = time.monotonic() + 150
        while not condition():
            if time.monotonic() > until:
                self.fail("Editor operation timed out")
            QTest.qWait(40)

    def setUp(self):
        self.window = MapMakerWindow(root, home / "projects", noninteractive=True)
        self.window.resize(1000, 740)
        self.window.show()
        self.addCleanup(self.close_window)
        QTest.qWait(100)

    def close_window(self):
        # A close request may be deferred while a worker finishes its read.
        self.window.close()
        self.wait_for(lambda: not self.window.isVisible() and self.window._all_drained())

    def open_editor(self, map_id):
        w = self.window
        self.wait_for(lambda: w.editor and not w.editor_loading and w.editor.workspace.map_id == map_id)
        QTest.qWait(200)
        return w.editor

    def test_library_and_destination(self):
        w = self.window
        w.studio.gallery_buttons[0][2].trigger()
        p = w.gallery
        self.assertNotEqual(p.name.text(), "Maps unavailable")
        self.wait_for(lambda: p.metadata_loaded and p.open_button.isEnabled())
        total = p.proxy.rowCount()
        self.assertEqual(total, 241)
        p.search.setText("zzzzzz")
        self.wait_for(lambda: not p.proxy.rowCount())
        self.assertFalse(p.open_button.isEnabled())
        QTest.keyClick(p.search, Qt.Key.Key_Return)
        self.assertIs(w.stack.currentWidget(), p)
        QTest.keyClick(p.search, Qt.Key.Key_Escape)
        self.wait_for(lambda: p.proxy.rowCount() == total and p.open_button.isEnabled())
        p.search.setText("File City")
        self.wait_for(lambda: 0 < p.proxy.rowCount() < total and p.open_button.isEnabled())
        self.assertIn("File City", p.name.text())
        QTest.keyClick(p.search, Qt.Key.Key_Down)
        self.assertTrue(p.view.hasFocus())
        QTest.keyClick(p.view, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
        self.assertTrue(p.search.hasFocus())
        self.assertEqual(p.search.selectedText(), "File City")
        QTest.keyClicks(p.search, "Native Forest")
        QTest.keyClick(p.search, Qt.Key.Key_Return)
        page = self.open_editor(0)
        warp = next(key for key in page.scene_rows if key.kind == "warp" and key.identity == 3)
        page.scene_tree.setCurrentItem(page.scene_rows[warp])
        QTest.qWait(200)
        destination = next(b for b in page.inspector_panel.findChildren(QAbstractButton)
                           if b.isVisible() and b.toolTip() == "Open destination map")
        self.assertTrue(destination.isEnabled())
        targets = [box for box in page.inspector_panel.findChildren(QComboBox)
                   if box.isVisible() and box.isEditable() and box.count() > 200]
        self.assertEqual(len(targets), 1)
        target = targets[0]
        saved = target.currentText()
        line = target.lineEdit()
        line.setFocus()
        line.selectAll()
        QTest.keyClicks(line, "zzzzzz")
        QTest.qWait(120)
        self.assertFalse(destination.isEnabled())
        QTest.keyClick(line, Qt.Key.Key_Escape)
        QTest.qWait(120)
        self.assertEqual(target.currentText(), saved)
        self.assertTrue(destination.isEnabled())
        # Linking and unlinking both start by reading the active original
        # map. Exercise that path before following the existing exit.
        from unittest.mock import patch, PropertyMock
        for paired in (False, True):
            endpoint = w._warp_endpoint(page, 3, allow_paired=paired)
            self.assertEqual((endpoint.map_id, endpoint.slot), (0, 3))
            self.assertEqual(endpoint.project_path, page.workspace.project_path.resolve())
            self.assertIs(endpoint.vanilla_project, page.workspace.project)
        for owner, field in ((page, "dirty"), (page.builds, "busy")):
            with patch.object(type(owner), field, new_callable=PropertyMock, return_value=True):
                with self.assertRaisesRegex(ValueError, "Save the map"):
                    w._warp_endpoint(page, 3)
        with patch("tools.map_editor.authoring_file_transaction.authoring_file_sha256",
                   return_value="changed"):
            with self.assertRaisesRegex(ValueError, "changed on disk"):
                w._warp_endpoint(page, 3)
        popup = target.view()
        self.assertGreaterEqual(popup.minimumWidth(), popup.sizeHintForColumn(0))
        destination.click()
        self.open_editor(1)

    def test_original_conversation(self):
        self.window.open_vanilla(88)
        page = self.open_editor(88)
        actor = next(key for key in page.scene_rows if key.kind == "npc" and key.identity == 0)
        page.scene_tree.setCurrentItem(page.scene_rows[actor])
        QTest.qWait(200)
        if not page.open_flow_button.isChecked():
            page.open_flow_button.click()
        QTest.qWait(200)
        fields = [widget for widget in page.inspector_panel.findChildren(QWidget)
                  if isinstance(widget, (QPlainTextEdit, QTextEdit)) and widget.isVisible()
                  and widget.toPlainText().strip()]
        self.assertTrue(fields)
        self.assertTrue(all(widget.isReadOnly() for widget in fields))
        self.assertFalse(page.dirty)


class RepeatedSections(unittest.TestCase):
    def test_repeated_section_bounds(self):
        import struct
        from tools.map_editor.qt.vanilla_editor import _index_pair

        def fixtures(*rows):
            return (b"\x00\x00" + b"".join(struct.pack("<HH", *r) for r in rows)
                    + b"\xff\xff" + bytes(32))

        data = fixtures((6, 20), (65534, 21), (6, 24))
        self.assertEqual(_index_pair(data, 6), ([(2, 20), (10, 24)], 65533))
        for bad in (b"", data[:12], data[:14], fixtures((6, 20)),
                    fixtures((6, 20), (6, 20)), fixtures((6, 10), (6, 22)),
                    fixtures((6, 20), (6, 65535)), fixtures((6, 20), (6, 24), (6, 28))):
            self.assertIsNone(_index_pair(bad, 6))

    def test_repeated_event_entries(self):
        from shiboken6 import isValid
        from tools.map_editor.qt.vanilla_editor import EditorSelection, VanillaEditorPage
        from tools.map_editor.vanilla_workspace import VanillaWorkspace, build_catalog, parse_usa_registry

        catalog = build_catalog(root).entries
        registry = dict(enumerate(parse_usa_registry((root / "SLUS_010.32").read_bytes())))
        for number, kind, row, offsets, counts in (
            (3, "npc", 1, (1182, 1246), (7, 7)),
            (53, "trigger", 81, (410, 630), (19, 1)),
            (106, "trigger", 81, (34, 2532), (55, 55)),
        ):
            with self.subTest(map_id=number):
                state = VanillaWorkspace(filesystem_root=root, projects_root=home / "projects",
                                         map_id=number, catalog_entries=catalog, registry_by_id=registry)
                source = state.original_script_payloads
                section = 6 if kind == "npc" else row
                first = state.original_tile_interaction(section)
                page = VanillaEditorPage(state)
                try:
                    page.resize(1000, 720)
                    page.show()
                    QTest.qWait(100)
                    key = EditorSelection(kind, row)
                    page.scene_tree.setCurrentItem(page.scene_rows[key])
                    QTest.qWait(80)
                    if kind == "npc":
                        page.open_flow_button.click()
                        button = page.npc_inspector.advanced
                        self.assertFalse(page.edit_dialogue.isEnabled())
                    else:
                        button = page.tile_flow_button
                        for event, item in page.scene_rows.items():
                            if event.kind == "trigger":
                                self.assertTrue(item.text(0).startswith(f"{event.identity} · "))
                                self.assertIn(page.tile_events[event.identity][0], item.toolTip(0))
                    self.assertTrue(button.isVisible())
                    self.assertEqual(button.text(), "Compare entries…")
                    button.click()
                    QTest.qWait(100)
                    for turn, index in enumerate((0, 1, 0)):
                        graph = page.graph
                        picker = graph.section_picker
                        self.assertTrue(picker.isVisible())
                        self.assertEqual(picker.currentIndex(), index)
                        self.assertEqual(picker.currentData(), offsets[index])
                        self.assertEqual(len(graph.nodes), counts[index])
                        self.assertTrue(graph.document.read_only)
                        self.assertFalse(graph.export_action.isEnabled())
                        self.assertIsNone(graph.on_apply)
                        self.assertFalse(page.dirty)
                        left, right = graph.section_views
                        self.assertEqual(left[1], first)
                        self.assertEqual(left[1] == right[1], number == 106)
                        if turn == 2:
                            break
                        picker.setFocus()
                        QTest.keyClick(picker, Qt.Key.Key_Up if index else Qt.Key.Key_Down)
                        QTest.qWait(150)
                        self.assertFalse(isValid(graph))
                    page.return_to_map.click()
                    QTest.qWait(100)
                    self.assertEqual(page.selection, key)
                    self.assertFalse(page.dirty)
                    self.assertIsNone(state.script_project)
                    self.assertIs(state.original_script_payloads, source)
                    self.assertEqual(state.original_tile_interaction(section), first)
                    self.assertEqual(source, (state.source_maphead_path.read_bytes(),
                                              state.source_dg_path.read_bytes()))
                    if kind == "npc":
                        page.scene_tree.setCurrentItem(page.scene_rows[EditorSelection("npc", 2)])
                        QTest.qWait(50)
                        self.assertEqual(button.text(), "Advanced…")
                finally:
                    page.close()
                    page.deleteLater()
                    QTest.qWait(200)


all_layers = False


if __name__ == "__main__":
    exe, root = (Path(sys.argv.pop(1)).resolve() for _ in range(2))
    if "--all-layers" in sys.argv:
        sys.argv.remove("--all-layers")
        all_layers = True
    sys.meta_path.insert(0, BundledModules(exe))
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder)
        os.environ["DW1EXT_MAP_MAKER_HOME"] = folder
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QApplication, QAbstractButton, QComboBox, QWidget, QTextEdit, QPlainTextEdit
        from tools.map_editor.qt import theme
        from tools.map_editor.qt.application import MapMakerWindow
        app = QApplication([])
        theme.apply_theme(app)
        unittest.main()
