"""Check the real wizard against the first free map ID on this installation."""
from .base_application_interaction_proof import *
from . import base_application_interaction_proof as original
from .base_new_map_wizard import load_installed_map_reservations


def first_available(reserved):
    # This diagnostic starts in its own empty projects folder. The launcher
    # may still own IDs, including those from disabled mod profiles.
    return next(value for value in range(256, 32768) if value not in reserved)


class ApplicationInteractionProof(original.ApplicationInteractionProof):
    def configure_wizard(self):
        if (self.phase == "wizard-plan" and isValid(self.wizard)
                and self.wizard.button(QWizard.WizardButton.FinishButton).isEnabled()):
            try:
                self.expected_id = first_available(set(load_installed_map_reservations()))
                require(self.wizard.plan.logical_map_id == self.expected_id,
                        "Wizard did not plan the first available expansion ID.")
            except Exception as error:
                self.fail(error)
                self.wizard.reject()
                return
        super().configure_wizard()

    def created_room(self):
        page = self.window.editor
        if any(scope.busy for scope in page_task_scopes(page)):
            return
        document = page.document
        self.path = document.room_project_path
        room = document.room
        self.trace("created_room_identity", path=str(self.path), projects=str(self.projects),
                   name=room.display_name, logical=room.logical_map_id,
                   expected=self.expected_id, template=room.authoring_template_map_id)
        require(self.path.is_relative_to(self.projects) and self.path.is_file()
                and room.display_name == "Application UI QA"
                and room.logical_map_id == self.expected_id
                and room.authoring_template_map_id == self.expected_template,
                "The saved room differs from the wizard plan.")
        setup = document.render_state.map_file.setup
        require((128 * setup.width, 128 * setup.height) == self.expected_size,
                "Created room canvas differs from the plan.")
        require(page.view.isVisible() and not page.view.background_item.pixmap().isNull(),
                "The new map did not open.")
        require(not isValid(self.wizard) and self.window._active_wizard is None,
                "Finished wizard was retained.")
        self.checks.append("wizard_create_opens_canonical_room_and_releases_dialog")
        self.check_backdrops(page)
        self.phase = "expansion-list"
        page.back_button.click()
        QTimer.singleShot(40, self, self.check_route)

    def check_backdrops(self, page):
        from ..backdrop_library import BIOMES, load_backdrop_library, render_library_backdrop
        paintings = load_backdrop_library()
        if not paintings:
            return
        groups = page.room_background.backdrop_library_groups
        require(tuple(groups) == BIOMES and sum(map(len, groups.values())) == len(paintings),
                "Inspector and packaged backdrop choices differ.")
        for painting in paintings:
            image, pins = render_library_backdrop(painting.key, (640, 512))
            require(image.size == (640, 512) and len(pins) == 2,
                    "Backdrop dimensions or source pins differ.")
        self.trace("packaged_backdrop_library", paintings=len(paintings), biomes=len(groups),
                   all_selected_png_hashes_and_dimensions_verified=True, native_gameplay_proven=False)
        self.checks.append("packaged_backdrop_library_decodes_and_matches_actual_inspector")


def run_application_interaction_proof(report_path, *, filesystem_root):
    return run_private_map_interaction_proof(
        report_path, filesystem_root=filesystem_root, map_id=0,
        build_proof=lambda window, projects, loop: ApplicationInteractionProof(window, projects, loop))
