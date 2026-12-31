"""Find visible editor commands without duplicating their handlers or permissions."""
from PySide6.QtCore import Qt, QEvent
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QHeaderView, QLabel,
                               QLineEdit, QMenu, QTreeWidget, QTreeWidgetItem, QVBoxLayout)

ALIASES = {
    "game files": "disc cue bin import folder setup",
    "open or import": "load dw1map project",
    "editable map": "export dw1map project",
    "playable mod for launcher": "export dw1mod play",
    "items": "custom items equipment consumable",
    "character projects": "npc population",
    "map pictures": "art browser",
    "textures": "tim browser",
    "compare map pictures": "map reference viewer",
    "game scripts": "script bindings catalog",
    "check a map": "room readiness validation",
    "camera and light": "lighting",
    "map data": "advanced content",
    "object details": "room objects item computer foreground",
    "world projects": "island manager",
    "new map": "create room custom expansion",
    "map connections": "link exits warps travel entrance",
    "characters and events": "npcs dialogue scripts interaction flows",
    "map behaviour and audio": "room behavior music sound",
    "scene and assets": "panel sidebar tree objects",
    "inspector": "panel sidebar properties",
    "keep inspector open": "pin panel properties",
    "reset layout": "restore panels default workspace",
    "autosave": "backup automatic save",
}


def name(text):
    return text.split("\t")[0].replace("&", "").rstrip(".…")


def available(window):
    """Read the current menu tree on each opening, including nested visibility."""
    def walk(menu, path):
        for action in menu.actions():
            if not action.isVisible() or not action.isEnabled() or action.isSeparator():
                continue
            title = name(action.text())
            # With PySide 6.9 QAction.menu() can drop the Python owner of a
            # previously opened submenu. Query the menu without taking ownership.
            submenu = QMenu.menuInAction(action)
            if submenu is not None:
                yield from walk(submenu, path + [title])
            elif title and action is not window.find_command:
                yield title, "  ›  ".join(path), action
                if action is window.studio.advanced_picker:
                    yield from walk(window.studio.category_menus["Advanced"], path + [title])

    for menu in (window.studio.file, window.studio.view, window.studio.test, window.studio.tools):
        if menu.menuAction().isVisible() and menu.menuAction().isEnabled() and menu.isEnabled():
            yield from walk(menu, [name(menu.title())])

    page = window.stack.currentWidget()
    workspace = getattr(page, "map_workspace", None)
    presentation = getattr(page, "presentation", None)
    if workspace is not None and workspace.isVisible() and workspace.isEnabled():
        for key in ("panel_menu", "layers"):
            menu = getattr(presentation, key, None)
            if not menu or not menu.isEnabled() or not menu.menuAction().isVisible() or not menu.menuAction().isEnabled():
                continue
            if key == "layers" and not (presentation.bar.isVisible() and presentation.bar.isEnabled()):
                continue
            yield from walk(menu, [name(menu.title())])
    button = getattr(page, "project_actions_button", None)
    if button is not None and button.isVisible() and button.isEnabled():
        heading = getattr(page, "island_heading", None)
        title = heading.findChild(QLabel, "pageTitle") if heading else None
        path = [title.text(), "Project"] if title else ["Project"]
        yield from walk(page.project_actions_menu, path)


class CommandSearch(QDialog):
    def __init__(self, window):
        super().__init__(window)
        self.setWindowTitle("Find a command")
        self.setObjectName("islandSearch")
        self.resize(min(750, window.width() - 42), min(485, window.height() - 48))
        self.setStyleSheet("""
            QDialog#islandSearch {background:#0e191b;}
            QLineEdit {font-size:16px; padding:10px;}
            QTreeWidget {background:#162628; border:0; outline:0;}
            QTreeWidget::item {padding:8px 4px; border-bottom:1px solid #29413e;}
            QTreeWidget::item:selected {background:#205346; color:white;}
            QTreeWidget::item:hover:!selected {background:#21443d;}
            QHeaderView::section {background:#0e191b; color:#83dfb1; padding:7px; border:0;}
            QLabel {color:#bed6cd;}
        """)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 18, 18, 14)
        self.query = QLineEdit()
        self.query.setAccessibleName("Find a command")
        self.query.setPlaceholderText("Search by task, menu or shortcut")
        self.query.setClearButtonEnabled(True)
        self.results = QTreeWidget()
        self.results.setAccessibleName("Available commands")
        self.results.setHeaderLabels(["Command", "Menu", "Shortcut"])
        self.results.setRootIsDecorated(False)
        self.results.setUniformRowHeights(True)
        self.results.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.results.header().setStretchLastSection(False)
        for column in (0, 1):
            self.results.header().setSectionResizeMode(column, QHeaderView.ResizeMode.Stretch)
        self.results.setColumnWidth(2, 95)
        self.help = QLabel()
        self.help.setWordWrap(True)
        for widget in (self.query, self.results, self.help):
            layout.addWidget(widget)
        self.window_owner = window
        self.matches = []
        self.query.textChanged.connect(self.filter)
        self.query.returnPressed.connect(self.choose)
        self.query.installEventFilter(self)
        self.results.itemClicked.connect(self.choose)
        self.results.itemActivated.connect(self.choose)
        self.filter("")
        self.query.setFocus()

    def filter(self, text):
        terms = text.casefold().split()
        query = " ".join(terms)
        shortcut_query = query.replace(" ", "")
        self.results.clear()
        self.matches.clear()
        # Keep menu order for equally good matches. Direct title or path
        # matches beat aliases such as "project" on the generic import action.
        # Menus can be rebuilt by background tasks while this dialog is open.
        groups = ([], [], [], [], [])
        for title, path, action in available(self.window_owner):
            shortcut = action.shortcut().toString()
            fields = f"{title} {path} {shortcut}".casefold()
            aliases = ALIASES.get(title.casefold(), "")
            if query == title.casefold() or (shortcut and shortcut_query == shortcut.casefold()):
                group = groups[0]
            elif title.casefold().startswith(query):
                group = groups[1]
            elif all(word in title.casefold() for word in terms):
                group = groups[2]
            elif all(word in fields for word in terms):
                group = groups[3]
            elif all(word in fields or word in aliases for word in terms):
                group = groups[4]
            else:
                continue
            group.append((title, path, shortcut, action))
        for group in groups:
            for title, path, shortcut, action in group:
                self.matches.append(action)
                row = QTreeWidgetItem(self.results, [title, path, shortcut])
                row.setToolTip(0, title)
                row.setToolTip(1, path)
        if self.matches:
            self.results.setCurrentItem(self.results.topLevelItem(0))
            self.results.scrollToTop()
            self.help.setText("↑ ↓  Select      Enter  Run command      Esc  Close")
        else:
            self.help.setText("No matches here. Try a shorter search or open a map for more tools.")

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.KeyPress and event.key() in (Qt.Key.Key_Down, Qt.Key.Key_Up):
            delta = 1 if event.key() == Qt.Key.Key_Down else -1
            index = self.results.indexOfTopLevelItem(self.results.currentItem()) + delta
            if 0 <= index < len(self.matches):
                self.results.setCurrentItem(self.results.topLevelItem(index))
            return True
        return False

    def choose(self, *_):
        index = self.results.indexOfTopLevelItem(self.results.currentItem())
        if self.isVisible() and 0 <= index < len(self.matches):
            selected = self.matches[index]
            row = self.results.currentItem()
            for title, path, action in available(self.window_owner):
                if action is selected and title == row.text(0) and path == row.text(1):
                    self.selected = selected
                    self.accept()
                    return
            self.filter(self.query.text())
            self.help.setText("That command is no longer available. Review the updated results.")


def search(window):
    dialog = CommandSearch(window)
    try:
        if dialog.exec() == QDialog.DialogCode.Accepted:
            for _, _, action in available(window):
                if action is getattr(dialog, "selected", None):
                    action.trigger()
                    break
    finally:
        dialog.deleteLater()


def install(window):
    if hasattr(window, "find_command"):
        return
    menu = window.studio.tools
    for route, _, route_action in window.studio.gallery_buttons:
        if route in ("vanilla", "expansion"):
            route_action.setIconText("Original" if route == "vanilla" else "Custom")
            route_action.setToolTip("Original maps (Vanilla)" if route == "vanilla" else "Custom maps (Expansion)")
    action = window.find_command = QAction("Find a command…", window)
    action.setShortcut("Ctrl+K")
    action.setIconText("Find…")
    action.setToolTip("Find a command (Ctrl+K)")
    window.addAction(action)
    # The native toolbar owns its layout, overflow handling and controls.
    window.studio.header.addAction(action)
    find_control = window.studio.header.widgetForAction(action)
    find_control.setFocusPolicy(Qt.FocusPolicy.TabFocus)
    find_control.setAccessibleName("Find a command")
    find_control.setAccessibleDescription("Ctrl+K")
    menu.insertAction(menu.actions()[0], action)
    action.triggered.connect(lambda: search(window))
