"""Stack the existing panels beside the map on narrow displays."""
from .base_editor_shell import *
from . import base_editor_shell as original
from PySide6.QtWidgets import QApplication, QTreeWidgetItem


class SceneRow(QTreeWidgetItem):
    # The bundled PySide retains the children returned by takeChild and
    # takeChildren. removeChild transfers ownership back to Python correctly.
    def takeChild(self, index):
        item = self.child(index)
        if item is not None:
            self.removeChild(item)
        return item

    def takeChildren(self):
        items = [self.child(index) for index in range(self.childCount())]
        for item in reversed(items):
            self.removeChild(item)
        return items


original.QTreeWidgetItem = SceneRow


class EditorShell(original.EditorShell):
    _panel_keys = False
    _rail = None
    _moving_panels = False

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        setup = getattr(QApplication.instance(), "_paired_setup", None)
        if setup is not None:
            self.destroyed.connect(setup.map_closed)

    def _stack(self):
        # The stored triplet describes a wide window. Never persist the
        # empty column or vertical sizes as horizontal panel preferences.
        previous = (self._map_panel_sizes or getattr(self, "_last_normal", None)
                    or getattr(self, "_studio_panel_sizes", None))
        if previous and 160 <= previous[0] <= 360 and 220 <= previous[2] <= 420:
            self._wide_sizes = list(previous)
        else:
            self._wide_sizes = list(super().map_panel_sizes())
        rail = self._rail = QSplitter(Qt.Orientation.Vertical)
        rail.setChildrenCollapsible(False)
        rail.setHandleWidth(5)
        rail.setObjectName("compactPanels")
        rail.setMinimumWidth(300)
        rail.setMaximumWidth(max(300, self.width() - 408))
        blank = self._placeholder = QWidget()
        scene = self.splitter.replaceWidget(0, blank)
        props = self.splitter.replaceWidget(2, rail)
        blank.hide()
        rail.addWidget(scene)
        rail.addWidget(props)
        scene.installEventFilter(self)
        props.installEventFilter(self)
        rail.setSizes([220, 350])
        self.splitter.setSizes([0, self.width() - 310, 306])
        # Flow view keeps a separate snapshot for the return to the map.
        if self._map_panel_sizes is not None:
            self._map_panel_sizes = [0, self.width() - 310, 306]

    def _unstack(self):
        rail = self._rail
        self._rail = None
        self.scene_panel.removeEventFilter(self)
        self.inspector_panel.removeEventFilter(self)
        blank = self.splitter.replaceWidget(0, self.scene_panel)
        self.splitter.replaceWidget(2, self.inspector_panel)
        blank.deleteLater()
        self._placeholder = None
        rail.deleteLater()
        if self._map_panel_sizes is not None:
            self._map_panel_sizes = list(self._wide_sizes)

    def eventFilter(self, watched, event):
        if (self._rail is not None and not self._moving_panels
                and event.type() in (QEvent.Type.ShowToParent, QEvent.Type.HideToParent)
                and watched in (self.scene_panel, self.inspector_panel)):
            self._layout_timer.start(0)
        return super().eventFilter(watched, event)

    def map_panel_sizes(self):
        if self._rail is not None:
            return list(self._wide_sizes)
        return super().map_panel_sizes()

    def set_map_panel_sizes(self, sizes):
        if self._rail is None:
            return super().set_map_panel_sizes(sizes)
        self._wide_sizes = list(sizes)
        self._rail.setSizes([220, 350])
        self.splitter.setSizes([0, self.width() - 310, 306])
        self.constrain_panels()

    def constrain_panels(self):
        if self._moving_panels:
            return
        if not self.isVisible() or not hasattr(self, "presentation"):
            if self._rail is None:
                super().constrain_panels()
            return
        self._moving_panels = True
        try:
            if not self._panel_keys:
                for action, key in ((self.presentation.show_scene, "Ctrl+1"),
                                    (self.presentation.show_inspector, "Ctrl+2")):
                    action.setShortcut(key)
                    action.setAutoRepeat(False)
                    self.map_workspace.addAction(action)
                self._panel_keys = True
            compact = self.width() < 910
            if compact != (self._rail is not None):
                scene = not self.scene_panel.isHidden()
                props = not self.inspector_panel.isHidden()
                focus = self.focusWidget()
                if compact:
                    self._stack()
                else:
                    self._unstack()
                self.scene_panel.setVisible(scene)
                self.inspector_panel.setVisible(props)
                if not compact:
                    self.splitter.setSizes(self._wide_sizes)
                    self._layout_timer.start(0)
                if focus is not None and isValid(focus) and focus.isVisible():
                    focus.setFocus(Qt.FocusReason.OtherFocusReason)
            if self._rail is not None:
                self._rail.setMaximumWidth(max(300, self.width() - 408))
                self._rail.setVisible(not (self.scene_panel.isHidden() and self.inspector_panel.isHidden()))
            else:
                super().constrain_panels()
                self._last_normal = super().map_panel_sizes()
        finally:
            self._moving_panels = False


def __getattr__(name):
    return getattr(original, name)
