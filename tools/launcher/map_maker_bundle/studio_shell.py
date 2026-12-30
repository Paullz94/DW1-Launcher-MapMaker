"""Keep page-owned actions out of the lifetime of the main window."""
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMenu

from .base_studio_shell import *
from . import base_studio_shell as original


class _StudioMenu(QMenu):
    def insertAction(self, before, action):
        # PySide 6.9 retains a wrapper for each singular insertion even
        # after removeAction. The list overload borrows the page's actions.
        self.insertActions(before, [action])

    def addSeparator(self):
        # Keep ownership with the menu while the separator is visible.
        # Chrome.sync removes it and schedules deleteLater on page changes.
        separator = QAction(self)
        separator.setSeparator(True)
        self.addAction(separator)
        return separator


original.QMenu = _StudioMenu
