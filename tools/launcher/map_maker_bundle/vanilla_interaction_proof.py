"""Record original-map save errors in the same scope as the underlying save."""
from unittest.mock import patch

from .base_vanilla_interaction_proof import *
from . import base_vanilla_interaction_proof as original


class VanillaInteractionProof(original.VanillaInteractionProof):
    def reopened(self, page):
        from . import base_vanilla_editor, vanilla_editor

        # The diagnostic installs its recorder on the public editor module.
        # The inherited save() still resolves globals in the base module.
        with patch.object(base_vanilla_editor, "show_save_error", vanilla_editor.show_save_error):
            return super().reopened(page)


original.VanillaInteractionProof = VanillaInteractionProof
