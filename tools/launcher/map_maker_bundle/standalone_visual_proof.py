"""Open a small editable project through the retail Composer in packaged tests."""
from .base_standalone_visual_proof import *
from . import base_standalone_visual_proof as original
from .visual_composer import VisualComposerController, VisualComposerFileSession


class PackagedComposerProof(original.StandaloneVisualProof):
    def start(self):
        # The release intentionally hides technical grid controls. Use the same
        # one-cell document as the developer test, saved by the normal writer.
        self.deadline.start()
        self.fixture.parent.mkdir(parents=True, exist_ok=True)
        controller = VisualComposerController()
        controller.properties("standalone_qa", "Standalone visual QA", 1, 1, "preserve_exact")
        controller.save(VisualComposerFileSession.destination(self.fixture))
        require(self.window.open_visual_composer(self.fixture), "Could not open a saved grid project.")

    def source(self, page):
        require(page.service is not None and page.sources.model.rowCount() > 0,
                "The art catalog did not load.")
        self.checks.append("actual_composer_art_catalog_loaded")
        project = page.controller.project
        require(not page.developer_mode and page.settings_details.isHidden()
                and not page.settings_details.isEnabled() and not page.apply_settings_action.isVisible(),
                "Developer controls exposed in the packaged Composer.")
        require((project.width_chunks, project.height_chunks) == (1, 1)
                and project.project_id == "standalone_qa" and not project.placements,
                "The saved one-cell project did not load correctly.")
        self.checks.append("packaged_composer_opens_one_cell_project_without_developer_controls")
        self.grid = tuple(page.grid)
        index = next(i for i, row in enumerate(page.sources.model.rows)
                     if row.map_id == 0 and row.image_id == 0)
        self.phase = "source-selected"
        page.sources.table.setCurrentIndex(
            page.sources.proxy.mapFromSource(page.sources.model.index(index, 0)))


def run_standalone_visual_proof(report_path, *, filesystem_root):
    from ..app_paths import is_frozen
    if not is_frozen():
        return original.run_standalone_visual_proof(report_path, filesystem_root=filesystem_root)
    return run_private_map_interaction_proof(
        report_path, filesystem_root=filesystem_root, map_id=0,
        build_proof=lambda window, projects, loop: PackagedComposerProof(window, projects, loop))
