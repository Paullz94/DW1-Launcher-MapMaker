"""Presentation layer for the existing launcher controls."""
from pathlib import Path
import tkinter as tk
from tkinter import ttk

from . import ui_style as base
from .wine_paths import enable_wine_paths

enable_wine_paths()

ART = Path(__file__).parent / "island"
COLORS = base.COLORS
COLORS.update(window="#0e191b", panel="#162628", panel_alt="#1c3133", border="#334c4b",
              text="#f2f7ff", muted="#bdcfc9", accent="#7de1b0", accent_dark="#245246",
              hero="#0d2125", gold="#ffca55")


def configure_launcher_style(root):
    base.configure_launcher_style(root)
    style = ttk.Style(root)
    face = "Segoe UI" if root.tk.call("tk", "windowingsystem") == "win32" else "DejaVu Sans"
    root.island_font = face
    for name in ("Muted.TLabel", "PanelMuted.TLabel", "Launcher.Treeview",
                 "Launcher.Treeview.Heading", "ModSearch.TEntry", "Launcher.TCombobox"):
        style.configure(name, font=(face, -14))
    style.layout("Card.TFrame", style.layout("Panel.TFrame"))
    style.configure("Card.TFrame", background=COLORS["panel"], borderwidth=0)
    style.layout("Detail.TFrame", style.layout("Panel.TFrame"))
    style.configure("Detail.TFrame", background=COLORS["panel_alt"], borderwidth=0)
    style.configure("Section.TLabel", font=(face, -20, "bold"))
    style.configure("Launcher.Treeview", rowheight=36)
    style.configure("Launcher.TCombobox", padding=7)
    style.map("Launcher.TCombobox", bordercolor=[("focus", COLORS["accent"])])
    style.map("Launcher.Treeview", bordercolor=[("focus", COLORS["accent"])])
    style.map("Launcher.TCombobox", background=[("active", "#31564e"), ("readonly", COLORS["panel_alt"])])
    root.option_add("*TCombobox*Listbox.font", (face, -14))
    style.configure("Island.TLabel", font=(face, -14), background=COLORS["panel"], foreground=COLORS["muted"])
    # The images must live as long as Tk's style elements.
    root.island_images = pics = {key: tk.PhotoImage(master=root, file=str(ART / (key + ".png")))
                                 for key in ("rect-basic", "rect-hover", "rect-accent", "rect-accent-hover",
                                             "border-basic", "border-accent-hover")}
    for name in ("Accent", "Editor", "LibraryAction", "Quiet", "PanelQuiet", "Footer"):
        primary = name == "Accent"
        element = "Island" + name + ".border"
        style.element_create(element, "image", pics["rect-accent" if primary else "rect-basic"],
                             ("disabled", pics["border-basic"]), ("pressed", pics["border-basic"]),
                             ("focus", pics["border-accent-hover"]), ("active", pics["rect-accent-hover" if primary else "rect-hover"]),
                             border=4, sticky="nsew", width=1, height=1)
        key = name + ".TButton"
        style.layout(key, [(element, {"sticky": "nsew", "children": [
            ("Button.padding", {"sticky": "nsew", "children": [
                ("Button.label", {"sticky": "nsew"})]})]})])
        size = 13 if name == "Footer" else 14
        height = 10 if name in ("Accent", "Editor") else (4 if name == "Footer" else 6)
        style.configure(key, padding=(16, height), font=(face, -size, "bold"), anchor="center", width=0)
        surface = "hero" if name in ("Editor", "Accent") else (
            "panel" if name in ("PanelQuiet", "LibraryAction") else "window")
        style.map(key, background=[("", COLORS[surface])], foreground=[
            ("disabled", "#a7b6b0"), ("pressed", "#ffffff"),
            ("focus", "#93f7bf"), ("!disabled", "#ffffff")])


class LauncherHero(base.LauncherHero):
    def __init__(self, parent, art):
        super().__init__(parent, art)
        self.configure(height=226)
        face = self.winfo_toplevel().island_font
        self.create_text(34, 24, text="DW1    /    GAME LAUNCHER", anchor="nw",
                         font=(face, -13, "bold"), fill=COLORS["accent"])
        self.itemconfigure(self._title, font=(face, -40, "bold"), fill=COLORS["text"], anchor="nw")
        self.itemconfigure(self._status, font=(face, -15), fill=COLORS["muted"], anchor="nw")

    def _position_copy(self):
        self.coords(self._title, 32, 46)
        self.coords(self._status, 34, 105)
        self.itemconfigure(self._status, width=max(365, int(self.winfo_width() * .42)))
        if self._button_window:
            self.coords(self._button_window, 34, 150)
            self.itemconfigure(self._button_window, anchor="nw")
        if self._extra_window:
            self.coords(self._extra_window, 46 + self._primary.winfo_reqwidth(), 150)
            self.itemconfigure(self._extra_window, anchor="nw")
        self.coords(self._progress_window, 34, 205)
        self.itemconfigure(self._progress_window, anchor="nw")


def activate_focused(event):
    # The widget binding consumes Return before any platform class binding.
    event.widget.invoke()
    return "break"


def finish(app):
    for button in (app.play_button, app.map_editor_button, app.new_profile_button,
                   app.install_mod_button, app.search_clear, app.refresh_mods_button,
                   app.choose_game_button, app.runtime_setup_button):
        button.bind("<Return>", activate_focused)
        button.bind("<KP_Enter>", activate_focused)
    app.map_editor_button.configure(style="Editor.TButton")
    app.profile_combo.configure(width=18, font=(app.root.island_font, -14))
    app.detail_text.configure(font=(app.root.island_font, -14))
    app.detail_text.tag_configure("title", font=(app.root.island_font, -19, "bold"))
    app.detail_text.tag_configure("meta", font=(app.root.island_font, -13))
    app.search_entry.configure(width=16, font=(app.root.island_font, -14))
    app.search_entry.bind("<Return>", app._focus_matching_mod)
    app.search_entry.bind("<KP_Enter>", app._focus_matching_mod)
    app.mod_tree.bind("<Escape>", app._clear_mod_search)
    app.root.bind("<Control-m>", lambda _: app.map_editor_button.invoke(), add="+")
    app.root.bind("<Control-i>", lambda _: app.install_mod_button.invoke(), add="+")
    app.root.bind("<F5>", lambda _: app.refresh_mods_button.invoke(), add="+")
    app.empty_mods_hint.configure(style="Island.TLabel", wraplength=390)
    app.status_label.configure(wraplength=470)
    app.mod_tree.bind("<Configure>", lambda event: app.empty_mods_hint.configure(
        wraplength=max(180, min(event.width - 44, 420))), add="+")
    app.root.bind("<Control-p>", lambda _: app.profile_combo.focus_set(), add="+")
    app.root.bind("<Control-n>", lambda _: app.new_profile_button.invoke(), add="+")
    app.mod_tree.heading("enabled", text="State")
    app.mod_tree.column("enabled", width=68, minwidth=60, stretch=False)
    app.mod_tree.tag_configure("enabled", foreground=COLORS["accent"])
    app.mod_tree.tag_configure("unavailable", foreground=COLORS["warning"])
    app.detail_text.tag_configure("guide", foreground=COLORS["accent"], spacing1=5, spacing3=9)
    app.detail_text.tag_configure("body", foreground=COLORS["muted"])


def profile_hint(app, entry):
    if app._busy and entry is not None and app.snapshot.mod_statuses.get(str(entry.path)) == "Checking…":
        return "Wait for the profile check to finish before changing mods."
    if app._refresh_failed:
        return "Press F5 to check the mod list again before changing it."
    if entry is not None and entry.package is None:
        return "Unavailable. Check the package details below."
    if app.snapshot.settings.selected_profile_id == "vanilla":
        return "Vanilla keeps mods off. Choose another profile or press Ctrl+N to create one."
    if entry is None:
        return "Select a mod to see its details. Use Ctrl+F to find a mod."
    selection = app.mod_tree.selection()
    if not selection:
        return ""
    state = app.mod_tree.set(selection[0], "enabled")
    return "On in this profile. Press Space to turn off." if state == "On" else (
        "Off in this profile. Press Space to turn on.")


def show_profile(app, profile):
    """Reflect a successful selection while the disc and packages are rechecked."""
    from dataclasses import replace
    previous = app.snapshot
    profiles = previous.profiles
    if not any(row.profile_id == profile.profile_id for row in profiles):
        profiles = (*profiles, profile)
    app.snapshot = replace(previous, profiles=profiles,
                           settings=replace(previous.settings, selected_profile_id=profile.profile_id),
                           mod_statuses={str(entry.path): "Checking…" for entry in previous.inventory})
    app.refresh_async()
    app._render_snapshot()


def restore_profile(app):
    current = app.snapshot.settings.selected_profile_id
    app.profile_var.set(next((label for label, key in app._profile_label_to_id.items()
                              if key == current), ""))


def choose_profile(app):
    """Tk updates the displayed label before asking the controller to save it."""
    key = app._profile_label_to_id.get(app.profile_var.get())
    profile = next((p for p in app.snapshot.profiles if p.profile_id == key), None)
    if (profile is None or app._busy or app._awaiting_game_exit
            or app.processes.is_running("game")):
        restore_profile(app)
        return
    try:
        app.controller.select_profile(key)
    except Exception as exc:
        restore_profile(app)
        app._show_error("Profile change failed", str(exc), exc)
        return
    show_profile(app, profile)
