"""Desktop controls shared by the map canvas, inspectors and file dialogs."""
from PySide6.QtCore import QEvent, QObject, Qt, QTimer, Slot
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication, QDialog, QLabel, QPushButton
from .base_theme import *
from . import base_theme


class SetupStyle(QObject):
    def __init__(self, application):
        super().__init__(application)
        self._closed_maps = 0
        self._refresh = QTimer(self)
        self._refresh.setSingleShot(True)
        self._refresh.timeout.connect(self._refresh_between_maps)

    @Slot()
    def map_closed(self):
        self._closed_maps += 1
        if self._closed_maps >= 10:
            # Let Qt finish deleting the page and its child controls first.
            self._refresh.start(0)

    @Slot()
    def _refresh_between_maps(self):
        app = QApplication.instance()
        if (app is None or app.closingDown() or app.activeModalWidget()
                or app.activePopupWidget() or not app.styleSheet()):
            return
        windows = [w for w in app.topLevelWidgets() if type(w).__name__ == "MapMakerWindow"]
        if not windows or any(w.closing or w.editor is not None or w.editor_loading
                              or w.retired_editors for w in windows):
            return
        # Qt 6.9 can retain style rules for destroyed combo boxes and their
        # popup views. Refresh the application style's caches without changing
        # the sheet or forcing every widget to receive a StyleChange event.
        style = app.style()
        style.unpolish(app)
        style.polish(app)
        self._closed_maps = 0

    def eventFilter(self, obj, event):
        if event.type() == QEvent.Type.Show and type(obj).__name__ == "MapMakerWindow" and hasattr(obj, "studio"):
            from .commands import install
            install(obj)
        if event.type() != QEvent.Type.Show or not isinstance(obj, QDialog):
            return False
        if obj.property("pairedSetup"):
            return False
        if type(obj).__name__ == "MapExportDialog" and obj.isWindow():
            obj.setProperty("pairedSetup", True)
            height = min(420, obj.screen().availableGeometry().height() - 70)
            obj.resize(obj.width(), max(obj.height(), height))
            return False
        if type(obj).__name__ in ("NodeEditDialog", "EventTemplateDialog") and obj.isWindow():
            obj.setProperty("pairedSetup", True)
            obj.layout().setContentsMargins(18, 16, 18, 16)
            obj.layout().setSpacing(10)
            screen = obj.screen().availableGeometry()
            obj.resize(min(640, screen.width() - 40), min(660, screen.height() - 80))
            for label in obj.findChildren(QLabel):
                if label.text() == "Advanced source metadata. Invalid or disconnected flows are rejected.":
                    label.setText("Connect every step and fix any errors before saving.")
                elif label.text() == "Choose a starting flow. Edit it anytime.":
                    label.setText("Choose an event template")
                    label.setStyleSheet("font-size:19px; font-weight:700;")
            for button in obj.findChildren(QPushButton):
                if button.text() in ("Done", "Create Event"):
                    button.setStyleSheet(action_style("QPushButton", True))
        if obj.windowTitle() == "Game files":
            obj.setProperty("pairedSetup", True)
            obj.setStyleSheet(obj.styleSheet() + """
                QDialog, QScrollArea, QScrollArea > QWidget > QWidget {background:#162628;}
                QLabel#home_card_title {font-size:21px; font-weight:600; color:#f1f5f9;}
                QLabel#muted {color:#b4c2cf;}
            """)
            disconnected = False
            for label in obj.findChildren(QLabel):
                if label.text() == 'Game files':
                    label.setText('Connect your game')
                elif label.text().startswith('Import your Digimon World (USA) CUE/BIN for game testing'):
                    label.setText('For editing and playtesting, select the US disc image (.cue). Keep its .bin files in the same folder.')
                elif label.text() in ('Connect your game files before editing a map.', 'Game not configured'):
                    disconnected = True
                    label.setText('Your original files stay unchanged.')
            window = obj.parentWidget()
            offline = disconnected and hasattr(window, "start") and window.stack.currentWidget() is window.start
            for button in obj.findChildren(QPushButton):
                if button.text() == 'Close' and offline:
                    button.setText('Continue to Map Maker')
                elif button.text() == 'Import CUE/BIN':
                    button.setText('Select disc (.cue)…')
                elif button.text() == 'Choose Game Folder…':
                    button.setText('Open extracted folder…')
                    layout = button.parentWidget().layout()
                    layout.setSpacing(13)
                    hint = QLabel("For editing only, choose an extracted game folder.")
                    hint.setWordWrap(True)
                    layout.insertWidget(layout.indexOf(button), hint)
                    if offline:
                        add_offline_route(obj, window, layout, button)
            obj.setStyleSheet(obj.styleSheet() + action_style("QPushButton") + action_style("QPushButton#primary", True))
            obj.resize(560, 394 if offline else 368)
        return False



def add_offline_route(dialog, window, layout, folder):
    from .home import item_link, open_items
    from PySide6.QtWidgets import QDialogButtonBox

    box = dialog.findChild(QDialogButtonBox)
    close = box.button(QDialogButtonBox.StandardButton.Close) if box else None
    if not close:
        return

    def choose_items():
        if not close.isEnabled() or not folder.isEnabled():
            return
        close.click()
        if not dialog.isVisible():
            # Let the original setup handler finish before changing workspaces.
            QTimer.singleShot(0, window, lambda: open_items(window.start)
                              if window.stack.currentWidget() is window.start else None)

    link = item_link()
    link.setObjectName("offlineItems")
    link.setContentsMargins(0, 8, 0, 0)
    link.linkActivated.connect(choose_items)
    layout.insertWidget(layout.indexOf(folder) + 1, link)


def action_style(selector, primary=False):
    """Keep control semantics and text in Qt. Use the supplied nine-slice artwork."""
    def state(suffix, image, ink):
        return f"""
        {selector}{suffix} {{
            background:transparent; color:{ink}; border-radius:0;
            border-width:4px; border-style:solid; border-color:transparent;
            border-image:url(island:{image}.png) 4 4 4 4 stretch stretch;
        }}"""
    return (f"{selector} {{padding:5px 17px; font-weight:600;}}"
            + state('', 'rect-accent' if primary else 'rect-basic', '#ffffff')
            + state(':hover', 'rect-accent-hover' if primary else 'rect-hover', '#ffffff')
            + state(':focus', 'border-accent-hover', '#93f7bf')
            + state(':pressed', 'border-basic', '#ffffff')
            + state(':disabled', 'border-basic', '#a7b6b0'))


def apply_theme(application):
    from pathlib import Path
    from PySide6.QtCore import QDir
    QDir.setSearchPaths('island', [str(Path(__file__).parent / 'island')])
    if hasattr(application, '_paired_setup'):
        return
    base_theme.apply_theme(application)
    application._paired_setup = SetupStyle(application)
    application.installEventFilter(application._paired_setup)
    font = next((f for f in ('Segoe UI', 'DejaVu Sans', 'Arial') if f in QFontDatabase.families()), 'sans-serif')
    application.setStyleSheet(application.styleSheet() + """
        QWidget {font-family:'%s';}
        QMainWindow, QDialog, QWidget:window {background:#0e191b;}
        QDockWidget, QFrame#panel, QToolBar, QStatusBar, QTabWidget::pane {
            background:#162628; border:1px solid #324a48;}
        QStatusBar::item {border:0;}
        QMenu {padding:5px; background:#162628; border:1px solid #415d7e;}
        QMenu::item {padding:7px 30px 7px 13px;}
        QMenu::item:selected, QMenuBar::item:selected, QToolButton:hover {background:#294668;}
        QToolButton:checked, QTabBar::tab:selected {background:#204963; color:#88f5ed; border-bottom:2px solid #4ddacc;}
        QLabel#muted {color:#b4c6de;}
        QScrollArea, QScrollArea > QWidget > QWidget {background:#162628;}
        QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox, QPlainTextEdit, QTextEdit, QListWidget, QTreeWidget {
            background:#101e20; color:#f1f6ff; border:1px solid #3b5853;
            selection-background-color:#335e8c; selection-color:white;}
        QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus,
        QToolButton:focus, QListView:focus, QTreeView:focus {border:1px solid #65dfda;}
        QScrollBar::handle {background:#4a6382; border-radius:4px;}
        QScrollBar::handle:hover {background:#738eac;}
        QToolTip {background:#203654; color:white; padding:5px; border:1px solid #547395;}
    """ % font + action_style('QPushButton') + action_style('QPushButton#primary', True)
        + action_style('QPushButton#quietAction') + action_style('QPushButton#editorPrimary', True))
