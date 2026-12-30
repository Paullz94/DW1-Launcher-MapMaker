"""Check progress and cancellation in the trusted Play panel without starting a game."""
import os
from pathlib import Path
import sys
import unittest

from verify_package import BundledModules


class ProgressChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from tools.map_editor.qt.preparation_progress import PreparationProgress
        self.time = 123.0
        self.p = PreparationProgress(clock=lambda: self.time)
        self.p.begin()
        self.addCleanup(self.p.deleteLater)
        self.addCleanup(self.p.finish, "Complete")

    def send(self, message):
        self.time += 10
        self.p.update_status(message)

    def test_counts_survive_warnings_and_heartbeat(self):
        for prefix in ("", "Preparing game support · "):
            self.p.begin()
            first = prefix + "native runtime build · "
            self.send(first + "10s · [20/24] Building C object")
            self.send(first + "20s · |     ^~~~~~")
            message = first + "20s · |     ^~~~~~ · 574s · last output 5s ago · Details: build.log"
            self.send(message)
            self.assertEqual(self.p.bar.maximum(), 24)
            self.assertEqual(self.p.bar.value(), 20)
            self.assertIn("last reported 20 of 24", self.p.phase.text())
            self.assertIn(message, self.p.details.toPlainText())
            self.assertIn("0:20", self.p.activity_label.text())
            self.time += 3
            self.p.tick()
            self.assertIn("Last message 3s ago", self.p.activity_label.text())
            self.send(first + "30s · [22/24] Linking")
            self.assertEqual(self.p.bar.value(), 22)
            self.assertNotIn("last reported", self.p.phase.text())
            self.assertNotIn("0:20", self.p.activity_label.text())

    def test_new_build_and_other_stages_clear_counts(self):
        for stage in ("native runtime build · 0s · Waiting for build output",
                      "runtime final build", "Checking prepared files", "Starting your test…"):
            self.send("native runtime build · 30s · [18/20] Building")
            self.send(stage)
            self.assertEqual(self.p.bar.maximum(), 0)
            self.assertNotIn("18", self.p.phase.text())
        self.send("Preparing support files · 2 of 13")
        self.assertEqual((self.p.bar.value(), self.p.bar.maximum()), (2, 13))
        self.send("native runtime build · 20s · |     ^~~~~~")
        self.assertEqual(self.p.bar.maximum(), 0)

    def test_waiting_time_and_stage_titles(self):
        self.send("Using the prepared test files.")
        self.send("Checking quick-start files…")
        self.assertEqual(self.p.title.text(), "Checking the test save")
        self.assertNotIn("No rebuild", self.p.hint.text())
        self.send("Checking your game for the separate build…")
        self.time += 60
        self.send("Checking your game for the separate build… · 80s · last output 67s ago")
        self.assertIn("1:10", self.p.activity_label.text())
        self.assertIn("just now", self.p.activity_label.text())
        self.send("Starting your test…")
        self.assertEqual(self.p.title.text(), "Starting your test")

    def test_cancel_finish_and_retry(self):
        self.send("native runtime build · 10s · [20/24] Building")
        self.p.cancelling()
        self.send("native runtime build · 11s · [21/24] Building")
        self.assertEqual(self.p.bar.maximum(), 0)
        self.assertIn("Stopping", self.p.phase.text())
        self.assertIn("stop", self.p.activity_label.text())
        self.p.finish("Could not start", failed=True)
        self.send("Starting your test…")
        self.assertEqual(self.p.phase.text(), "Could not start")
        self.p.begin(prepare_only=True)
        self.send("native runtime build · 10s · last output 2s ago")
        self.assertEqual(self.p.bar.maximum(), 0)
        self.assertNotIn("20 of 24", self.p.phase.text())

    def test_model_count_wording(self):
        for prefix in ("Animations checked", "Enemy and NPC animations checked"):
            for count, label in ((1, "model"), (2, "models"), (11, "models")):
                message = f"{prefix} — 11 Digimon, {count} models."
                self.send(message)
                self.assertEqual(self.p.phase.text(), f"{prefix} — 11 Digimon, {count} {label}.")
                self.assertIn(message, self.p.details.toPlainText())


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(Path(sys.argv.pop(1)).resolve(strict=True)))
    unittest.main()
