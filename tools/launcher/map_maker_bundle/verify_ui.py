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

    def test_map_export_size(self):
        from types import SimpleNamespace
        from tools.map_editor.qt.single_map_exchange import MapExportDialog
        from PySide6.QtWidgets import QScrollArea
        with tempfile.TemporaryDirectory() as folder:
            page = type("ExpansionEditorPage", (), {})()
            page.document = SimpleNamespace(room=SimpleNamespace(display_name="Exterior"),
                                            room_project_path=Path(folder) / "projects/rooms/demo/room.json")
            dialog = MapExportDialog(self.window, page, Path(folder))
            self.addCleanup(dialog.close)
            dialog.show()
            self.app.processEvents()
            self.assertTrue(dialog.rights.isVisible())
            self.assertFalse(dialog.action.isEnabled())
            if dialog.screen().availableGeometry().height() >= 490:
                self.assertGreaterEqual(dialog.height(), 420)
                for area in dialog.findChildren(QScrollArea):
                    self.assertFalse(area.verticalScrollBar().isVisible())
            dialog.close()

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

    def test_preview_keeps_recent_maps_still(self):
        from threading import Event
        from PySide6.QtGui import QPixmap
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest

        self.window.resize(1600, 976)
        page = self.page
        gate = Event()
        self.addCleanup(gate.set)
        pixmap = QPixmap(640, 512)
        pixmap.fill(Qt.GlobalColor.darkGreen)

        def loaded(_):
            for card in (page.vanilla_card, page.expansion_card):
                card.art.environment = pixmap
                card.art.show()

        page.art_tasks.submit(lambda token: gate.wait(5), loaded, self.fail)
        QTest.qWait(70)
        self.assertTrue(page.preview_pending.isVisible())
        self.assertTrue(page.room_guide.isVisible())
        positions = (page.recent_panel.y(), page.vanilla_button.y(), page.open_button.y())
        gate.set()
        for _ in range(100):
            QTest.qWait(15)
            if not page.art_tasks.busy:
                break
        QTest.qWait(50)
        self.assertTrue(page.vanilla_card.art.isVisible())
        self.assertFalse(page.preview_pending.isVisible())
        self.assertFalse(page.room_guide.isVisible())
        self.assertEqual(positions[0], page.recent_panel.y())
        # Allow device-pixel rounding within the upper cards.
        for previous, button in zip(positions[1:], (page.vanilla_button, page.open_button)):
            self.assertLessEqual(abs(previous - button.y()), 1)

    def test_command_search(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        from tools.map_editor.qt.commands import CommandSearch

        search = CommandSearch(self.window)
        self.addCleanup(search.close)
        search.show()
        self.app.processEvents()
        for term, expected in (("cuE", "Game files"), ("npc", "Characters and events"),
                               ("exit", "Map connections"), ("ctrl+o", "Open or import"),
                               ("TIM browser", "Textures"), ("npc population", "Character projects"),
                               ("room readiness", "Check a map"), ("script bindings", "Game scripts"),
                               ("interaction flows", "Characters and events")):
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

    def test_gallery_recovery(self):
        from PySide6.QtCore import QTimer
        from PySide6.QtTest import QTest

        self.window.resize(880, 675)
        gallery = self.window.gallery
        shell = gallery.browser
        routes = {route: action for route, _, action in self.window.studio.gallery_buttons}
        opened = []

        def close_setup():
            dialog = self.app.activeModalWidget()
            if dialog:
                opened.append(dialog.windowTitle())
                dialog.reject()

        for route in ("vanilla", "expansion", "vanilla"):
            routes[route].trigger()
            for _ in range(120):
                QTest.qWait(30)
                if shell.active_page is gallery and route == "vanilla" and "game-files" in shell.subtitle.text():
                    break
                if route == "expansion" and shell.active_page is self.window.expansion and "Loading" not in shell.subtitle.text():
                    break
            if route == "vanilla":
                self.assertEqual(shell.title.text(), "Original maps")
                self.assertEqual(shell.name.text(), "Maps unavailable")
                self.assertIn("game-files", shell.subtitle.text())
                self.assertNotIn(str(gallery.filesystem_root), shell.error.text())
                self.assertIn("SLUS_010.32", shell.error.toolTip())
                self.assertFalse(shell.open_button.isEnabled())
                QTimer.singleShot(100, close_setup)
                shell.subtitle.linkActivated.emit("game-files")
                QTest.qWait(150)
            else:
                self.assertEqual(shell.title.text(), "Custom maps")
                self.assertNotIn("game-files", shell.subtitle.text())
                self.assertNotIn("SLUS_010.32", shell.error.toolTip())
        self.assertEqual(opened, ["Game files", "Game files"])

    def test_setup_shortcut(self):
        from PySide6.QtCore import QPoint, QTimer, Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QDialogButtonBox, QLabel

        def open_items():
            dialog = self.app.activeModalWidget()
            self.assertIsNotNone(dialog)
            try:
                link = dialog.findChild(QLabel, "offlineItems")
                self.assertTrue(link.isVisible())
                box = dialog.findChild(QDialogButtonBox)
                close = box.button(QDialogButtonBox.StandardButton.Close)
                self.assertEqual(close.text(), "Continue to Map Maker")
                close.setEnabled(False)
                link.linkActivated.emit("items")
                self.assertTrue(dialog.isVisible())
                close.setEnabled(True)
                QTest.mouseClick(link, Qt.MouseButton.LeftButton, pos=QPoint(26, link.height() - 8))
                if dialog.isVisible():
                    self.fail("Setup did not open the item editor")
            finally:
                if dialog.isVisible():
                    dialog.reject()

        QTimer.singleShot(100, open_items)
        self.page.connect_game_button.click()
        for _ in range(120):
            QTest.qWait(30)
            if self.window.stack.currentWidget() is not self.page:
                break
        self.assertEqual(type(self.window.stack.currentWidget()).__name__, "CustomItemsPage")

    def test_find_on_toolbar(self):
        from PySide6.QtCore import QTimer, Qt
        from PySide6.QtTest import QTest
        from tools.map_editor.qt.commands import CommandSearch

        def choose_warps():
            search = self.app.activeModalWidget()
            self.assertIsInstance(search, CommandSearch)
            try:
                QTest.keyClicks(search.query, "warps")
                self.assertEqual(search.results.currentItem().text(0), "Map connections")
                QTest.keyClick(search.query, Qt.Key.Key_Return)
            finally:
                if search.isVisible():
                    search.reject()

        self.window.resize(800, 640)
        self.app.processEvents()
        header = self.window.studio.header
        button = header.widgetForAction(self.window.find_command)
        self.assertTrue(button.isVisible())
        self.assertEqual(button.focusPolicy(), Qt.FocusPolicy.TabFocus)
        self.assertEqual(button.accessibleName(), "Find a command")
        self.assertTrue(header.rect().contains(button.geometry()))
        QTimer.singleShot(100, choose_warps)
        button.click()
        for _ in range(120):
            QTest.qWait(30)
            if self.window.stack.currentWidget() is not self.page:
                break
        self.assertEqual(getattr(self.window.stack.currentWidget(), "kind", None), "warps")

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

    def test_item_keyboard_and_validation(self):
        from PySide6.QtCore import Qt
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QFileDialog
        from tools.map_editor.qt.commands import available

        self.window.resize(880, 675)
        next(a for name, _, a in available(self.window) if name == "Items").trigger()
        for _ in range(120):
            QTest.qWait(30)
            if self.window.stack.currentWidget() is not self.page:
                break
        page = self.window.stack.currentWidget()
        self.assertEqual(page.project_name.accessibleName(), "Item project name")
        self.assertEqual(page.list.accessibleName(), "Custom items")
        page.add_button.setFocus()
        QTest.keyClick(page.add_button, Qt.Key.Key_Space)
        name = page.fields["name"]
        self.assertTrue(name.hasFocus())
        self.assertEqual(name.selectedText(), name.text())
        QTest.keyClick(name, Qt.Key.Key_Backspace)
        page.tabs.setCurrentIndex(2)
        page.apply_button.click()
        QTest.qWait(40)
        self.assertEqual(page.tabs.currentIndex(), 0)
        self.assertTrue(name.hasFocus())
        self.assertEqual(page.error.text(), "Enter an item name.")
        self.assertEqual(self.window.statusBar().currentMessage(), page.error.text())
        self.assertEqual(page.list.count(), 1)
        QTest.keyClicks(name, "Mint")
        QTest.keyClick(name, Qt.Key.Key_Return, Qt.KeyboardModifier.ControlModifier)
        QTest.qWait(40)
        self.assertFalse(page.pending)
        self.assertTrue(page.dirty)
        self.assertTrue(page.list.item(0).text().startswith("Mint"))
        self.assertIn("Ctrl+S", self.window.statusBar().currentMessage())
        QTest.keyClick(name, Qt.Key.Key_F, Qt.KeyboardModifier.ControlModifier)
        self.assertTrue(page.search.hasFocus())
        QTest.keyClicks(page.search, "Min")
        page.tabs.setCurrentIndex(2)
        page.duplicate_button.click()
        self.assertEqual(page.tabs.currentIndex(), 0)
        self.assertEqual(page.list.count(), 2)
        self.assertEqual(name.selectedText(), name.text())
        self.assertTrue(name.hasFocus())
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "keyboard.json"
            with patch.object(QFileDialog, "getSaveFileName", return_value=(str(target), "")):
                QTest.keyClick(name, Qt.Key.Key_S, Qt.KeyboardModifier.ControlModifier)
                QTest.qWait(50)
            self.assertTrue(target.is_file())
            self.assertFalse(page.dirty)
            self.assertIn("Mint Copy", target.read_text(encoding="utf-8"))

    def test_button_contrast(self):
        from PySide6.QtCore import QPoint
        from PySide6.QtTest import QTest
        from tools.map_editor.qt.commands import available
        from contrast import ratio

        def check(button, state):
            rendered = button.grab().toImage()
            color = rendered.pixelColor(round(8 * rendered.devicePixelRatio()), rendered.height() // 2)
            ink = button.palette().buttonText().color()
            with self.subTest(button=button.text(), state=state):
                self.assertGreaterEqual(ratio(ink.getRgb(), color.getRgb()), 4.5)

        def exercise(button):
            QTest.mouseMove(self.window, QPoint(2, 2))
            button.clearFocus()
            check(button, "normal")
            QTest.mouseMove(button, button.rect().center())
            check(button, "hover")
            button.setFocus()
            check(button, "focus")
            button.setDown(True)
            check(button, "pressed")
            button.setDown(False)
            button.setEnabled(False)
            check(button, "disabled")
            button.setEnabled(True)

        exercise(self.page.connect_game_button)
        next(a for name, _, a in available(self.window) if name == "Items").trigger()
        for _ in range(120):
            QTest.qWait(30)
            if self.window.stack.currentWidget() is not self.page:
                break
        page = self.window.stack.currentWidget()
        page.add_button.click()
        QTest.qWait(50)
        for button in (page.add_button, page.duplicate_button, page.delete_button, page.apply_button):
            exercise(button)
        page.undo()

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
