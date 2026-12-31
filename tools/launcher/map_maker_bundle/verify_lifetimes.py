"""Check the menu and row lifetimes used by the trusted editor, without game data."""
import gc
import os
from pathlib import Path
import sys
import unittest
import weakref

from verify_package import BundledModules


class Lifetimes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def released(self, refs):
        from PySide6.QtCore import QCoreApplication, QEvent
        QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        self.app.processEvents()
        gc.collect()
        self.assertEqual(sum(r() is not None for r in refs), 0)

    def test_search_survives_menu_rebuild_and_revalidates_selection(self):
        from types import SimpleNamespace
        from PySide6.QtCore import QEvent
        from PySide6.QtWidgets import QMainWindow, QMenu, QStackedWidget
        from tools.map_editor.qt.commands import CommandSearch

        window = QMainWindow()
        self.addCleanup(window.deleteLater)
        window.resize(900, 600)
        window.stack = QStackedWidget(window)
        window.find_command = None
        menus = {key: QMenu(key.title(), window) for key in ("file", "view", "test", "tools")}
        window.studio = SimpleNamespace(advanced_picker=None, **menus)
        menu = menus["tools"]
        menu.addAction("Autosave")
        save = menu.addAction("Save Changes")
        save.setShortcut("Ctrl+S")
        dialog = CommandSearch(window)
        self.addCleanup(dialog.close)
        dialog.show()
        dialog.query.setText("save")
        self.assertIs(dialog.matches[0], save)
        dialog.query.setText("Ctrl + S")
        self.assertEqual(dialog.matches, [save])
        menu.clear()
        self.app.sendPostedEvents(None, QEvent.Type.DeferredDelete)
        replacement = menu.addAction("Save Changes")
        replacement.setShortcut("Ctrl+S")
        dialog.choose()
        self.assertTrue(dialog.isVisible())
        self.assertEqual(dialog.matches, [replacement])
        replacement.setText("Save as copy")
        dialog.choose()
        self.assertTrue(dialog.isVisible())
        replacement.setEnabled(False)
        dialog.choose()
        self.assertTrue(dialog.isVisible())
        self.assertEqual(dialog.matches, [])
        replacement.setEnabled(True)
        dialog.query.setText("copy")
        dialog.choose()
        self.assertIs(dialog.selected, replacement)
        self.assertFalse(dialog.isVisible())

    def test_artwork_survives_menu_lookup_and_close(self):
        from types import SimpleNamespace
        from PySide6.QtCore import QTimer
        from PySide6.QtWidgets import QMenu, QPushButton, QToolBar
        from tools.map_editor.qt import commands, studio_shell
        from tools.map_editor.qt.foreground_wizard_interaction_proof import ForegroundWizardInteractionProof

        def cycle():
            bar = QToolBar()
            layers = studio_shell.original.LayerMenu("Layers", bar)
            foreground = QPushButton("Foreground artwork", bar)
            foreground.setCheckable(True)
            foreground.hide()
            artwork = studio_shell.original.LayerMenu("Artwork", layers)
            studio_shell.original.button_alias(artwork, foreground, foreground.text())
            layers.addMenu(artwork)
            ref = weakref.ref(artwork)
            del artwork
            menus = [QMenu(s, bar) for s in ("File", "View", "Test", "Tools")]
            presentation = SimpleNamespace(bar=bar, layers=layers)
            page = SimpleNamespace(presentation=presentation, map_workspace=bar)
            studio = SimpleNamespace(file=menus[0], view=menus[1], test=menus[2],
                                     tools=menus[3], advanced_picker=None)
            window = SimpleNamespace(studio=studio, find_command=None,
                                     stack=SimpleNamespace(currentWidget=lambda: page))
            bar.editor = page
            page.background_toggle = None
            page.foreground_toggle = foreground
            proof = SimpleNamespace(poll=QTimer(bar), window=bar, result=None)
            bar.show()
            self.app.processEvents()

            def toggle():
                _, path, action = next(row for row in commands.available(window)
                                       if row[0] == "Foreground artwork")
                self.assertIn("Artwork", path)
                action.trigger()

            try:
                for expected in (True, False):
                    ForegroundWizardInteractionProof.button(proof, foreground)
                    gc.collect()
                    self.assertIsNotNone(ref())
                    self.assertEqual(foreground.isChecked(), expected)
                for expected in (True, False):
                    toggle()
                    gc.collect()
                    self.assertIsNotNone(ref())
                    self.assertEqual(foreground.isChecked(), expected)
                foreground.setEnabled(False)
                self.assertFalse(any(row[0] == foreground.text() for row in commands.available(window)))
                foreground.setEnabled(True)
                bar.hide()
                self.assertFalse(any(row[0] == foreground.text() for row in commands.available(window)))
                return ref
            finally:
                bar.deleteLater()

        for _ in range(10):
            self.released([cycle()])

    def test_dynamic_menu_actions(self):
        from PySide6.QtWidgets import QMenu
        from tools.map_editor.qt import studio_shell
        menu = getattr(studio_shell, "original", studio_shell).QMenu("Tools")
        self.addCleanup(menu.deleteLater)
        fixed = menu.addAction("Fixed")
        refs = []
        calls = []
        for index in range(50):
            page = QMenu("Page")
            action = page.addAction(str(index))
            action.triggered.connect(lambda checked=False, i=index: calls.append(i))
            menu.insertAction(fixed, action)
            self.assertIs(action.parent(), page)
            self.assertEqual(menu.actions(), [action, fixed])
            action.trigger()
            menu.removeAction(action)
            self.assertEqual(menu.actions(), [fixed])
            refs.append(weakref.ref(action))
            page.deleteLater()
            del page, action
        self.assertEqual(calls, list(range(50)))
        self.released(refs)

    def test_dynamic_separators(self):
        from tools.map_editor.qt import studio_shell
        menu = getattr(studio_shell, "original", studio_shell).QMenu("Test")
        self.addCleanup(menu.deleteLater)
        refs = []
        for _ in range(50):
            separator = menu.addSeparator()
            self.assertTrue(separator.isSeparator())
            self.assertIs(separator.parent(), menu)
            self.assertEqual(menu.actions(), [separator])
            menu.removeAction(separator)
            refs.append(weakref.ref(separator))
            separator.deleteLater()
            del separator
        self.released(refs)

    def test_catalogue_placeholder_and_move(self):
        from PySide6.QtWidgets import QTreeWidget
        from tools.map_editor.qt import scene_asset_catalog
        row = getattr(scene_asset_catalog, "original", scene_asset_catalog).QTreeWidgetItem
        tree = QTreeWidget()
        self.addCleanup(tree.deleteLater)
        source, target = row(tree, ["Source"]), row(tree, ["Target"])
        self.assertIsNone(source.takeChild(0))
        refs = []
        for _ in range(50):
            item = row(source, ["Loading"])
            refs.append(weakref.ref(item))
            self.assertIs(source.takeChild(0), item)
            self.assertIsNone(item.parent())
            self.assertIsNone(item.treeWidget())
            target.addChild(item)
            self.assertIs(target.child(0), item)
            self.assertIs(item.treeWidget(), tree)
            self.assertIs(target.takeChild(0), item)
            del item
        self.released(refs)

    def test_scene_refresh(self):
        from PySide6.QtCore import Qt
        from PySide6.QtWidgets import QTreeWidget
        from tools.map_editor.qt import editor_shell
        row = editor_shell.original.QTreeWidgetItem
        tree = QTreeWidget()
        self.addCleanup(tree.deleteLater)
        group = row(tree, ["Warps"])
        self.assertEqual(group.takeChildren(), [])
        refs = []
        for index in range(50):
            entry = row(group, [str(index)])
            entry.setData(0, Qt.ItemDataRole.UserRole, index)
            refs.append(weakref.ref(entry))
        del entry
        detached = group.takeChildren()
        self.assertEqual(group.childCount(), 0)
        self.assertTrue(all(v.parent() is None for v in detached))
        self.assertEqual([v.data(0, Qt.ItemDataRole.UserRole) for v in detached], list(range(50)))
        group.addChildren(detached)
        self.assertEqual(group.takeChildren(), detached)
        del detached
        self.released(refs)

    def test_style_refresh_only_between_maps(self):
        from PySide6.QtTest import QTest
        from PySide6.QtWidgets import QMainWindow, QTreeWidget, QTreeWidgetItem
        from tools.map_editor.qt import theme

        class MapMakerWindow(QMainWindow):
            editor = None
            closing = False
            editor_loading = False
            retired_editors = ()

        theme.apply_theme(self.app)
        setup = self.app._paired_setup
        window = MapMakerWindow()
        self.addCleanup(window.deleteLater)
        rows = QTreeWidget(window)
        window.setCentralWidget(rows)
        for i in range(100):
            QTreeWidgetItem(rows, [f"Room {i}"])
        window.show()
        rows.setCurrentItem(rows.topLevelItem(75))
        rows.scrollToItem(rows.currentItem())
        QTest.qWait(50)

        def state():
            return (window.grab().toImage(), rows.currentIndex().row(), rows.verticalScrollBar().value(),
                    window.palette(), window.font(), self.app.styleSheet(), window.focusWidget())

        before = state()
        self.assertGreater(before[2], 0)
        for _ in range(9):
            setup.map_closed()
        self.assertFalse(setup._refresh.isActive())
        for field, busy in (("editor", object()), ("editor_loading", True),
                            ("retired_editors", (object(),)), ("closing", True)):
            setattr(window, field, busy)
            setup.map_closed()
            QTest.qWait(20)
            self.assertFalse(setup._refresh.isActive())
            self.assertGreaterEqual(setup._closed_maps, 10)
            delattr(window, field)
        setup.map_closed()
        QTest.qWait(20)
        self.assertEqual(setup._closed_maps, 0)
        self.assertEqual(state(), before)


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(Path(sys.argv.pop(1)).resolve(strict=True)))
    unittest.main()
