"""Use the original map's save guard when preparing a two-way warp."""
from .base_vanilla_editor import *
from . import base_vanilla_editor as original


class VanillaEditorPage(original.VanillaEditorPage):
    @property
    def saves(self):
        # Original maps save synchronously. Their save() checks builds.busy,
        # while custom maps have a separate background save queue. The shared
        # warp endpoint checks page.saves.busy before it verifies both files.
        return self.builds
