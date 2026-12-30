"""Choose the encounter's initial settings before opening its details."""
from unittest.mock import patch
from PySide6.QtCore import QEventLoop, QTimer
from .base_npc_spawn_interaction_proof import *
from . import base_npc_spawn_interaction_proof as original


class SpawnInteractionProof(original.SpawnInteractionProof):
    def _details_proof(self, page):
        page._select(EditorSelection("npc", self.first))
        combat = page.enemy_combat
        if combat._initial_setup():
            self.wait_for_settings(page)
            combo = combat.starting
            index = next((i for i in range(combo.count()) if combo.itemData(i)), None)
            require(index is not None and combo.isEnabled() and combo.isVisible(),
                    "No visible starting settings for the selected encounter.")
            combo.setCurrentIndex(index)
            combo.activated.emit(index)
            self.wait_for_settings(page)
            require(page.document.npc(self.first).get("combat_profile") is not None,
                    "Choosing starting settings did not store an encounter profile.")
            self.checks.append("initial_settings_chosen_in_enemy_inspector")
        super()._details_proof(page)

    def wait_for_settings(self, page):
        loop = QEventLoop()
        tick = QTimer(loop)
        tick.setInterval(30)

        def ready():
            return not any(scope.busy for scope in page_task_scopes(page))

        if ready():
            return
        tick.timeout.connect(lambda: loop.quit() if self.result or ready() else None)
        QTimer.singleShot(30000, loop, loop.quit)
        tick.start()
        loop.exec()
        tick.stop()
        require(not self.result and ready(), "Timed out waiting for encounter settings.")


def run_spawn_interaction_proof(report_path, *, filesystem_root):
    with patch.object(original, "SpawnInteractionProof", SpawnInteractionProof):
        return original.run_spawn_interaction_proof(report_path, filesystem_root=filesystem_root)
