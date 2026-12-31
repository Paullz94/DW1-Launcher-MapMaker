"""Install the Island interface into a newly extracted, verified bundle."""
from pathlib import Path
import shutil

HERE = Path(__file__).parent


def install(root):
    launcher = root / "_internal/tools/launcher"
    editor = root / "Map Maker/_internal/tools/map_editor/qt"
    for folder in (launcher, editor):
        target = folder / "island"
        target.mkdir(parents=True)
        for name in ("rect-basic.png", "rect-hover.png", "rect-accent.png", "rect-accent-hover.png",
                     "border-basic.png", "border-accent-hover.png", "Forest-LICENSE.txt"):
            shutil.copyfile(HERE / "island" / name, target / name)
    shutil.copyfile(HERE / "island_launcher.py", launcher / "island_launcher.py")
    shutil.copyfile(HERE / "wine_paths.py", launcher / "wine_paths.py")
    app = launcher / "app.py"
    source = app.read_text(encoding="utf-8")
    changes = {
        '            label = f"{profile.name} ({occurrences[profile.name]})"':
            '''            label = f"{profile.name} ({occurrences[profile.name]})"
            # Leave literal names such as "Trial (1)" available to their owners.
            while label in counts:
                occurrences[profile.name] += 1
                label = f"{profile.name} ({occurrences[profile.name]})"''',
        "command = editor_command()": "command = editor_command(self.snapshot.game)",
        "            self.mod_tree.selection_set(retained)": """            self.mod_tree.selection_set(retained)
            self.mod_tree.focus(retained[0])
            self.mod_tree.see(retained[0])""",
        "        if has_mods:\n            self._render_mod_details()": """        if has_mods and self.mod_tree.get_children():
            self._render_mod_details()
        elif has_mods:
            self.mod_detail_panel.grid_remove()
            self.mod_list_panel.grid_configure(columnspan=2, padx=0)""",
        "Clear your search to see all mods.": "Press Esc or click Clear to see all mods.",
        "        has_visible_rows = bool(self.mod_tree.get_children())": """        count = len(self.mod_tree.get_children())
        total = len(self.snapshot.inventory)
        label = f"Mod  ({count} of {total})" if terms else f"Mod  ({total})"
        self.mod_tree.heading("name", text=label)
        has_visible_rows = count > 0""",
        "from .ui_style import COLORS": "from .island_launcher import choose_profile, show_profile, profile_hint, COLORS",
        """    def _profile_selected(self, _event=None) -> None:
        if self._busy or self.processes.is_running('game'):return
        profile_id = self._profile_label_to_id.get(self.profile_var.get())
        if profile_id is None:
            return
        try:
            self.controller.select_profile(profile_id)
        except Exception as exc:
            self._show_error("Profile change failed", str(exc), exc)
            return
        self.refresh_async()""": """    def _profile_selected(self, _event=None) -> None:
        choose_profile(self)""",
        """        self.refresh_async()

    def _selected_package(self):""": """        show_profile(self, profile)

    def _selected_package(self):""",
        '                    self.snapshot = value.result()\n                except Exception as exc:':
            """                    self.snapshot = value.result()
                    self._refresh_failed = False
                except Exception as exc:
                    self._refresh_failed = True
                    from dataclasses import replace
                    self.snapshot = replace(self.snapshot, mod_statuses={
                        str(row.path): "Check failed" for row in self.snapshot.inventory
                    })""",
        "                    self.startup_profiler.mark(\"background_refresh_completed\")":
            """                    if self._refresh_failed:
                        self.status_label.configure(text="Check failed. Press F5 to retry.")
                    self.startup_profiler.mark("background_refresh_completed")""",
        "if free and(self.snapshot.game is None or self.snapshot.runtime_ready or available)":
            "if free and (self.snapshot.game is None or (not self._refresh_failed and (self.snapshot.runtime_ready or available)))",
        "    def play(self) -> None:": """    def play(self) -> None:
        if self._refresh_failed:
            self.status_label.configure(text="Check failed. Press F5 before starting the game.")
            return""",
        "    def _toggle_selected_mod(self, _event=None) -> None:": """    def _toggle_selected_mod(self, _event=None) -> None:
        if self._refresh_failed:
            self.status_label.configure(text="Check failed. Press F5 before changing mods.")
            return""",
        "        self._build_ui()": "        self._refresh_failed = False\n        self._build_ui()\n        from .island_launcher import finish\n        finish(self)",
        "Choose your Digimon World disc image.": "Select your US Digimon World disc image (.cue).",
        "The Map Editor can stay open.": "Map Maker can stay open.",
        "Click a mod to see what it adds.": "Search by name, author or version. Press Enter to select a result and Esc to clear the search.",
        '        self.detail_text.insert("end", body, ("body",))': """        self.detail_text.insert("end", profile_hint(self, entry) + "\\n", ("guide",))
        self.detail_text.insert("end", body, ("body",))""",
        '                iid=str(entry.path),\n                values=(': '                iid=str(entry.path),\n                tags=("enabled",) if package_enabled else (),\n                values=(',
        '"☑" if package_enabled else "☐"': '"On" if package_enabled else "Off"',
        'values=("!", entry.path.stem': 'tags=("unavailable",), values=("Error", entry.path.stem',
        'self.search_entry.selection_range(0, "end")': '''self.search_entry.selection_range(0, "end")
        elif not self._busy:
            self.status_label.configure(text="Install a mod with Ctrl+I before searching.")''',
        'Choose another profile to enable mods. Vanilla stays unchanged.': 'Vanilla keeps mods off. Choose a profile or create one with Ctrl+N.',
        "Choose game": "Choose disc…",
        'text=f"{event.label} closed"': 'text="Map Maker closed" if event.label == "map-editor" else f"{event.label} closed"',
        "Mod Manager": "Mod library",
        "You can play Vanilla without mods.": "Play the original game with the Vanilla profile. To use a .dw1mod file, install it and enable it in a new profile.",
        "Original game · mods off": "Vanilla  ·  Mods off",
        "Support report...": "Support report…",
        "text='Disc not selected'": "text='Ctrl+M  Map Maker     Ctrl+I  Install mod     F5  Refresh'",
        "        if has_mods:\n            self.mod_tree.configure": """        if has_mods:
            self.remove_mod_button.pack(side="left")
        else:
            self.remove_mod_button.pack_forget()
        if has_mods:
            self.mod_tree.configure""",
    }
    for old, new in changes.items():
        if source.count(old) != 1:
            raise ValueError(f"Unexpected launcher source near {old!r}")
        source = source.replace(old, new)
    source = source.replace('text="Map Editor"', 'text="Map Maker"')
    compile(source, str(app), "exec")
    app.write_text(source, encoding="utf-8")
    app.with_suffix(".pyc").unlink(missing_ok=True)
