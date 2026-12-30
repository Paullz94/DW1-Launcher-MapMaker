"""Map library, using the shipped commands and recent-map store."""
from PySide6.QtCore import Qt, QSize, QObject, QEvent
from PySide6.QtGui import QShortcut
from PySide6.QtWidgets import QLabel, QSizePolicy, QGridLayout, QWidget
from . import base_home
from .base_home import *


class LibraryGuide(QObject):
    """Update guidance after the original page has checked the disc and task state."""

    def sync_previews(self, *_):
        page = self.parent()
        original = page.vanilla_card.art
        custom = page.expansion_card.art
        pending = page.art_tasks.busy and original.isHidden()
        height = original.height()
        page.preview_pending.setFixedHeight(height)
        page.preview_pending.setVisible(pending)
        page.room_guide.setFixedHeight(height)
        page.room_guide.setVisible((pending or not original.isHidden()) and custom.isHidden())

    def eventFilter(self, content, event):
        page = self.parent()
        if content in (page.vanilla_card.art, page.expansion_card.art) and event.type() in (
                QEvent.Type.ShowToParent, QEvent.Type.HideToParent, QEvent.Type.Resize):
            self.sync_previews()
        if event.type() == QEvent.Type.Resize and content is page:
            compact = event.size().height() < 660
            if compact != getattr(self, "compact", None):
                self.compact = compact
                page.home_content.layout().setContentsMargins(26, 13 if compact else 30, 26, 14)
        if event.type() in (QEvent.Type.Show, QEvent.Type.LayoutRequest):
            label = self.parent().next_step
            if label.text() == "Choose your Digimon World game files to get started.":
                label.setText("Choose Game files to start editing original and custom maps.")
            elif label.text() == "Create, edit and explore Digimon World maps.":
                label.setText("Browse the original game or open a custom project.")
        return False


def room_guide():
    """Reserve the preview slot for file commands until there is actual custom artwork."""
    guide = QWidget()
    guide.setObjectName("roomGuide")
    guide.setStyleSheet("""
        QWidget#roomGuide {background:#112123; border-radius:6px;}
        QLabel {color:#ebf3f1; font-size:15px;}
        QLabel#guideHeading {color:#9bbab5; font-size:13px; font-weight:700; letter-spacing:1px;}
        QLabel#guideKey {color:#83dfb1; font-weight:700;}
    """)
    grid = QGridLayout(guide)
    grid.setContentsMargins(22, 16, 22, 16)
    grid.setHorizontalSpacing(18)
    heading = QLabel("PROJECT SHORTCUTS")
    heading.setObjectName("guideHeading")
    grid.addWidget(heading, 0, 0, 1, 2)
    for row, (key, text) in enumerate((
            ("Ctrl+N", "Create a new map"),
            ("Ctrl+O", "Open or import a project"),
            ("Ctrl+S", "Save changes")), 1):
        shortcut = QLabel(key)
        shortcut.setObjectName("guideKey")
        grid.addWidget(shortcut, row, 0)
        grid.addWidget(QLabel(text), row, 1)
    grid.setColumnStretch(1, 1)
    guide.hide()
    return guide


def reference_panel(page):
    panel = QWidget()
    panel.setObjectName("reference")
    panel.setStyleSheet("""
        QWidget#reference {background:#142527; border:1px solid #2b4543;}
        QLabel {color:#cdded9; background:transparent;}
        QLabel#format {color:#ffcb60; font-weight:700;}
        QLabel#key {color:#83dfb1; font-weight:700;}
    """)
    grid = QGridLayout(panel)
    grid.setContentsMargins(19, 14, 19, 14)
    grid.setHorizontalSpacing(15)
    grid.setVerticalSpacing(8)
    for row, (token, description, key, task) in enumerate((
        (".dw1map", "Save an editable map for later.", "Ctrl+K", "Find a command"),
        (".dw1mod", "Export a playable mod for the launcher.", "Alt+G", "Choose game files"),
    )):
        for col, value in enumerate((token, description, key, task)):
            label = QLabel(value)
            if col in (0, 2):
                label.setObjectName("format" if col == 0 else "key")
            else:
                label.setWordWrap(True)
            grid.addWidget(label, row, col)
    # Qt handles both mouse and keyboard activation of the link. Look up the
    # actual menu action on demand so the same availability rules apply.
    link = page.item_link = item_link()
    link.linkActivated.connect(lambda _: open_items(page))
    grid.addWidget(link, 2, 0, 1, 4)
    grid.setColumnStretch(1, 2)
    grid.setColumnStretch(3, 1)
    return panel


def item_link():
    link = QLabel('<a href="items" style="color:#83dfb1">Create custom items</a> · No game files needed.')
    link.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
    link.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
    link.setAccessibleName("Create custom items without game files")
    link.setToolTip("Tools → Items")
    return link


def open_items(page):
    from .commands import available
    for title, _, action in available(page.window()):
        if title == "Items":
            action.trigger()
            return


def build_home(page, *, recent_store=None):
    base_home.L["max_content_width"] = 1100
    result = base_home.build_home(page, recent_store=recent_store)
    content = page.home_content
    layout = content.layout()
    layout.setContentsMargins(32, 30, 32, 26)
    eyebrow = QLabel("DIGIMON WORLD")
    eyebrow.setObjectName("eyebrow")
    layout.children()[0].insertWidget(0, eyebrow)
    page.setStyleSheet(page.styleSheet() + """
        QWidget {background:#0e191b; color:#f1f6ff;}
        QLabel {background:transparent;}
        QLabel#eyebrow {color:#79dbad; font-weight:700; font-size:12px; letter-spacing:2px;}
        QLabel#home_heading {font-size:34px; font-weight:700;}
        QFrame#home_card {background:#192b2d; border:1px solid #334c4b; border-radius:5px;}
        QLabel#home_card_title {font-size:20px; font-weight:700;}
        QLabel#muted {color:#bcd1ca; font-size:14px;}
        QListWidget {background:#162628; border:1px solid #334c4b;}
        QListWidget::item:selected {background:#295274;}
    """)
    labels = {
        'Your worlds': 'Map Maker',
        'Vanilla Maps': 'Original maps',
        'Expansion': 'Custom maps',
        'Recent Maps': 'Recent maps',
        'Recently opened maps will appear here.': 'Open a map to add it to this list.',
        'Open and edit original game maps.': 'Edit rooms from your game disc.',
        'Create and edit custom expansion rooms.': 'Build a room or open a project.',
    }
    for label in content.findChildren(QLabel):
        if label.text() in labels:
            label.setText(labels[label.text()])
    for card, icon in ((page.vanilla_card, "map"), (page.expansion_card, "cube")):
        body = card.layout().children()[0]
        body.setContentsMargins(22, 22, 22, 24)
        body.setSpacing(12)
        card.button.setIcon(base_home.editor_icon(icon, '#eaf5ff'))
        card.button.setIconSize(QSize(18, 18))
        card.button.setCursor(Qt.CursorShape.PointingHandCursor)
        card.button.setMinimumHeight(40)
        card.button.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
    page.recent_panel.setStyleSheet('QFrame#home_card {background:transparent; border:0; border-top:1px solid #334c4b;}')
    page.recent_panel.layout().setContentsMargins(0, 20, 0, 0)
    page.vanilla_button.setText('Browse original maps')
    page.open_button.setText('Open custom maps')
    page.recent_panel.layout().addWidget(reference_panel(page))
    for button, key in ((page.vanilla_button, 'Alt+1'), (page.open_button, 'Alt+2')):
        button.setShortcut(key)
        button.setAccessibleDescription(f"{button.text()} ({key})")
    page.recent_empty.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    page.recent_list.setAccessibleName("Recent maps")
    page.recent_open.setText('Open selected map')
    page.connect_game_button.setText('Game files…')
    page.connect_game_button.setToolTip('Choose a US disc image (.cue) or an extracted game folder.')
    page.connect_game_button.setMinimumHeight(40)
    page.connect_game_button.show()
    page.library_guide = LibraryGuide(page)
    page.preview_pending = QLabel("Loading map preview…")
    page.preview_pending.setAlignment(Qt.AlignmentFlag.AlignCenter)
    page.preview_pending.setObjectName("muted")
    page.preview_pending.hide()
    page.vanilla_card.layout().insertWidget(1, page.preview_pending)
    page.room_guide = room_guide()
    page.expansion_card.layout().insertWidget(1, page.room_guide)
    page.art_tasks.busy_changed.connect(page.library_guide.sync_previews)
    page.art_tasks.drained.connect(page.library_guide.sync_previews)
    page.library_guide.sync_previews()
    for card in (page.vanilla_card, page.expansion_card):
        card.art.installEventFilter(page.library_guide)
    content.installEventFilter(page.library_guide)
    page.installEventFilter(page.library_guide)
    page.files_shortcut = QShortcut("Alt+G", page)
    page.files_shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
    page.files_shortcut.activated.connect(page.connect_game_button.click)
    page.connect_game_button.setToolTip(page.connect_game_button.toolTip() + "  Alt+G")
    from .theme import action_style
    page.setStyleSheet(page.styleSheet() + action_style('QFrame#home_card QPushButton')
                       + action_style('QPushButton#primary', primary=True))
    return result
