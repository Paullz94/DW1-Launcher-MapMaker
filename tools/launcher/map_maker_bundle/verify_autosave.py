"""Private checks for the packaged autosave timer, settings and map round trips."""
from argparse import ArgumentParser
from copy import deepcopy
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import PropertyMock, patch

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (QApplication, QCheckBox, QDialog, QDialogButtonBox,
                               QLabel, QMainWindow, QMenu, QMessageBox, QSpinBox,
                               QStackedWidget, QWidget)

from verify_package import BundledModules


class AutosaveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from tools.map_editor.qt.map_autosave import MapAutosave
        home = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, DW1EXT_MAP_MAKER_HOME=home))
        win = self.win = QMainWindow()
        self.addCleanup(win.deleteLater)
        self.addCleanup(win.close)
        win.stack = QStackedWidget(win)
        win.setCentralWidget(win.stack)
        win.editor = page = QWidget()
        win.stack.addWidget(page)
        win.closing = win.editor_loading = page.editing_locked = False
        page.dirty = True
        self.calls = []
        page.autosave = lambda: self.calls.append(True) or True
        win.show()
        self.timer = MapAutosave(win)
        self.addCleanup(self.timer.timer.stop)
        self.path = self.timer.path
        self.assertIn(Path(home), self.path.parents)

    def test_popup_modal_and_retry(self):
        timer = self.timer
        menu = QMenu(self.win)
        menu.addAction("Open")
        menu.popup(self.win.pos())
        QTest.qWait(20)
        self.assertIs(self.app.activePopupWidget(), menu)
        timer._tick()
        self.assertEqual(timer.timer.interval(), 10000)
        menu.close()
        dialog = QDialog(self.win)
        dialog.setModal(True)
        dialog.show()
        timer._tick()
        dialog.close()
        self.assertEqual(self.calls, [])
        timer._tick()
        self.assertEqual(self.calls, [True])
        self.assertEqual(timer.timer.interval(), 300000)
        self.win.closing = True
        timer._tick()
        self.assertFalse(timer.timer.isActive())

    def configure(self, *, change=None, cancel=False, warning=False):
        result = []

        def click():
            dialog = self.app.activeModalWidget()
            try:
                if isinstance(dialog, QMessageBox):
                    result.append(dialog.text())
                    return
                dialog.findChild(QCheckBox).setChecked(True)
                dialog.findChild(QSpinBox).setValue(17)
                if change is not None:
                    self.path.write_bytes(change)
                if not cancel:
                    buttons = dialog.findChild(QDialogButtonBox)
                    buttons.button(QDialogButtonBox.StandardButton.Save).click()
                result.append([w.text() for w in dialog.findChildren(QLabel)] if dialog.isVisible() else [])
            finally:
                if dialog and dialog.isVisible():
                    dialog.reject()

        QTimer.singleShot(20, click)
        self.timer.configure()
        self.assertEqual(len(result), 1)
        if warning:
            self.assertIn(str(self.path), result[0])
        elif change is not None:
            self.assertTrue(any("changed elsewhere" in label for label in result[0]))
        elif not cancel:
            self.assertEqual(result[0], [])

    def test_repair_requires_save_and_persists(self):
        for data in (b'{', b' ' * 4096, b'x' * 4097, b'z' * (1024 * 1024)):
            with self.subTest(length=len(data)):
                self.path.write_bytes(data)
                self.configure(cancel=True)
                self.assertEqual(self.path.read_bytes(), data)
                self.assertFalse(self.timer.timer.isActive())
                self.configure()
                self.timer._load_settings()
                self.assertFalse(self.timer.load_error)
                self.assertTrue(self.timer.enabled)
                self.assertEqual(self.timer.minutes, 17)
                self.assertEqual(self.timer.timer.interval(), 17 * 60000)

    def test_foreign_edit_during_repair_survives(self):
        self.path.write_bytes(b' ' * 4097)
        other = b'{"schema_version":1,"minutes":2,"enabled":false}'
        self.configure(change=other)
        self.assertEqual(self.path.read_bytes(), other)
        self.timer._load_settings()
        self.assertEqual(self.timer.minutes, 2)
        self.assertFalse(self.timer.enabled)

    def test_oversized_input_and_directory_untouched(self):
        big = b'!' * (1024 * 1024 + 1)
        self.path.write_bytes(big)
        self.configure(warning=True)
        self.assertEqual(self.path.read_bytes(), big)
        self.path.unlink()
        self.path.mkdir()
        self.configure(warning=True)
        self.assertTrue(self.path.is_dir())
        self.assertFalse(self.timer.timer.isActive())

    def test_link_untouched(self):
        target = self.path.with_name("other.json")
        target.write_bytes(b'x' * 4097)
        try:
            self.path.symlink_to(target)
        except OSError as error:
            self.skipTest(str(error))
        self.configure(warning=True)
        self.assertTrue(self.path.is_symlink())
        self.assertEqual(target.read_bytes(), b'x' * 4097)
        self.assertFalse(self.timer.enabled)


def map_test(root, report, custom):
    from tools.map_editor.qt import expansion_interaction_proof as expansion
    from tools.map_editor.qt import vanilla_interaction_proof as vanilla
    from tools.map_editor.qt.interaction_proof_support import require

    def publish(proof, page):
        proof.awaiting_save = True
        proof.phase = "waiting_for_autosave"
        timer = proof.window.autosave
        require(page.dirty and page.controller.dirty and timer.timer.isActive(), "Missing edits")
        proof.saved = deepcopy(page.document.npc_project if custom else page.workspace.project)
        if not custom:
            for obj, name in ((page.item_spawn_tool, "pending"),
                              (page.asset_comparison, "pending_fields"),
                              (page.asset_comparison.colors, "pending")):
                draft = (patch.object(type(obj), name, new_callable=PropertyMock, return_value=True)
                         if isinstance(getattr(type(obj), name, None), property)
                         else patch.object(obj, name, True))
                with draft:
                    timer._tick()
                    require(page.dirty and timer.timer.interval() == 10000, "Saved pending draft")
                proof.checks.append(f"deferred_{type(obj).__name__}_{name}")
        menu = QMenu(proof.window)
        menu.addAction("Test")
        menu.popup(proof.window.pos())
        QTest.qWait(20)
        require(QApplication.activePopupWidget() is menu, "Missing popup")
        timer._tick()
        menu.close()
        require(page.dirty and not getattr(page, "save_pending", False)
                and timer.timer.interval() == 10000, "Saved with popup open")
        proof.checks.append("deferred_with_menu_open")
        loop = QEventLoop()
        waiter = QTimer()
        waiter.timeout.connect(lambda: loop.quit() if proof.result or not page.dirty else None)
        waiter.start(20)
        QTimer.singleShot(60000, loop, loop.quit)
        timer.timer.start(1)
        loop.exec()
        waiter.stop()
        require(not page.dirty and not proof.alerts and timer.timer.interval() == 300000,
                "Timer did not save the modified project")
        proof.checks.append("timer_saved_without_manual_save")
        # Simulate another editor touching only a temporary project. A stale
        # background write must preserve both versions and the undo history.
        metadata = (proof.fixture.parent / expansion.NPC_PROJECT_FILENAME if custom
                    else page.workspace.project_path)
        original = metadata.read_bytes()
        foreign = original + b"\n"
        proof.window.undo_action.trigger()
        require(page.dirty, "Undo after autosave did not restore an editable change")
        local = deepcopy(page.controller.snapshot())
        status = []
        page.status.connect(status.append)
        metadata.write_bytes(foreign)
        wait = QEventLoop()
        done = QTimer()

        def check_status():
            if proof.result or (status and not getattr(page, "save_pending", False)
                                and any(s.startswith("Autosave failed") for s in status)):
                wait.quit()
            elif not getattr(page, "save_pending", False) and not any(
                    s.startswith("Autosaving") for s in status):
                timer._tick()

        done.timeout.connect(check_status)
        done.start(100)
        QTimer.singleShot(30000, wait, wait.quit)
        wait.exec()
        done.stop()
        require(not getattr(page, "save_pending", False) and page.dirty and not proof.alerts
                and metadata.read_bytes() == foreign and page.controller.snapshot() == local
                and any(s.startswith("Autosave failed") for s in status),
                "Stale autosave lost changes or did not report failure")
        metadata.write_bytes(original)
        proof.window.redo_action.trigger()
        require(not page.dirty, "Redo did not recover the saved version")
        proof.checks.append("autosave_conflict_preserves_both_versions_and_history")
        proof.awaiting_save = False
        proof.phase = "reopen"
        require(proof.window.open_expansion(proof.fixture) if custom
                else proof.window.open_vanilla(proof.map_id), "Router refused reopen")

    def reopened(proof, page):
        actual = page.document.npc_project if custom else page.workspace.project
        require(not page.dirty and actual == proof.saved, "Autosaved project changed")
        proof.checks.append("autosave_exact_after_reopen")
        proof.phase = "closing"
        proof.finish(None)

    if custom:
        cls, run = expansion.ExpansionInteractionProof, expansion.run_expansion_interaction_proof
    else:
        cls, run = vanilla.VanillaInteractionProof, vanilla.run_vanilla_interaction_proof
    with patch.object(cls, "publish", publish), patch.object(cls, "reopened", reopened):
        result = run(report, filesystem_root=root)
    data = json.loads(report.read_bytes())
    print(data["status"], data["checks"], data.get("reason", ""))
    require(data["game_source_inputs_unchanged"] and data["closed_after_task_drain"]
            and "autosave_exact_after_reopen" in data["checks"], "Incomplete test")
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("--filesystem", type=Path)
    parser.add_argument("--map", choices=["original", "custom"])
    args = parser.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    if args.map:
        if not args.filesystem:
            parser.error("--map requires --filesystem")
        with tempfile.TemporaryDirectory() as home:
            os.environ["DW1EXT_MAP_MAKER_HOME"] = home
            sys.exit(map_test(args.filesystem.resolve(strict=True), Path(home) / "autosave-proof.json",
                              args.map == "custom"))
    unittest.main(argv=[sys.argv[0], "-v"])
