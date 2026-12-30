"""Verify the selectable Freezeland view and the exact foreground filename."""
from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from PySide6.QtWidgets import QGraphicsView, QMenu, QWizard
from .base_foreground_wizard_interaction_proof import *
from . import base_foreground_wizard_interaction_proof as original


class ForegroundWizardInteractionProof(original.ForegroundWizardInteractionProof):
    def fail(self, error):
        if isinstance(error, Exception) and not str(error):
            import traceback
            frames = traceback.extract_tb(error.__traceback__)
            if frames:
                last = frames[-1]
                error = ValueError(f"{type(error).__name__} in {last.name} at line {last.lineno}")
        super().fail(error)

    def button(self, control):
        page = self.window.editor
        if not page or control not in (getattr(page, "background_toggle", None),
                                       getattr(page, "foreground_toggle", None)) or control.isVisible():
            return super().button(control)
        layers = page.presentation.layers
        title = "Background artwork" if control is page.background_toggle else "Foreground artwork"
        menus = layers.findChildren(QMenu)
        artwork = next((m for m in menus if m.title() == "Artwork" and m.menuAction() in layers.actions()), None)
        if artwork is None:
            labels = [a.text() for a in layers.actions()]
            raise ValueError(f"Missing Layers > Artwork for {title}. Found {labels} and {[m.title() for m in menus]}.")
        action = next((a for a in artwork.actions() if a.text() == title), None)
        require(action and action.isEnabled() and action.isVisible(), f"{title} is unavailable.")
        polling = self.poll.isActive()
        self.poll.stop()
        try:
            layers.popup(self.window.mapToGlobal(QPoint(40, 90)))
            QApplication.processEvents()
            entry = layers.actionGeometry(artwork.menuAction())
            require(not entry.isEmpty() and QMenu.menuInAction(artwork.menuAction()) is artwork,
                    "Artwork submenu has no visible entry.")
            artwork.popup(layers.mapToGlobal(entry.topRight()))
            QApplication.processEvents()
            area = artwork.actionGeometry(action)
            require(not area.isEmpty(), f"Missing menu geometry for {title}.")
            click(artwork, area.center())
        finally:
            artwork.hide()
            layers.hide()
            if polling and not self.result:
                self.poll.start()

    def advance(self):
        if self.phase != "review" or self.result or self.awaiting_save:
            return super().advance()
        try:
            wizard = self.wizard
            if any(scope.busy for scope in wizard.task_scopes):
                return
            plan = wizard.plan
            require(plan is not None, wizard.feedback.text())
            require(wizard.currentId() == wizard.review_id, "The review page was skipped.")
            preview = wizard.review_preview
            require(not isinstance(preview, QGraphicsView) and not preview.pixmap().isNull(),
                    "Review should show a static map image.")
            require(preview.width() > 0 and preview.height() > 0 and plan.preview_geometry is not None,
                    "The review image or its geometry is missing.")
            self.review_geometry = plan.preview_geometry
            expected = self.upper_path if self.cases[self.case_index][2] else None
            if expected:
                self.check_prepared_image(wizard, expected)
            else:
                require(plan.imported_foreground is None, "A cleared foreground was still in the plan.")
            label = expected.name if expected else "None"
            require(f"Foreground: {label}" in wizard.summary.text(),
                    "Review does not show the selected foreground filename.")
            self.profile = plan.creation_profile
            self.selected_ground_style = plan.ground_style
            wizard.grab().save(str(self.output / f"wizard-{self.case_index}-review.png"))
            self.phase = "creating"
            self.button(wizard.button(QWizard.WizardButton.FinishButton))
        except Exception as error:
            self.fail(error)


    def inspect_created(self, page):
        name, imported, upper, camera, _ = self.cases[self.case_index]
        from ..visual_project_io import load_visual_project
        from ..build_expansion_room_bundle import compile_expansion_room_authoring_assets
        from ..map_binary import parse_map_file
        from ..editor_test_spawn_request import partner_position_for_player_pose
        from ..collision_layers import validate_walkable_positions, compile_collision_layers, editable_collision_cells
        from ..viewport_layer_model import projected_collision_tiles
        from ..projected_navigation_renderer import project_world_to_background
        from ..camera_presets import map_camera_preset

        require(not self.alerts and not page.dirty, "Creation left an error or dirty project.")
        visual = load_visual_project(self.fixture.parent / "visual.json")
        require((visual.foreground is not None) == upper, "Unexpected foreground state.")
        if upper:
            require(visual.foreground.sha256 == sha256(self.upper_path.read_bytes()).hexdigest(),
                    "Saved foreground differs from the verified PNG.")
        view = page.view
        before = page.controller.snapshot()
        items = set(view.scene().items())
        require(not view.background_item.pixmap().isNull() and page.foreground_toggle.isEnabled() == upper,
                "The saved image layers were not available.")
        foundation = page.document.walkability_foundation[1]
        layers = foundation.walkability
        editable = editable_collision_cells(layers)
        # Full-canvas maps include their initial clearance band in the editable
        # area. The older layout placed the boundary outside that area.
        limits = set(layers.canvas_cells) - editable
        limits.update(layers.starter_clearance_cells or ())
        grid = compile_collision_layers(layers)
        require(limits and all(grid.cell(*cell).blocks_movement for cell in limits),
                "A generated boundary cell is walkable.")
        require(all(grid.cell(x, y).blocks_movement for y in range(100) for x in range(100)
                    if (x, y) not in editable), "An out-of-bounds cell is open.")
        buttons = [page.background_toggle, page.layer_actions["grid"]]
        if upper:
            buttons.append(page.foreground_toggle)
        for button in buttons:
            previous = button.isChecked()
            self.button(button)
            require(button.isChecked() != previous, "Layer visibility did not change.")
            if button is page.foreground_toggle:
                require(view.camera_frame is None and view.background_item.isVisible()
                        and not view.foreground_item.isVisible() and view.foreground_source is not None,
                        "Hiding the foreground did not reveal the underlying floor.")
                require(page.controller.snapshot() == before and not page.dirty,
                        "Hiding the foreground changed the map.")
                red = page.walkability_tool.items[1].path()
                require(not any(red.contains(page.walkability_tool._path(cell).boundingRect().center())
                                for cell in limits), "Generated bounds appear as user obstacles.")
                require(self.window.grab().save(str(self.output / f"editor-hidden-upper-{self.case_index}.png")),
                        "Could not capture the layer inspection.")
            self.button(button)
            require(button.isChecked() == previous, "Layer visibility was not restored.")
        require(view.camera_frame is None and (not upper or view.foreground_item.isVisible()),
                "Restoring the foreground did not restore the full map.")
        require(page.controller.snapshot() == before and not page.dirty, "Layer actions changed map data.")
        after = set(view.scene().items())
        overlay = page.diagnostic_layers.items.get("grid")
        require(items <= after and after - items <= ({overlay} if overlay else set()),
                "Toggling layers replaced existing map items.")
        compiled = compile_expansion_room_authoring_assets(self.fixture, self.window.filesystem_root)
        parsed = parse_map_file(compiled[2], page.document.render_state.map_file.registry)
        require(all(parsed.collision.cell(*cell).blocks_movement for cell in limits),
                "Exported map lost its generated collision boundary.")
        spawn = foundation.spawn_position
        require(projected_collision_tiles(parsed, ground_y=spawn[1])[0] == self.review_geometry.walking_cells,
                "The compiled walking area differs from the preview.")
        setup = parsed.setup
        start = project_world_to_background(setup, spawn)
        require(start is not None and (start.x, start.y) == self.review_geometry.start_position,
                "The player start differs from the preview.")
        partner = partner_position_for_player_pose(spawn)
        validate_walkable_positions(parsed.collision, spawn=spawn, arrivals=(partner,), require_connected=False)
        require(bool(parsed.objects.instances) == upper, "Unexpected compiled foreground objects.")
        source = self.profile.camera_source_map_id
        require(camera is None or source == camera, "The selected camera changed.")
        from dataclasses import replace
        from ..canvas_camera_fit import fit_canvas_camera
        preset = map_camera_preset(self.window.filesystem_root,
                                   source if source is not None else self.profile.template_map_id)
        self.raw_camera = preset
        target = replace(setup, camera_origin=preset.camera_origin, camera_reference=preset.camera_reference,
                         projection_distance=preset.projection_distance)
        if self.profile.schema_version == 5:
            target = fit_canvas_camera(target, ground_y=self.profile.ground_y)
        require(setup == target, "The compiled camera differs from the selected view fitted to the canvas.")
        self.saved_files = {p: p.read_bytes() for p in self.fixture.parent.rglob("*") if p.is_file()}
        self.records.append(dict(
            name=name, imported_background=imported, foreground=upper, ground_style=self.selected_ground_style,
            canvas_dimensions=self.canvas_shapes[self.case_index], selected_camera_source=source,
            logical_map_id=page.document.room.logical_map_id, camera_origin=setup.camera_origin,
            camera_reference=setup.camera_reference, projection_distance=setup.projection_distance,
            native_compile_verified=True, foreground_hidden_plan_verified=upper, verified_boundary_cells=len(limits),
            generated_bounds_not_user_blockers_verified=upper, initial_player_position=spawn,
            initial_partner_position=partner, initial_pair_cells_verified=True,
            review_full_map_visible=True, review_matches_compiled=True))
        self.checks.append(f"wizard_{self.case_index}_actual_create_compile_layers")
        if self.case_index == 0:
            self.inspect_foreground_pointer(page, compiled, parsed)
        if self.case_index == 1:
            self.check_ground_view(page)
        if self.case_index != 2:
            self.phase = "reopening"
            require(self.window.open_expansion(self.fixture), "Normal reopen route refused.")
        else:
            self.camera_original, self.camera_view = setup, view
            self.camera_target = round(setup.projection_distance * 1.1)
            self.prepare_camera_scenery(page)
            self.phase = "camera_scenery"

    def check_ground_view(self, page):
        view = page.view
        floor = view.background_item
        require(view.camera_frame is None and floor.isVisible() and not floor.pixmap().isNull(),
                "The full ground image is missing.")
        scene = view.scene()
        history = tuple(page.controller.undo_stack)
        state = page.controller.snapshot()
        pixels = floor.pixmap().cacheKey()
        grid = page.layer_actions["grid"]
        was_visible = grid.isChecked()
        self.window.grab().save(str(self.output / "editor-plan-forest-floor.png"))
        if was_visible:
            self.button(grid)
        require(not grid.isChecked(), "The grid did not hide.")
        self.window.grab().save(str(self.output / "editor-ground-without-grid.png"))
        page.camera_control.choice.setCurrentIndex(1)
        require(view.ground_plan_item is None and view.camera_frame is not None, "Missing game frame.")
        self.window.grab().save(str(self.output / "game-view-ground-without-grid.png"))
        if was_visible:
            self.button(grid)
        require(floor.pixmap().cacheKey() == pixels, "Grid refresh changed the ground pixels.")
        self.window.grab().save(str(self.output / "game-view-forest-floor.png"))
        page.camera_control.choice.setCurrentIndex(0)
        require(view.camera_frame is None and floor.isVisible(), "Missing editor view.")
        require(page.view is view and view.scene() is scene and state == page.controller.snapshot()
                and history == tuple(page.controller.undo_stack), "Switching views changed the project.")
        self.records[-1].update(full_map_editor_view_verified=True, native_game_frame_same_scene_verified=True,
                                fine_grid_hides_without_changing_ground_pixels_or_history=True)

    def advance_camera(self):
        if self.phase != "camera_named_opening":
            return super().advance_camera()
        from .environment_editor import EnvironmentDialog
        from .map_settings_dialog import MapSettingsDialog
        from PySide6.QtWidgets import QDialogButtonBox
        host = QApplication.activeModalWidget()
        dialog = host.environment if isinstance(host, MapSettingsDialog) else host
        if not isinstance(dialog, EnvironmentDialog) or not dialog.values_loaded or dialog.tasks.busy:
            return
        require(not dialog.camera_fields.isVisible(), "Camera details should initially be collapsed.")
        choices = dialog.camera_choice
        index = choices.findData(self.raw_camera)
        if index < 0:
            index = next((i for i in range(choices.count())
                          if choices.itemData(i) == self.raw_camera), -1)
        require(index >= 0, "Original camera not found among named settings.")
        page = self.window.editor
        self.camera_named_before = page.controller.snapshot()
        self.camera_named_history = len(page.controller.undo_stack)
        choices.setCurrentIndex(index)
        require(dialog.pending and page.controller.snapshot() == self.camera_named_before,
                "The named camera applied before confirmation.")
        require(host.grab().save(str(self.output / "camera-named-choice.png")), "Camera capture failed.")
        self.phase = "camera_named_applying"
        self.button(host.apply_button if isinstance(host, MapSettingsDialog) else
                    dialog.findChild(QDialogButtonBox).button(QDialogButtonBox.StandardButton.Apply))

    def check_prepared_image(self, wizard, expected):
        prep = wizard.foreground_preparation
        prepared = wizard.plan.imported_foreground
        require(prepared and Path(prep.original_source).resolve() == expected.resolve()
                and prep.original_sha256 == sha256(expected.read_bytes()).hexdigest()
                and Path(prep.accepted_path).resolve() == prepared.resolve(),
                "The foreground does not belong to the selected source.")
        # PNG compression changes bytes. Compare pixels, including transparency,
        # then retain the exact approved PNG for the post-creation hash check.
        with Image.open(expected) as src, Image.open(prepared) as dst:
            require(src.size == dst.size == self.canvas_shapes[self.case_index]
                    and src.convert("RGBA").tobytes() == dst.convert("RGBA").tobytes(),
                    "Preparing the foreground changed the selected pixels.")
        self.upper_path = expected.with_name("prepared-canopy.png")
        with self.upper_path.open("xb") as stream:
            stream.write(prepared.read_bytes())


def run_foreground_wizard_proof(report_path, *, filesystem_root, low_camera_id=88,
                                ground_style="slus_010_32_forest_ground_v5"):
    # Source 92 looks above the horizon and is deliberately absent from the
    # authoring list. Keep the requested view and all native camera assertions.
    with patch.object(original, "ForegroundWizardInteractionProof", ForegroundWizardInteractionProof):
        return original.run_foreground_wizard_proof(
            report_path, filesystem_root=filesystem_root,
            low_camera_id=low_camera_id, ground_style=ground_style)
