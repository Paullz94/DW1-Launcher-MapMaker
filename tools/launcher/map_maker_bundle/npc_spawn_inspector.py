"""Explain the required first step for each enemy in a spawn point."""
from .base_npc_spawn_inspector import *
from . import base_npc_spawn_inspector as original


class SpawnInspector(original.SpawnInspector):
    def _bind_variants(self, identities, selected):
        super()._bind_variants(identities, selected)
        for identity, (_, _, _, info) in zip(identities, self._variant_rows):
            actor = self.page.document.npc(identity)
            if actor["role"] not in ("enemy", "boss"):
                continue
            hint = ("Choose starting settings first, then open statistics and drops."
                    if actor.get("combat_profile") is None else "Edit statistics and drops")
            info.setToolTip(hint)
            info.setAccessibleDescription(hint)
