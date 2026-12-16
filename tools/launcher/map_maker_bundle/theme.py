"""Desktop controls shared by the map canvas, inspectors and file dialogs."""
from PySide6.QtCore import QEvent, QObject, Qt
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QDialog, QLabel, QPushButton
from .base_theme import *
from . import base_theme


class SetupStyle(QObject):
    def eventFilter(self, obj, event):
        if (event.type() == QEvent.Type.Show and isinstance(obj, QDialog)
                and obj.windowTitle() == "Game files" and not obj.property("pairedSetup")):
            obj.setProperty("pairedSetup", True)
            obj.setStyleSheet(obj.styleSheet() + """
                QDialog, QScrollArea, QScrollArea > QWidget > QWidget {background:#18222c;}
                QLabel#home_card_title {font-size:21px; font-weight:600; color:#f1f5f9;}
                QLabel#muted {color:#b4c2cf;}
                QPushButton {padding:8px 15px; border-radius:4px;}
                QPushButton#primary {background:#58d4b0; color:#09241e; border:1px solid #58d4b0;}
                QPushButton#primary:hover {background:#82e4c4;}
            """)
            for label in obj.findChildren(QLabel):
                if label.text() == 'Game files':
                    label.setText('Connect your game')
                elif label.text().startswith('Import your Digimon World (USA) CUE/BIN for game testing'):
                    label.setText('Choose the US disc (.cue) to edit and playtest maps. Keep the .bin files alongside it. An extracted folder also works for editing.')
                elif label.text() == 'Connect your game files before editing a map.':
                    label.setText('Your original files stay unchanged.')
            for button in obj.findChildren(QPushButton):
                if button.text() == 'Import CUE/BIN':
                    button.setText('Select disc (.cue)…')
                elif button.text() == 'Choose Game Folder…':
                    button.setText('Open extracted folder…')
            obj.resize(min(530, obj.width()), min(365, obj.height()))
        return False


def apply_theme(application):
    base_theme.apply_theme(application)
    if hasattr(application, '_paired_setup'):
        return
    application._paired_setup = SetupStyle(application)
    application.installEventFilter(application._paired_setup)
    font = next((f for f in ('Segoe UI', 'DejaVu Sans', 'Arial') if f in QFontDatabase.families()), 'sans-serif')
    application.setStyleSheet(application.styleSheet() + """
        QWidget {font-family:'%s';}
        QMenu {padding:4px; background:#1b2631; border:1px solid #354450;}
        QMenu::item {padding:6px 26px 6px 12px;}
        QMenu::item:selected, QMenuBar::item:selected {background:#284942;}
        QToolButton:hover {background:#30424c;}
        QToolButton:checked {background:#23594f;}
        QLineEdit:focus, QComboBox:focus, QPushButton:focus, QToolButton:focus {border-color:#68d6bb;}
        QScrollBar::handle {background:#46596a; border-radius:4px;}
        QScrollBar::handle:hover {background:#627789;}
    """ % font)
