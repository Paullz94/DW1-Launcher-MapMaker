"""Explain the live destination and distinguish unlinked drafts from two-way travel."""
from PySide6.QtCore import Qt, QObject, QEvent
from PySide6.QtWidgets import QLabel
from .base_warp_inspector import *
from . import base_warp_inspector as original


class _CancelSearch(QObject):
    def __init__(self, inspector):
        super().__init__(inspector.target)
        self.inspector = inspector

    def eventFilter(self, source, event):
        if (event.type() in (QEvent.Type.ShortcutOverride, QEvent.Type.KeyPress)
                and event.key() == Qt.Key.Key_Escape and self.inspector.slot is not None
                and not self.inspector.controls.locked):
            event.accept()
            if event.type() == QEvent.Type.KeyPress:
                self.inspector._cancel_search()
            return True
        return False


class WarpInspector(original.WarpInspector):
    def __init__(self, page, form, project):
        super().__init__(page, form, project)
        self.edit_on_map.setText("Show on map")
        self.route_help = QLabel()
        self.route_help.setObjectName("muted")
        self.route_help.setWordWrap(True)
        self.route_help.setTextFormat(Qt.TextFormat.PlainText)
        self.route_help.setAccessibleName("Warp connection status")
        form.addRow(self.route_help)
        form.setRowVisible(self.route_help, False)
        self.cancel_search = _CancelSearch(self)
        self.target.installEventFilter(self.cancel_search)
        self.target.lineEdit().installEventFilter(self.cancel_search)

    def bind(self, *args, **kwargs):
        previous = self.context_key
        super().bind(*args, **kwargs)
        if previous != self.context_key:
            # Give duplicate names and their map numbers room in the popup
            # while leaving the inspector and the map canvas at their widths.
            view = self.target.view()
            extra = view.verticalScrollBar().sizeHint().width() + 16
            screen = self.target.screen().availableGeometry().width()
            view.setMinimumWidth(min(view.sizeHintForColumn(0) + extra, screen // 2))

    def _cancel_search(self):
        if self.slot is not None and not self.controls.locked:
            index = self.target.findData(self.saved_target)
            if index >= 0:
                self.target.setCurrentIndex(index)
                self.target.setEditText(self.target.itemText(index))
                self._present_target()
                self._sync_action()

    def set_visible(self, visible, **kwargs):
        super().set_visible(visible, **kwargs)
        # The base constructor calls set_visible before adding the help row.
        if hasattr(self, "route_help"):
            self.form.setRowVisible(self.route_help, visible)

    def _sync_action(self, *_):
        super()._sync_action()
        if not hasattr(self, "route_help") or self.slot is None:
            return
        peer = self.controls.peer
        if self.controls.locked:
            text = "Linked both ways. Unlink removes the connection on both maps."
        elif self.target.currentIndex() < 0 or self.target.currentText() != self.target.itemText(self.target.currentIndex()):
            text = "Select a map from the list. Esc restores the saved destination."
        elif self.target.currentData() in (None, 255):
            text = ("This transition is controlled by a script." if self.target.currentData() == 255
                    else "Choose a destination. An unlinked warp is inactive in the game.")
        elif not self.controls.has_host:
            text = "Open this map in its project to link both directions."
        elif peer.currentData() is not None:
            text = ("Save the current map before linking both directions." if self.page.dirty
                    else "Link saves both maps. Check the arrival point on each side.")
        elif peer.currentText() == "Finding free warps…":
            text = "Checking the destination for available warps…"
        elif peer.count() > 1:
            text = "Choose a free warp under Arrival to link both directions."
        elif peer.toolTip() and peer.toolTip() != "Open the destination map to place a warp.":
            text = peer.toolTip()
        else:
            text = ("No free warp on the destination map. Use the arrow to open it. "
                    "Right-click the map, add an unlinked warp, save, then return here.")
        self.route_help.setText(text)
        self.action.setAccessibleDescription(text)
        self.target.setAccessibleDescription(text)
