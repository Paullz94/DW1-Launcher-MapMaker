"""Exercise the current warp inspector, keeping the original project and route assertions."""
from PySide6.QtWidgets import QPushButton
from .base_navigation_interaction_proof import *
from . import base_navigation_interaction_proof as original
from .map_settings_dialog import MapSettingsDialog
from ..coordinate_system import CollisionTile


class NavigationInteractionProof(original.NavigationInteractionProof):
    def double_click_warp(self, page, selection):
        # The paired Windows bundle ships QtGui and QtWidgets without QtTest.
        from PySide6.QtCore import QEvent, QPoint, QPointF, Qt
        from PySide6.QtGui import QMouseEvent
        from PySide6.QtWidgets import QApplication
        page.grid_toggle.setChecked(True)
        view = page.view
        actor = view.actors[selection]
        viewport = view.viewport()

        def hit_point():
            bounds = view.mapFromScene(actor.sceneBoundingRect()).boundingRect()
            visible = bounds.intersected(viewport.rect())
            for y in range(visible.top(), visible.bottom() + 1):
                for x in range(visible.left(), visible.right() + 1):
                    point = QPoint(x, y)
                    if next(iter(view.actors_at(view.mapToScene(point))), None) is actor:
                        return point
            raise AssertionError("Warp has no clickable geometry in the canvas")

        click(viewport, hit_point())
        require(page.selection == selection and not self.window.editor_loading,
                "Single warp click did not select only the warp")
        QApplication.processEvents()
        point = hit_point()
        for kind, buttons in ((QEvent.Type.MouseButtonDblClick, Qt.MouseButton.LeftButton),
                              (QEvent.Type.MouseButtonRelease, Qt.MouseButton.NoButton)):
            event = QMouseEvent(kind, QPointF(point), QPointF(viewport.mapToGlobal(point)),
                                Qt.MouseButton.LeftButton, buttons, Qt.KeyboardModifier.NoModifier)
            QApplication.sendEvent(viewport, event)

    def select_warp(self, page, slot):
        selection = EditorSelection("warp", slot)
        require(selection in page.scene_rows and selection in page.view.actors, "Warp marker missing")
        page.scene_tree.setCurrentItem(page.scene_rows[selection])
        arrow = page.warp_inspector.controls.arrow
        require(page.view.selection == selection and arrow.isEnabled() and arrow.isVisible(),
                "Selecting a warp did not expose its destination")
        return selection

    def author_vanilla_warps(self, page):
        self.original_project = page.workspace.project
        before = page.controller.snapshot()

        def readonly(dialog):
            require(dialog.metadata.name.isReadOnly() and not dialog.metadata.advanced.isEnabled(),
                    "Original metadata became writable")

        self.modal_form(MapSettingsDialog, page.settings_action.trigger, readonly)
        require(page.controller.snapshot() == before, "Inspecting map settings changed content")
        self.checks.append("actual_vanilla_settings_readonly_and_modal_lifetime")
        page._select(EMPTY_SELECTION)
        page._edit_arrival(CollisionTile(50, 50))
        form = page._inline_exit
        require(form is not None and form.isVisible(), "Arrival form missing")
        next(b for b in form.findChildren(QPushButton) if b.text() == "Back").click()
        require(page._inline_exit is None and page.controller.snapshot() == before, "Back changed arrival")
        self.checks.append("actual_vanilla_arrival_form_opens_and_cancels")
        self.select_warp(page, 3)
        page.warps_action.trigger()
        form = page._inline_exit
        require(form is not None and form.isVisible(), "Warp form missing")
        form.spawn.setValue(7)
        form.findChild(QPushButton, "warpBack").click()
        require(page._inline_exit is None and page.controller.snapshot() == before, "Back changed warp")
        self.checks.append("actual_vanilla_warp_form_draft_cancel")
        page.warps_action.trigger()
        form = page._inline_exit
        require(form.slot == 3, "Wrong warp selected")
        self.destination(form)
        form.change_button.click()
        require(page._inline_exit is None and len(page.workspace.project.warp_overrides) == 1,
                "Retarget failed")
        self.checks.append("actual_vanilla_warp_retarget")
        page._select(EMPTY_SELECTION)
        page.edit_warps()
        form = page._inline_exit
        for refresh in (False, True):
            if refresh:
                form.refresh()
            require(form.target.currentData() is None and form.add_button.isVisible()
                    and form.add_button.text() == "Place unlinked warp" and form.add_button.isEnabled(),
                    "An empty destination must explicitly offer an unlinked warp")
        self.destination(form)
        require(form.add_button.isEnabled(), "Place warp unavailable")
        form.add_button.click()
        require(page._inline_exit is None and len(page.workspace.project.warp_additions) == 1,
                "No new warp was committed")
        self.added = page.workspace.project.warp_additions[0]
        self.checks.append("actual_vanilla_safe_warp_add_and_selection")
        self.authored_project = page.workspace.project
        self.window.undo_action.trigger()
        require(not page.workspace.project.warp_additions and page.workspace.project.warp_overrides,
                "Undo changed earlier edit")
        self.window.redo_action.trigger()
        require(page.workspace.project == self.authored_project, "Redo did not restore both edits")
        self.checks.append("header_vanilla_warp_undo_redo")
        self.window.save_action.trigger()
        require(not page.dirty and not self.alerts, "Warp save failed")
        self.phase = "vanilla-authored-reopen"
        require(self.window.open_vanilla(0), "Cannot reopen saved map")

    @staticmethod
    def destination(form):
        form.target.setCurrentIndex(form.target.findData(256))
        form.arrival.setCurrentIndex(form.arrival.findData(0))
        require(form.target.currentData() == 256 and form.arrival.currentData() is None
                and form.add_button.text() == "Place unlinked warp",
                "Room without arrivals did not offer an unlinked warp")

    def vanilla_clean_reopen(self, page):
        require(page.workspace.project == self.original_project and not page.dirty, "Transitions changed")
        require(all(not isValid(dialog) for dialog in self.dialogs), "Retired forms still active")
        self.checks.append("actual_vanilla_warp_restore_save_and_original_reopen")
        self.select_warp(page, 3)
        self.phase = "vanilla-target"
        page.warp_inspector.controls.arrow.click()


def run_navigation_interaction_proof(report_path, *, filesystem_root):
    with patch.object(original, "NavigationInteractionProof", NavigationInteractionProof):
        return original.run_navigation_interaction_proof(report_path, filesystem_root=filesystem_root)
