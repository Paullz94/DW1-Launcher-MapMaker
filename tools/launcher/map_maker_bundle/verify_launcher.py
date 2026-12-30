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
