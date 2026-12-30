"""Distinguish same-name projects in the map importer's destination menu."""
from PySide6.QtCore import Qt
from .base_single_map_exchange import *
from . import base_single_map_exchange as original


class MapImportDialog(original.MapImportDialog):
    def _inspected(self, result):
        super()._inspected(result)
        choices = self.projects
        used = {choices.itemText(0).casefold()}
        for index in range(1, choices.count()):
            project = choices.itemData(index)
            folder = project.directory.name
            label = folder if folder == project.name else f"{folder} · {project.name}"
            base, suffix = label, 2
            while label.casefold() in used:
                label = f"{base} ({suffix})"
                suffix += 1
            used.add(label.casefold())
            choices.setItemText(index, label)
            choices.setItemData(index, str(project.directory), Qt.ItemDataRole.ToolTipRole)
        if self.artifact.manifest["links"]:
            self.feedback.setText(
                "Imported exits start unlinked. Choose their destinations and link them in the project.")
