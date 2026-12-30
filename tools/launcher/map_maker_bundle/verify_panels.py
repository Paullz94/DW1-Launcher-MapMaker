"""Private Qt check for map shortcuts, command search and layout restoration."""
from argparse import ArgumentParser
import os
from pathlib import Path
import sys
import tempfile

from verify_package import BundledModules


def run(root, report):
    from PySide6.QtCore import Qt, QTimer
    from PySide6.QtTest import QTest
    from PySide6.QtWidgets import QApplication
    from tools.map_editor.qt.commands import CommandSearch, available
    from tools.map_editor.qt.layout_persistence_proof import (
        LayoutPersistenceProof, page_task_scopes, require, run_private_map_interaction_proof,
    )

    class PanelTest(LayoutPersistenceProof):
        started_keys = False
        stage = 0

        def exercise(self):
            page = self.window.editor
            if (self.started_keys or self.result or not page or self.window.editor_loading
                    or any(scope.busy for scope in page_task_scopes(page))):
                return
            self.started_keys = True
            self.window.hide()
            self.window.setAttribute(Qt.WidgetAttribute.WA_DontShowOnScreen, False)
            self.window.show()
            self.window.activateWindow()
            page.view.setFocus()
            QTimer.singleShot(300, self, self.step_keys)

        def step_keys(self):
            if self.result:
                return
            page = self.window.editor
            try:
                scene, inspector = [(True, True), (False, True), (False, False),
                                    (True, False), (True, True)][self.stage]
                actual = (page.scene_panel.isVisible(), page.inspector_panel.isVisible())
                require(actual == (scene, inspector), f"Unexpected panel state at step {self.stage}: {actual}")
                width = page.view.viewport().width()
                require(width >= 390, "Map too narrow")
                if not scene and not inspector:
                    require(width >= page.width() - 10, "Closed panels still occupy space")
                if self.stage == 4:
                    self.checks.append("panel_keys_and_command_search_restore_map")
                    return super().exercise()
                if self.stage == 3:
                    QTimer.singleShot(150, self, self.choose_reset)
                key = (Qt.Key.Key_1, Qt.Key.Key_2, Qt.Key.Key_1, Qt.Key.Key_K)[self.stage]
                QTest.keyClick(page.view, key, Qt.KeyboardModifier.ControlModifier)
                self.stage += 1
                QTimer.singleShot(220, self, self.step_keys)
            except Exception as error:
                self.fail(error)

        def choose_reset(self):
            dialog = QApplication.activeModalWidget()
            try:
                require(isinstance(dialog, CommandSearch), "Ctrl+K did not open command search")
                actions = self.window.editor.presentation
                entries = [action for _, path, action in available(self.window) if path == "Panels"]
                for action in (actions.show_scene, actions.show_inspector, actions.pin, actions.reset):
                    require(entries.count(action) == 1, "Missing or duplicate panel command")
                QTest.keyClicks(dialog.query, "reset layout")
                require(dialog.matches and dialog.matches[0] is actions.reset, "Wrong reset command")
                QTest.keyClick(dialog.query, Qt.Key.Key_Return)
            except Exception as error:
                if dialog:
                    dialog.reject()
                self.fail(error)

    return run_private_map_interaction_proof(
        report, filesystem_root=root, map_id=0,
        build_proof=lambda window, projects, loop: PanelTest(window, projects, loop),
    )


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("filesystem", type=Path)
    args = parser.parse_args()
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    with tempfile.TemporaryDirectory() as home:
        os.environ["DW1EXT_MAP_MAKER_HOME"] = home
        result = run(args.filesystem.resolve(strict=True), Path(home) / "panels.json")
        print((Path(home) / "panels.json").read_text(encoding="utf-8-sig"))
        sys.exit(result)
