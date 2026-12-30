"""Keyboard operation of the original disc library using its existing selection model."""
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeySequence, QShortcut
from .base_gallery import *
from . import base_gallery as original


class VanillaGalleryPage(original.VanillaGalleryPage):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.find_map = QShortcut(QKeySequence("Ctrl+F"), self)
        self.find_map.setContext(Qt.ShortcutContext.WidgetWithChildrenShortcut)
        self.find_map.activated.connect(self._focus_search)
        self.search.installEventFilter(self)
        self.view.installEventFilter(self)

    def _focus_search(self):
        if self.browser.is_active(self):
            self.search.setFocus()
            self.search.selectAll()

    def _apply_filter(self):
        super()._apply_filter()
        if not self.browser.is_active(self) or not self.metadata_loaded:
            return
        if self.proxy.rowCount() and not self.view.currentIndex().isValid():
            self.view.setCurrentIndex(self.proxy.index(0, 0))
        total, count = self.model.rowCount(), self.proxy.rowCount()
        if total:
            self.status.emit(f"Showing {count} of {total} original maps.")

    def eventFilter(self, target, event):
        if (event.type() == QEvent.Type.KeyPress and event.modifiers() == Qt.KeyboardModifier.NoModifier
                and self.browser.is_active(self) and target in (self.search, self.view)):
            key = event.key()
            if key == Qt.Key.Key_Escape and self.search.text():
                self.search.clear()
                self._focus_search()
                return True
            enter = key in (Qt.Key.Key_Return, Qt.Key.Key_Enter)
            if enter or (target is self.search and key == Qt.Key.Key_Down):
                # Apply the final keystroke before opening, even during the debounce interval.
                if self.debounce.isActive():
                    self.debounce.stop()
                    self._apply_filter()
                index = self.view.currentIndex()
                if self.metadata_loaded and index.isValid():
                    if enter:
                        if not event.isAutoRepeat() and self.open_button.isEnabled():
                            self.open_button.click()
                    else:
                        self.view.setFocus()
                        self.view.scrollTo(index)
                return True
        return super().eventFilter(target, event)
