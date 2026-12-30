"""Keep package instructions and the save/export controls visible together."""
from .base_project_sharing import *
from . import base_project_sharing as original
from tools.launcher.wine_paths import enable_wine_paths

enable_wine_paths()


class ProjectExportDialog(original.ProjectExportDialog):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        screen = self.screen()
        if screen:
            height = min(490, screen.availableGeometry().height() - 90)
            self.resize(max(650, self.width()), max(height, self.height()))

    def set_feedback(self, text, *, reveal=False, state="normal"):
        if state == "error" and ("disc before testing" in text or "Import your disc again" in text):
            text = ("Close this window and press Alt+G to import your game disc. "
                    "Then reopen the saved project and export again.")
        super().set_feedback(text, reveal=reveal, state=state)

    def refresh(self, *args):
        super().refresh()
        if self.kind.currentData() == "playable_mod":
            self.explanation.setText(
                "Connect the room to an original map in both directions. "
                "For new rooms this release supports Plain ground at 640 × 512 "
                "with the Amida Forest angled camera. Use Editable project for other setups.")


def open_project_export(parent, room_path, filesystem_root=None, *, page=None, artifact_kind="editable_project"):
    return original.run_project_dialog(ProjectExportDialog(
        parent, room_path, filesystem_root, page=page, artifact_kind=artifact_kind), parent)
