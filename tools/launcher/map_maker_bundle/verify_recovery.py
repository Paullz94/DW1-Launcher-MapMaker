"""Regression cases for Play after a launcher rebuild. No game files needed."""
import json
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

from verify_package import BundledModules


class PlayRecovery(unittest.TestCase):
    def setUp(self):
        from tools.map_editor import workbench_recovery as recovery
        self.module = recovery
        from tools.map_editor import editor_build_process_job as jobs
        self.enterContext(patch.object(jobs, "current_process_identity", return_value={"pid": 42}))
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name).resolve()
        source, root = base / "scaffold", base / "editor-workbench"
        self.root, self.source, self.home = root, source, base / "editor"
        self.home.mkdir()
        (self.home / "card.mcd").write_bytes(b"untouched")
        root.mkdir()
        source.mkdir()
        for name in recovery.work.SOURCE_DIRECTORIES:
            (source / name).mkdir()
        for name in (*recovery.work.SOURCE_FILES, "runtime-bootstrap.json"):
            (source / name).write_bytes(b"original")
        plan = recovery.work.plan_workbench_copy(source, root)
        # Creating a tiny synthetic fixture must also work on a nearly full test host.
        self.fixture_space = Mock(return_value=SimpleNamespace(free=4 << 30))
        recovery.work.prepare_workbench_copy(plan, disk_usage=self.fixture_space)
        self.archive = base / (".previous-play-" + plan.fingerprint[:16])
        for name in (".owner.lock", ".publication.lock"):
            (root / name).write_bytes(b"0")
        builds = {}
        for profile, slot, digit in (("baseline", "baseline", "a"), ("session", "maps", "b")):
            folder = root / "published" / slot / (digit * 24)
            for path in (folder, root / "untrusted" / (digit * 24)):
                path.mkdir(parents=True)
                (path / recovery.check.BUILD_MANIFEST).write_bytes(b"test")
            builds["editor-test-" + profile] = dict(
                root=str(folder), build_id=digit * 64,
                compiler_manifest_sha256=recovery.check._sha(folder / recovery.check.BUILD_MANIFEST))
        self.state = dict(schema_version=1, kind="editor_workbench_compiled_checkpoint",
                          status="READY_NOT_RUNTIME_PROVEN", source_fingerprint=plan.fingerprint,
                          editor_home=str(self.home), published=builds,
                          inventory=recovery.check._snapshot(root / "scaffold"))
        self.write_state()
        (source / "game.toml").write_bytes(b"rebuilt")
        self.cache = self.enterContext(patch.object(recovery.check.BuildService,
                                                     "_load_verified_cache", return_value={"ok": True}))
        self.space = self.enterContext(patch.object(recovery.shutil, "disk_usage",
                                                    return_value=SimpleNamespace(free=4 << 30)))

    def write_state(self):
        (self.root / self.module.check.CHECKPOINT).write_text(json.dumps(self.state))

    def recover(self, verify=lambda: None):
        self.module.preserve_stale_build(self.source, self.home, lambda message: None, verify)

    @staticmethod
    def contents(root):
        return {p.relative_to(root): p.read_bytes() for p in root.rglob("*") if p.is_file()}

    def denied(self, exception=ValueError, **kwargs):
        before = self.contents(self.root)
        with self.assertRaises(exception):
            self.recover(**kwargs)
        self.assertEqual(self.contents(self.root), before)
        self.assertTrue(self.root.is_dir())

    def test_preserve_and_prepare_again(self):
        before = self.contents(self.root)
        self.recover()
        self.assertFalse(self.root.exists())
        self.assertEqual(self.contents(self.archive), before)
        self.assertEqual(self.cache.call_count, 4)
        work = self.module.work
        work.prepare_workbench_copy(work.plan_workbench_copy(self.source, self.root), disk_usage=self.fixture_space)
        self.assertEqual((self.root / "scaffold/game.toml").read_bytes(), b"rebuilt")
        self.assertEqual((self.home / "card.mcd").read_bytes(), b"untouched")

    def test_current_build(self):
        (self.source / "game.toml").write_bytes(b"original")
        self.recover()
        self.cache.assert_not_called()
        self.assertFalse(self.archive.exists())

    def test_different_bootstrap(self):
        (self.source / "runtime-bootstrap.json").write_bytes(b"different engine")
        self.recover()
        self.assertFalse(self.archive.exists())

    def test_foreign_home(self):
        self.state["editor_home"] = "elsewhere"
        self.write_state()
        self.denied()

    def test_build_in_progress(self):
        (self.root / "build-incomplete.json").write_text("{}")
        self.denied()

    def test_unknown_files(self):
        (self.root / "notes.txt").write_text("keep")
        self.denied()

    def test_modified_workspace(self):
        (self.root / "scaffold/game.toml").write_text("local edits")
        self.denied()

    def test_unverified_cache(self):
        self.cache.return_value = None
        self.denied()

    def test_busy_build(self):
        with self.module.work.kernel_file_lock(self.root / ".owner.lock", busy_message="busy"):
            self.denied()

    def test_low_disk_space(self):
        self.space.return_value.free = 2 << 30
        self.denied()

    def test_changed_map_space_before_compilation(self):
        before = self.contents(self.root)
        self.space.return_value.free = (2 << 30) - 1
        check = self.module.check
        with patch.object(check, "saved_package_cache_miss", return_value=True) as original:
            with self.module.handle_launcher_rebuilds():
                with self.assertRaisesRegex(ValueError, "Not enough space"):
                    check.saved_package_cache_miss(self.root, self.state, object())
            self.assertIs(check.saved_package_cache_miss, original)
        self.assertEqual(self.contents(self.root), before)

    def test_space_preflight_keeps_cache_hits(self):
        self.space.return_value.free = 0
        check = self.module.check
        with patch.object(check, "saved_package_cache_miss", return_value=False):
            with self.module.handle_launcher_rebuilds():
                self.assertFalse(check.saved_package_cache_miss(self.root, self.state, object()))
                self.space.assert_not_called()

    def test_space_preflight_defers_when_ambiguous(self):
        check = self.module.check
        with patch.object(check, "saved_package_cache_miss", return_value=True):
            with self.module.handle_launcher_rebuilds():
                self.space.return_value.free = 2 << 30
                self.assertTrue(check.saved_package_cache_miss(self.root, self.state, object()))
                self.space.return_value.free = 1
                (self.root / "published" / "maps" / ("c" * 24)).mkdir()
                self.assertTrue(check.saved_package_cache_miss(self.root, self.state, object()))
                self.space.side_effect = OSError("no measurement")
                self.assertTrue(check.saved_package_cache_miss(self.root, self.state, object()))

    def test_archive_collision(self):
        self.archive.mkdir()
        (self.archive / "keep").touch()
        self.denied()
        self.assertTrue((self.archive / "keep").exists())

    def test_cancel_before_move(self):
        self.denied(InterruptedError, verify=Mock(side_effect=[None, InterruptedError()]))

    def test_worker_scope(self):
        from tools.map_editor import editor_build_worker_request as worker
        request = SimpleNamespace(verify=Mock())
        controller = SimpleNamespace(paths={"runtime_scaffold": self.source})
        snapshot = SimpleNamespace(component_root=self.home)
        original = SimpleNamespace(root=self.source)
        with patch.object(worker, "_prepare_isolated_editor_test_pair") as prepare, \
                patch.object(self.module, "preserve_stale_build") as preserve:
            with self.module.handle_launcher_rebuilds():
                call = worker._prepare_isolated_editor_test_pair
                for flags in ({"reuse_only": True}, {"_private_enemy_build": True},
                              {"_private_scene_build": True}):
                    call(request, controller, snapshot, original, None, home=self.home,
                         progress=print, **flags)
                preserve.assert_not_called()
                for flags in ({}, {"_private_parent_build": True}):
                    call(request, controller, snapshot, original, None, home=self.home,
                         progress=print, **flags)
                self.assertEqual(preserve.call_count, 2)
                self.assertEqual(prepare.call_count, 5)
            self.assertIs(worker._prepare_isolated_editor_test_pair, prepare)

    def test_source_changes_during_inspection(self):
        def changed(*args):
            (self.source / "game.toml").write_bytes(b"second rebuild")
            return {"verified": True}
        self.cache.side_effect = changed
        self.denied()

    def test_wrong_profile_path(self):
        self.state["published"]["editor-test-session"]["root"] = str(self.home)
        self.write_state()
        self.denied()

    def test_first_free_id_after_install(self):
        from tools.map_editor.qt.application_interaction_proof import first_available
        self.assertEqual(first_available(set()), 256)
        self.assertEqual(first_available({256}), 257)
        self.assertEqual(first_available({256, 258, 259}), 257)
        self.assertEqual(first_available({256, 257, 259}), 258)

    def test_move_failure(self):
        with patch.object(self.module.os, "rename", side_effect=PermissionError()):
            self.denied(PermissionError)
        self.assertFalse(self.archive.exists())



class PlayFeedback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        import os
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def test_space_message(self):
        from tools.map_editor.qt import test_start_feedback as feedback
        self.assertIs(feedback.show_test_start_error.__globals__["test_start_error_box"],
                      feedback.test_start_error_box)
        for cause in feedback._MESSAGES:
            for prefix in ("", "Test Room could not start (exit 2). ",
                           "Test Room could not start (exit 2).\r\n"):
                details = prefix + cause + "\nDetails: test log"
                box = feedback.test_start_error_box(None, ValueError(details))
                self.assertIn("disk space", box.text())
                self.assertIn("2 GiB", box.informativeText())
                self.assertIn("unchanged", box.informativeText())
                self.assertEqual(box.detailedText().splitlines(), details.splitlines())
                box.deleteLater()

    def test_secondary_message_does_not_replace_error(self):
        from tools.map_editor.qt import test_start_feedback as feedback
        details = ("Test Room could not start (exit 2). The game stopped while loading this map.\n"
                   "Not enough space to publish the prepared output.")
        box = feedback.test_start_error_box(None, ValueError(details))
        self.assertIn("game stopped", box.text())
        self.assertEqual(box.detailedText().splitlines(), details.splitlines())
        box.deleteLater()


if __name__ == "__main__":
    sys.meta_path.insert(0, BundledModules(Path(sys.argv.pop(1)).resolve()))
    unittest.main()
