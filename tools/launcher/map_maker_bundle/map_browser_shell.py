"""Presentation of the shared Original / Custom library. Preserve native loading and previews."""
from PySide6.QtCore import Qt
from .base_map_browser_shell import *
from . import base_map_browser_shell as original
from tools.launcher.wine_paths import enable_wine_paths

# Exit checks also stage packages before the export dialog is opened.
enable_wine_paths()

_MISSING_US = "missing USA executable:"
_LOAD_ERROR = "Map list could not be loaded. Check your game files and try Refresh."


class MapBrowserShell(original.MapBrowserShell):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from .theme import action_style

        self.root.setStyleSheet(self.root.styleSheet() + """
            QWidget {background:#0e191b; color:#f1f6ff;}
            QLabel {background:transparent;}
            QLabel#browser_subtitle, QLabel#browser_info, QLabel#muted {color:#bcd1ca;}
            QFrame#mapPreviewPanel {background:#192b2d; border:1px solid #334c4b; border-radius:5px;}
            QWidget#browser_content {background:#192b2d;}
            QListView, QGraphicsView {background:#101e20; border:1px solid #334c4b; border-radius:4px;}
            QSplitter::handle {background:#334c4b;}
            QComboBox, QLineEdit {background:#192b2d; border:1px solid #3b5853; border-radius:4px;}
            QComboBox:focus, QLineEdit:focus {border:1px solid #65dfda;}
        """ + action_style("QPushButton") + action_style("QPushButton#primary", True)
            + action_style("QPushButton#editorPrimary", True)
            + 'QPushButton[menuButton="true"] {padding-right:30px;}')
        self.subtitle.linkActivated.connect(self._choose_files)

    def _choose_files(self, target):
        from .commands import available
        window = self.root.window()
        if target != "game-files" or not hasattr(window, "find_command"):
            return
        if self.active_page is not window.gallery or window.stack.currentWidget() is not window.gallery:
            return
        for title, _, action in available(window):
            if title == "Game files":
                action.trigger()
                return

    def _update_library(self, page):
        if not self.is_active(page):
            return
        config = self.configurations[page]
        # The base loader uses the original title as an internal mode identifier.
        # Only the display text is localized to match the home page.
        title = config["title"]
        if title == "Expansion":
            self.title.setText("Custom maps")
        elif title == "Vanilla Maps":
            self.title.setText("Original maps")
        self.search.setAccessibleName(self.title.text() + " search")
        self.filter.setAccessibleName(self.title.text() + " filter")
        self.view.setAccessibleName(self.title.text() + " results")
        self.search.setToolTip("Ctrl+F to search. Press Down to browse, Enter to open or Esc to clear."
                               if title == "Vanilla Maps" else "")
        failed = title == "Vanilla Maps" and config["subtitle"] == _LOAD_ERROR
        if failed:
            self.subtitle.setTextFormat(Qt.TextFormat.RichText)
            self.subtitle.setText('To see maps from your disc, <a style="color:#83dfb1" href="game-files">'
                                  'choose your game files</a>.')
            self.subtitle.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
            self.subtitle.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            self.name.setText("Maps unavailable")
            self.badge.setText("Not loaded")
            if self.error.text().startswith(_MISSING_US):
                self.error.setToolTip(self.error.text())
                self.error.setText("Select the US disc image (.cue) or an extracted folder containing SLUS_010.32.")
        elif self.subtitle.textFormat() == Qt.TextFormat.RichText:
            self.subtitle.setTextFormat(Qt.TextFormat.PlainText)
            self.subtitle.setTextInteractionFlags(Qt.TextInteractionFlag.NoTextInteraction)
            self.subtitle.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            self.subtitle.setText(config["subtitle"])
        if title == "Vanilla Maps" and not failed:
            if not page.metadata_loaded and config["subtitle"].startswith("Loading"):
                self.name.setText("Loading maps…")
                self.badge.setText("Reading game files")
            elif page.metadata_loaded:
                if page.proxy.rowCount():
                    self.subtitle.setText("Ctrl+F to search  ·  ↓ to browse  ·  Enter to open")
                elif page.search.text():
                    self.subtitle.setText("Press Esc to clear your search or try a different filter.")
                else:
                    self.subtitle.setText(config["subtitle"])

    def activate(self, page):
        super().activate(page)
        self._update_library(page)

    def set_subtitle(self, page, text):
        super().set_subtitle(page, text)
        self._update_library(page)

    def show_empty_selection(self, page, **kwargs):
        super().show_empty_selection(page, **kwargs)
        self._update_library(page)

    def publish_feedback(self, page, *, override=None):
        super().publish_feedback(page, override=override)
        self._update_library(page)
