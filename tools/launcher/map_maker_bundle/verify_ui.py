"""Exercise the actual packaged Qt UI. Only run with a trusted build."""
import os
from pathlib import Path
import sys
import tempfile
import traceback
from unittest.mock import patch
import unittest

from verify_package import BundledModules


class InterfaceChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        from tools.map_editor.qt import theme
        cls.app = QApplication.instance() or QApplication([])
        theme.apply_theme(cls.app)
        theme.apply_theme(cls.app)

    def setUp(self):
        from tools.map_editor.qt.application import MapMakerWindow
        self.errors = []
        self.addCleanup(self.assertEqual, self.errors, [])
        self.enterContext(patch.object(sys, "excepthook", self.record_error))
        self.window = MapMakerWindow(None, noninteractive=True)
        self.window.show()
        self.page = self.window.start
        self.addCleanup(self.window.close)
        self.app.processEvents()

    def record_error(self, *args):
        self.errors.append("".join(traceback.format_exception(*args)))

    def test_theme_and_actions(self):
        from PySide6.QtGui import QPixmap
        for key in ("rect-basic", "rect-hover", "rect-accent", "rect-accent-hover", "border-basic", "border-accent-hover"):
            self.assertFalse(QPixmap("island:" + key + ".png").isNull())
        self.assertIn("island:rect-accent.png", self.app.styleSheet())
        self.assertTrue(self.page.connect_game_button.isEnabled())
        self.assertFalse(self.page.vanilla_button.isEnabled())
        self.assertFalse(self.page.open_button.isEnabled())

    def test_layout(self):
        for width, height in ((784, 760), (860, 650), (1200, 820), (1600, 976)):
            self.window.resize(width, height)
            for _ in range(5):
                self.app.processEvents()
            with self.subTest(width=width):
                left, right = self.page.vanilla_card, self.page.expansion_card
                self.assertFalse(left.geometry().intersects(right.geometry()))
                self.assertFalse(right.geometry().intersects(self.page.recent_panel.geometry()))
                for card in (left, right):
                    self.assertFalse(card.art.isVisible())
                    self.assertTrue(card.rect().contains(card.button.geometry()))
                    self.assertGreaterEqual(card.button.width(), card.button.sizeHint().width())

    def test_local_previews(self):
        from PySide6.QtGui import QPixmap
        from PySide6.QtCore import Qt
        preview = QPixmap(400, 200)
        preview.fill(Qt.GlobalColor.darkGreen)
        self.window.resize(1200, 820)
        for card in (self.page.vanilla_card, self.page.expansion_card):
            card.art.environment = preview
            card.art.show()
            for _ in range(5):
                self.app.processEvents()
            self.assertTrue(card.art.isVisible())
            self.assertLess(card.art.geometry().bottom(), card.button.y())
            self.assertTrue(card.rect().contains(card.button.geometry()))

    def test_command_search(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        from tools.map_editor.qt.commands import CommandSearch

        search = CommandSearch(self.window)
        self.addCleanup(search.close)
        search.show()
        self.app.processEvents()
        for term, expected in (("cuE", "Game files"), ("npc", "Characters and events"),
                               ("exit", "Map connections"), ("ctrl+o", "Open or import")):
            search.query.setText(term)
            self.assertEqual(search.results.currentItem().text(0), expected)
        search.query.setText("unmatched-query")
        self.assertEqual(search.matches, [])
        QTest.keyClick(search.query, Qt.Key.Key_Return)
        self.assertTrue(search.isVisible())
        search.query.clear()
        QTest.keyClick(search.query, Qt.Key.Key_Down)
        self.assertEqual(search.results.currentItem().text(0), "Open or import")
        QTest.keyClick(search.query, Qt.Key.Key_Up)
        self.assertEqual(search.results.currentItem().text(0), "New map")
        QTest.keyClick(search.query, Qt.Key.Key_Escape)
        self.assertFalse(search.isVisible())

    def test_command_permissions(self):
        from tools.map_editor.qt.commands import available
        items = {name: action for name, _, action in available(self.window)}
        self.assertNotIn("Save", items)
        self.assertNotIn("Playable mod for Launcher", items)
        self.assertNotIn("Find a command", items)
        action = items["Map connections"]
        action.setEnabled(False)
        self.assertFalse(any(item is action for _, _, item in available(self.window)))
        action.setEnabled(True)
        self.window.studio.advanced_picker.setVisible(False)
        self.assertFalse(any(item is action for _, _, item in available(self.window)))

    def test_tool_navigation(self):
        from PySide6.QtTest import QTest
        from tools.map_editor.qt.commands import available
        from PySide6.QtWidgets import QLabel
        self.window.resize(880, 675)
        for task in ("Map connections", "Characters and events", "Map behaviour and audio",
                     "Camera and light", "Map data", "Object details", "Check a map", "Items",
                     "Character projects", "World projects", "Map pictures", "Textures",
                     "Game scripts", "Compare map pictures", "Map connections"):
            with self.subTest(task=task):
                command = next(a for name, _, a in available(self.window) if name == task)
                previous = self.window.stack.currentWidget()
                command.trigger()
                for _ in range(100):
                    QTest.qWait(30)
                    if self.window.stack.currentWidget() is not previous:
                        break
                page = self.window.stack.currentWidget()
                heading = page.island_heading
                self.assertTrue(heading.isVisible())
                expected = "Custom items" if task == "Items" else task
                self.assertEqual(heading.findChild(QLabel, "pageTitle").text(), expected)
                self.assertEqual(len(page.findChildren(QLabel, "pageTitle")), 1)
                if task == "Items":
                    combo = page.add_category
                    width = max(combo.fontMetrics().horizontalAdvance(combo.itemText(i))
                                for i in range(combo.count()))
                    self.assertGreaterEqual(combo.width(), width + 35)

    def test_item_project_round_trip(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QFileDialog
        from tools.map_editor.qt.application import MapMakerWindow
        from tools.map_editor.qt.commands import CommandSearch, available

        def wait_until(ready):
            for _ in range(150):
                QTest.qWait(30)
                if ready():
                    return
            self.fail("Editor did not finish loading")

        def items(window):
            link = window.start.item_link
            self.assertTrue(link.isVisible())
            link.setFocus()
            QTest.keyClick(link, Qt.Key.Key_Tab)
            QTest.keyClick(link, Qt.Key.Key_Backtab)
            self.assertTrue(link.hasFocus())
            QTest.keyClick(link, Qt.Key.Key_Return)
            wait_until(lambda: window.stack.currentWidget() is not window.start)
            return window.stack.currentWidget()

        def project_action(window, query, expected):
            dialog = CommandSearch(window)
            try:
                dialog.query.setText(query)
                row = dialog.results.currentItem()
                self.assertEqual(row.text(0), expected)
                self.assertEqual(row.text(1), "Custom items  ›  Project")
                dialog.matches[0].trigger()
            finally:
                dialog.deleteLater()

        page = items(self.window)
        page.add_button.click()
        name = page.fields["name"]
        before = name.text()
        name.selectAll()
        QTest.keyClicks(name, "Mint")
        page.apply_button.click()
        self.assertTrue(page.dirty)
        page.undo()
        self.assertEqual(name.text(), before)
        page.redo()
        self.assertEqual(name.text(), "Mint")
        page.project_actions_button.setEnabled(False)
        self.assertNotIn("Save As", [n for n, _, _ in available(self.window)])
        page.project_actions_button.setEnabled(True)

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "custom items.json"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(path), "")):
                project_action(self.window, "save as", "Save As")
            self.assertTrue(path.is_file())
            self.assertFalse(page.dirty)
            self.window.close()
            fresh = MapMakerWindow(None, noninteractive=True)
            self.addCleanup(fresh.close)
            fresh.show()
            self.app.processEvents()
            new_page = items(fresh)
            self.assertEqual(new_page.list.count(), 0)
            with patch.object(QFileDialog, "getOpenFileName", return_value=(str(path), "")):
                project_action(fresh, "open project", "Open")
            wait_until(lambda: fresh.stack.currentWidget().list.count() == 1)
            loaded = fresh.stack.currentWidget()
            loaded.list.setCurrentRow(0)
            self.assertEqual(loaded.fields["name"].text(), "Mint")
            self.assertFalse(loaded.dirty)
            fresh.close()

    def test_event_fields(self):
        from tools.map_editor.qt.event_field_interaction_proof import run_event_field_proof
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "report.json"
            status = run_event_field_proof(report)
            self.assertEqual(status, 0, report.read_text() if report.exists() else "No report")


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(Path(sys.argv.pop(1)).resolve()))
    unittest.main()
