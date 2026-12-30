"""Preserve event form ownership when the inline editor replaces its rows."""
from PySide6.QtWidgets import QPushButton, QSizePolicy
from .base_specialist_presentation import *
from . import base_specialist_presentation as original

_refine = original.refine_specialist_workspace


def refine_specialist_workspace(page):
    if type(page).__name__ != 'EventEditorPage':
        result = _refine(page)
        present_page(page)
        return result

    # The generic reflow walks QLayout.itemAt(). PySide can retain wrappers
    # for items that the event editor deletes as the selected node changes.
    # Work directly with the persistent controls, leaving dynamic rows alone.
    for button in page.findChildren(QPushButton):
        button.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        if button.text() in ('+', '−'):
            name = 'Zoom in' if button.text() == '+' else 'Zoom out'
            button.setAccessibleName(name)
            button.setToolTip(name)


original.refine_specialist_workspace = refine_specialist_workspace


HEADINGS = {
    "warps": ("Map connections", "Choose a warp to edit its destination or the area that triggers it."),
    "environment": ("Camera and light", "Open a custom room or enter an original map ID."),
    "content": ("Map data", "Open a custom room or inspect an original map by ID."),
    "RoomScriptWorkspacePage": ("Characters and events", "Open a room to edit NPCs, dialogue and interaction flows."),
    "RoomRuntimeProfilePage": ("Map behaviour and audio", "Set music in Map settings. Adjust the camera in Camera and light."),
    "RoomObjectsPage": ("Object details", "Manage Item Computers and foreground objects in a custom room."),
    "ReadinessPage": ("Check a map", "Check a built room for missing files and issues before playtesting."),
    "CustomItemsPage": ("Custom items", "Choose a category, then select New item. Save the project to keep your changes."),
    "NpcPopulationPage": ("Character projects", "Add characters and enemies here. Edit conversations in Characters and events."),
    "IslandManagerPage": ("World projects", "Add custom rooms to an island. Keep linked rooms inside the project folder."),
    "art": ("Map pictures", "Browse artwork in an extracted game folder. Original files stay unchanged."),
    "tim": ("Textures", "Browse TIM textures in an extracted game folder. Original files stay unchanged."),
    "scripts": ("Game scripts", "Open a script catalog to inspect the available scripts."),
    "ReferenceViewerPage": ("Compare map pictures", "Choose an extracted game folder to compare views and palettes."),
}

# Preserve page status messages and validation errors. Only replace known static copy.
COPY = {
    "Open a canonical Expansion Room to begin.": "Choose a custom room to start editing.",
    "Open a canonical Expansion Room project to begin. No game files are needed to edit metadata.":
        "You can edit room metadata without connecting a game disc.",
    "One room workspace for NPCs, Interaction Flows and script bindings. Changes stay in this working room until Save Changes. Private local builds are not runtime proof.":
        "Use Save Changes to keep your edits. Test the room in the game after building it.",
    "This check does not start the game or change your files. A successful file check is not proof that the room works in-game.":
        "This checks files without changing them. Test the room in the game separately.",
    "Camera, time and sound choices are design only; gameplay support is not enabled here.":
        "These settings are for planning only. They do not affect gameplay.",
    "Design metadata · not gameplay approval": "Design only. Test supported changes in the game.",
    "Advanced NPC metadata. Edit conversations in the map’s Interaction Flow; unsupported gameplay export stays blocked.":
        "Only supported character settings can be exported.",
    "Group your actual Expansion Rooms into one island. Portable room references stay inside the island project folder. A local build is authoring output, not a playable/distributable ROM.":
        "Building an island creates project files. Use the launcher to test a playable mod.",
    "Choose music in Map settings; adjust the camera in Camera & Lighting.": "",
    "Choose a route to set its destination, or edit its bounds on the map.": "",
}


def present_page(page):
    from PySide6.QtCore import Qt
    from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout, QWidget
    from .theme import action_style

    kind = type(page).__name__
    key = page.kind if kind in ("MapSpecialistPage", "ResourceBrowserPage") else kind
    target = getattr(page, "specialist_content", page)
    if key not in HEADINGS or not isinstance(target.layout(), QVBoxLayout) or hasattr(page, "island_heading"):
        return
    title, lead = HEADINGS[key]
    for label in target.findChildren(QLabel):
        text = label.text()
        if text in COPY:
            if COPY[text]:
                label.setText(COPY[text])
                label.setWordWrap(True)
                if text.startswith("Open a canonical Expansion Room project"):
                    label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
                    label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)
                else:
                    label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
            else:
                label.hide()
        elif key == "warps" and text == title:
            label.hide()
        elif text == "Vanilla Map ID":
            label.setText("Original map ID")
    if kind == "MapSpecialistPage":
        page.open_button.setText("Open room…")
        page.load_map_button.setText("Open original map")
        for button in (page.open_button, page.reload_button):
            button.setStyleSheet(action_style("QPushButton", button is page.open_button))
    elif kind == "RoomScriptWorkspacePage":
        for button in page.findChildren(QPushButton):
            if button.text() == "Open Room…":
                button.setStyleSheet(action_style("QPushButton", True))
    elif kind == "CustomItemsPage":
        configure_item_controls(page)
        combo = page.add_category
        longest = max((combo.fontMetrics().horizontalAdvance(combo.itemText(i))
                       for i in range(combo.count())), default=0)
        combo.setMinimumWidth(longest + 56)
        combo.parentWidget().setMinimumWidth(combo.minimumWidth() + page.add_button.sizeHint().width() + 28)
        page.add_button.setMinimumWidth(page.add_button.sizeHint().width())
    for button in target.findChildren(QPushButton):
        if button.text() == "Open Room…":
            button.setText("Open room…")
    heading = page.island_heading = QWidget(target)
    heading.setObjectName("islandHeading")
    heading.setStyleSheet("""
        QWidget#islandHeading {background:#0d2125; border-bottom:1px solid #34514e;}
        QLabel {background:transparent; color:#c1d5ce; font-size:13px;}
        QLabel#pageTitle {color:#f2f7ff; font-size:20px; font-weight:700;}
    """)
    row = QHBoxLayout(heading)
    row.setContentsMargins(16, 11, 16, 11)
    row.setSpacing(16)
    words = QVBoxLayout()
    words.setSpacing(3)
    text = QLabel(title)
    text.setObjectName("pageTitle")
    words.addWidget(text)
    hint = QLabel(lead)
    hint.setWordWrap(True)
    words.addWidget(hint)
    row.addLayout(words, 1)
    heading.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Maximum)
    target.layout().insertWidget(0, heading)


def configure_item_controls(page):
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QShortcut

    page.project_name.setAccessibleName("Item project name")
    page.fields["name"].setAccessibleName("Item name")
    page.list.setAccessibleName("Custom items")
    page.search.setAccessibleName("Search items")
    page.search.setPlaceholderText("Search items…  Ctrl+F")
    page.apply_button.setToolTip("Apply the current item (Ctrl+Enter)")
    page.add_button.setToolTip("Create an item in the selected category")
    page.delete_button.setAccessibleDescription("Delete the selected item from this project")

    def remember_item():
        page.previous_item_id = page.selected_id

    def start_naming():
        if page.selected_id is None or page.selected_id == getattr(page, "previous_item_id", None):
            return
        name = page.fields["name"]
        if not name.isEnabled() or page.error.text():
            return
        page.tabs.setCurrentIndex(0)
        name.setFocus()
        name.selectAll()

    for button in (page.add_button, page.duplicate_button):
        button.pressed.connect(remember_item)
        button.clicked.connect(start_naming)

    def focus_search():
        if page.search.isVisible() and page.search.isEnabled():
            page.search.setFocus()
            page.search.selectAll()

    for keys, handler in (("Ctrl+F", focus_search), ("Ctrl+Return", page.apply_button.click),
                          ("Ctrl+Enter", page.apply_button.click)):
        shortcut = QShortcut(keys, page)
        shortcut.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        shortcut.activated.connect(handler)

    page.status.connect(lambda message: explain_item_status(page, message))


def explain_item_status(page, message):
    """Keep the editor's validation results, then help correct the offending field."""
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QMainWindow

    fields = {
        "name must be non-empty text": ("name", "Enter an item name."),
        "description must be non-empty text": ("description", "Enter an item description."),
        "buy price must be an integer": ("buy_price", "Enter a whole number for the buy price."),
        "sell price must be an integer": ("sell_price", "Enter a whole number for the sell price."),
    }
    if message in fields and message == page.error.text():
        key, hint = fields[message]
        page.error.setText(hint)
        field = page.fields[key]
        if field.isEnabled() and page.isVisible():
            page.tabs.setCurrentIndex(0 if key in ("name", "description") else 1)
            field.setFocus()
            field.selectAll()
    elif message == "Item changes applied. Save to publish the project.":
        hint = "Item updated. Press Ctrl+S to save the project."
    else:
        return
    def update_status():
        window = page.window()
        if page.isVisible() and isinstance(window, QMainWindow) and window.statusBar().currentMessage() == message:
            window.statusBar().showMessage(hint, 6000)

    QTimer.singleShot(0, page, update_status)
