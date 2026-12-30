"""Private, read-only UI tests. No screenshots, saves, names or source paths in results."""
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest

from verify_package import BundledModules


class DiscLibrary(unittest.TestCase):
    def test_all_original_workspaces(self):
        from tools.map_editor.vanilla_workspace import VanillaWorkspace, build_catalog, parse_usa_registry
        entries = build_catalog(root).entries
        registry = dict(enumerate(parse_usa_registry((root / "SLUS_010.32").read_bytes())))
        resolved = [entry.map_id for entry in entries if entry.status == "resolved"]
        self.assertEqual(len(resolved), 241)
        self.assertEqual(len(set(resolved)), len(resolved))
        for map_id in resolved:
            with self.subTest(map_id=map_id):
                workspace = VanillaWorkspace(filesystem_root=root, projects_root=home / "projects",
                                             map_id=map_id, catalog_entries=entries, registry_by_id=registry)
                self.assertEqual(workspace.entry.map_id, map_id)
                self.assertIn("day", workspace.time_backgrounds)
                for background in workspace.time_backgrounds.values():
                    self.assertGreater(min(background.size), 0)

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
        self.addCleanup(self.window.close)
        QTest.qWait(100)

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


if __name__ == "__main__":
    exe, root = (Path(sys.argv.pop(1)).resolve() for _ in range(2))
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
