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


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(Path(sys.argv.pop(1)).resolve(strict=True)))
    unittest.main()
