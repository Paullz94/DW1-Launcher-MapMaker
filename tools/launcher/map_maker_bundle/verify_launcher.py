"""Exercise the unpacked launcher's real Tk widgets with a disposable library."""
from pathlib import Path
import sys
import tempfile
import time
import tkinter as tk
import traceback
import unittest

from PIL import Image, ImageTk  # Use native libraries before loading the Windows package.


class LauncherChecks(unittest.TestCase):
    def setUp(self):
        from tools.launcher import app, standalone_controller, standalone_tool_service
        self.errors = []
        self.addCleanup(self.assertEqual, self.errors, [])
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.window = tk.Tk()
        self.launcher = app.LauncherApp(
            self.window, repository_root=bundle / "Resources", user_data_root=self.home,
            controller_factory=standalone_controller.StandaloneController,
            tool_service_factory=standalone_tool_service.StandaloneNoTools)
        self.addCleanup(self.launcher.close)
        self.window.report_callback_exception = self.record_error
        self.launcher._show_error = lambda title, detail, *args: self.errors.append(f"{title} - {detail}")
        self.window.geometry("920x680")
        self.settle()

    def record_error(self, *args):
        self.errors.append("".join(traceback.format_exception(*args)))

    def settle(self):
        start = time.monotonic()
        while time.monotonic() - start < 10:
            self.window.update()
            if time.monotonic() - start > .15 and not self.launcher._busy:
                return
            time.sleep(.01)
        self.fail("Launcher did not finish refreshing")

    def test_failed_selection_restores_actual_profile(self):
        from unittest.mock import patch
        app = self.launcher
        previous = app.profile_var.get()
        profile = app.controller.create_profile("Read only")
        app.snapshot = app.controller.load_cached_snapshot()
        app._render_snapshot()
        saved = app.snapshot.settings.selected_profile_id
        app.profile_var.set(next(label for label, key in app._profile_label_to_id.items()
                                 if key == profile.profile_id))
        with patch.object(app.controller, "select_profile", side_effect=PermissionError("read only")):
            app.profile_combo.event_generate("<<ComboboxSelected>>")
        self.assertEqual(self.errors.pop(), "Profile change failed - read only")
        self.assertEqual(app.profile_var.get(), previous)
        self.assertEqual(app.controller.settings_store.load().selected_profile_id, saved)

    def test_profile_rows_during_refresh(self):
        from dataclasses import replace
        from threading import Event
        from types import SimpleNamespace
        from unittest.mock import patch
        from tools.launcher.mod_registry import ModInventoryEntry
        app = self.launcher
        profile = app.controller.create_profile("Play test")
        app.controller.set_mod_enabled(profile.profile_id, "sample", True,
                                       version="1.0.0", package_sha256="a" * 64)
        path = app.controller.paths["mods"] / "Sample.DW1mod"
        manifest = SimpleNamespace(mod_id="sample", name="Sample", description="Sample", author="Tester",
                                   version="1.0.0")
        entry = ModInventoryEntry(path, SimpleNamespace(manifest=manifest, package_sha256="a" * 64), None)
        app.snapshot = replace(app.controller.load_cached_snapshot(), inventory=(entry,))
        app._render_snapshot()
        app.mod_query.set("sample")
        app.mod_tree.selection_set(str(path))
        self.window.update()
        self.assertEqual(app.mod_tree.set(str(path), "enabled"), "Off")
        release = Event()

        def refresh():
            if not release.wait(5):
                raise TimeoutError("Test did not release background refresh")
            return replace(app.controller.load_cached_snapshot(), inventory=(entry,))

        with patch.object(app.controller, "refresh", side_effect=refresh):
            try:
                app.profile_var.set("Play test")
                app.profile_combo.event_generate("<<ComboboxSelected>>")
                self.window.update()
                self.assertTrue(app._busy)
                self.assertTrue(app.play_button.instate(["disabled"]))
                self.assertEqual(app.mods_summary.cget("text"), "1 mod enabled")
                self.assertEqual(app.mod_tree.set(str(path), "enabled"), "On")
                self.assertEqual(app.mod_tree.selection(), (str(path),))
                details = app.detail_text.get("1.0", "end")
                self.assertNotIn("Vanilla keeps mods off", details)
                self.assertNotIn("Press Space", details)
                self.assertIn("Checking…", details)
            finally:
                release.set()
                self.settle()
        self.assertEqual(app.snapshot.settings.selected_profile_id, profile.profile_id)
        self.assertIn("Press Space", app.detail_text.get("1.0", "end"))
        self.assertEqual(app.mod_query.get(), "sample")
        self.assertEqual(app.mod_tree.set(str(path), "enabled"), "On")

    def test_failed_refresh_then_retry(self):
        from unittest.mock import patch
        app = self.launcher
        profile = app.controller.create_profile("Refresh test")
        app.snapshot = app.controller.load_cached_snapshot()
        app._render_snapshot()
        with patch.object(app.controller, "refresh", side_effect=OSError("test read error")):
            app.profile_var.set("Refresh test")
            app.profile_combo.event_generate("<<ComboboxSelected>>")
            self.settle()
        self.assertEqual(self.errors.pop(), "Launcher refresh failed - test read error")
        self.assertEqual(app.snapshot.settings.selected_profile_id, profile.profile_id)
        self.assertEqual(app.profile_var.get(), "Refresh test")
        self.assertIn("F5", app.status_label.cget("text"))
        from dataclasses import replace
        app.snapshot = replace(app.snapshot, game=object(), runtime_ready=True)
        app._sync_control_states()
        self.assertTrue(app.play_button.instate(["disabled"]))
        with patch.object(app.executor, "submit") as submit:
            app.play()
            submit.assert_not_called()
        self.assertFalse(app._busy)
        self.assertTrue(app.refresh_mods_button.instate(["!disabled"]))
        app.refresh_mods_button.invoke()
        self.settle()
        self.assertFalse(app._refresh_failed)
        self.assertEqual(app.profile_var.get(), "Refresh test")

    def test_profile_names_with_literal_numbers(self):
        app = self.launcher
        names = ("Trial", "Trial", "Trial (1)", "Trial (3)", "Trial (4)", "Trial")
        created = [app.controller.create_profile(name) for name in names]
        app.snapshot = app.controller.load_cached_snapshot()
        app._render_snapshot()
        values = app.profile_combo.cget("values")
        self.assertEqual(len(values), len(set(values)))
        for p in app.snapshot.profiles:
            self.assertIn(p.profile_id, app._profile_label_to_id.values())
        for p in (created[0], created[2], created[-1]):
            label = next(k for k, v in app._profile_label_to_id.items() if v == p.profile_id)
            app.profile_var.set(label)
            app.profile_combo.event_generate("<<ComboboxSelected>>")
            self.settle()
            self.assertEqual(app.profile_var.get(), label)
            self.assertEqual(app.controller.settings_store.load().selected_profile_id, p.profile_id)

    def test_new_profile_and_busy_selection(self):
        from unittest.mock import patch
        app = self.launcher
        with patch("tools.launcher.app.simpledialog.askstring", return_value="Map tests"):
            app.create_profile()
        self.assertTrue(app._busy)
        self.assertEqual(app.profile_var.get(), "Map tests")
        actual = app.controller.settings_store.load().selected_profile_id
        self.assertEqual(app.snapshot.settings.selected_profile_id, actual)
        app.profile_var.set("Vanilla")
        app._profile_selected()
        self.assertEqual(app.profile_var.get(), "Map tests")
        self.settle()
        self.assertEqual(app.controller.settings_store.load().selected_profile_id, actual)

    def test_first_disc(self):
        import os
        from types import SimpleNamespace
        from unittest.mock import patch
        from tools.launcher.paired_editor import first_disc

        with patch.dict(os.environ, LOCALAPPDATA=str(self.home), DW1EXT_MAP_MAKER_HOME=""):
            cue = self.home / "Disc with spaces.cue"
            game = SimpleNamespace(cue_path=cue)
            self.assertEqual(first_disc(None), ())
            self.assertEqual(first_disc(game), ())
            cue.touch()
            self.assertEqual(first_disc(game), ("--game-source", str(cue)))
            with patch.dict(os.environ, DW1EXT_MAP_MAKER_HOME="custom"):
                self.assertEqual(first_disc(game), ())
            saved = self.home / "DW1Extended Map Maker/local_game_data/editor-source-folder.json"
            saved.parent.mkdir(parents=True)
            saved.touch()
            self.assertEqual(first_disc(game), ())
            saved.unlink()
            disc = saved.parent / "extracted/disc/slus_010_32/map-maker-game-source-selection.json"
            disc.parent.mkdir(parents=True)
            disc.touch()
            self.assertEqual(first_disc(game), ())

    def test_return_and_contrast(self):
        from tkinter import ttk
        from contrast import ratio
        app = self.launcher
        invoked = []
        editor = app.map_editor_button
        editor.configure(command=lambda: invoked.append("editor"))
        editor.focus_force()
        self.window.update()
        editor.event_generate("<Return>")
        self.window.update()
        self.assertEqual(invoked, ["editor"])
        editor.state(["disabled"])
        editor.event_generate("<Return>")
        self.window.update()
        self.assertEqual(invoked, ["editor"])
        style = ttk.Style(self.window)
        for key in ("Accent", "Editor", "PanelQuiet", "Quiet", "LibraryAction", "Footer"):
            basic = "rect-accent" if key == "Accent" else "rect-basic"
            hover = "rect-accent-hover" if key == "Accent" else "rect-hover"
            for states, image in (((), basic), (("active",), hover), (("focus",), "border-accent-hover"),
                                  (("pressed",), "border-basic"), (("disabled",), "border-basic")):
                surface = self.window.island_images[image]
                background = surface.get(surface.width() // 2, surface.height() // 2)
                ink = style.lookup(key + ".TButton", "foreground", state=states)
                foreground = [n / 257 for n in self.window.winfo_rgb(ink)]
                with self.subTest(button=key, state=states):
                    self.assertGreaterEqual(ratio(foreground, background), 4.5)

    def test_library_navigation(self):
        app = self.launcher
        tree = app.mod_tree
        self.assertFalse(app.remove_mod_button.winfo_ismapped())
        self.assertFalse(app.mod_detail_panel.winfo_ismapped())
        self.assertTrue(app.empty_mods_notice.winfo_ismapped())
        self.assertLessEqual(app.empty_mods_notice.winfo_width(), tree.winfo_width())
        paths = [app.controller.paths["mods"] / f"Example{i:02}.DW1mod" for i in range(40)]
        if sys.platform == "win32":
            for path in paths:
                path.write_bytes(b"invalid")
        else:
            # The bundled example verifier checks Windows-specific ZIP bytes.
            # Exercise only view state on non-Windows hosts.
            from dataclasses import replace
            from tools.launcher.mod_registry import ModInventoryEntry
            errors = tuple(ModInventoryEntry(path, None, "Invalid package") for path in paths)
            snapshot = replace(app.snapshot, inventory=errors)
            app.controller.refresh = lambda: snapshot
        app.refresh_async()
        self.settle()
        rows = tree.get_children()
        self.assertEqual(len(rows), 40)
        last = rows[-1]
        self.assertEqual(tree.set(last, "enabled"), "Error")
        tree.selection_set(last)
        app.refresh_async()
        self.settle()
        self.assertEqual(tree.focus(), last)
        self.assertTrue(tree.bbox(last))
        self.assertIn("Unavailable", app.detail_text.get("1.0", "end"))
        self.assertEqual(tree.heading("name", "text"), "Mod  (40)")
        app.mod_query.set("Example01")
        self.window.update()
        self.assertEqual(tree.heading("name", "text"), "Mod  (1 of 40)")
        app.search_entry.focus_force()
        self.window.update()
        app.search_entry.event_generate("<Return>")
        self.window.update()
        self.assertEqual(tree.selection(), (rows[1],))
        self.assertIs(tree.focus_get(), tree)
        tree.event_generate("<Escape>")
        self.window.update()
        self.assertEqual(app.mod_query.get(), "")
        self.assertEqual(tree.selection(), (rows[1],))
        app.mod_query.set("missing")
        self.window.update()
        self.assertFalse(app.mod_detail_panel.winfo_ismapped())
        self.assertTrue(app.empty_mods_notice.winfo_ismapped())
        self.assertTrue(app.remove_mod_button.instate(["disabled"]))
        app.search_clear.invoke()
        self.window.update()
        self.assertTrue(app.mod_detail_panel.winfo_ismapped())
        self.assertFalse(app.empty_mods_notice.winfo_ismapped())
        self.assertEqual(len(tree.get_children()), 40)


if __name__ == "__main__":
    bundle = Path(sys.argv.pop(1)).resolve()
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    sys.path.insert(0, str(bundle / "_internal"))
    unittest.main()
