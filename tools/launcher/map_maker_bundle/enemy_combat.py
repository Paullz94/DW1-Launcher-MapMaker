"""Edit escape independently of the encounter's spawn category."""
from PySide6.QtCore import QSignalBlocker
from PySide6.QtWidgets import QComboBox

from .base_enemy_combat import *
from . import base_enemy_combat as original


class EnemyCombatPanel(original.EnemyCombatPanel):
    def __init__(self, page):
        super().__init__(page)
        self.escape = QComboBox()
        self.escape.addItem("Allowed", True)
        self.escape.addItem("Blocked", False)
        self.escape.setAccessibleName("Run from battle")
        self.escape.setToolTip("Controls the Run command. Solo bosses always block it.")
        self.music_form.addRow("Run from battle", self.escape)
        self.escape.currentIndexChanged.connect(self._changed)
        self.escape.activated.connect(page._apply_pending_inspector)
        self.boss.toggled.connect(self._sync_escape)
        self._normal_escape = True

    def _fill_choices(self):
        super()._fill_choices()
        self.escape.setEnabled(self.boss.isEnabled() and not self.boss.isChecked())

    def bind(self, actor=None):
        super().bind(actor)
        profile = (self.actor or {}).get("combat_profile") or {}
        self.music_form.setRowVisible(self.escape, bool(profile))
        # Existing solo encounters do not store a separate non-solo setting.
        self._normal_escape = self.boss.isChecked() or profile.get("can_escape", True)
        self._sync_escape(self.boss.isChecked(), binding=True)

    def _sync_escape(self, solo, *, binding=False):
        if self._syncing:
            return
        if solo and not binding:
            self._normal_escape = self.escape.currentData()
        with QSignalBlocker(self.escape):
            self.escape.setCurrentIndex(0 if not solo and self._normal_escape else 1)
            self.escape.setEnabled(self.boss.isEnabled() and not solo)

    def draft_profile(self):
        profile = super().draft_profile()
        if profile is not None:
            allowed = not self.boss.isChecked() and self.escape.currentData()
            if profile.get("can_escape", True) != allowed:
                profile["can_escape"] = allowed
        return profile
