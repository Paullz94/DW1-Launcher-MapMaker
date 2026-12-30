"""Allow complete editor diagnostics to finish on Wine's slower file APIs."""
import sys
from .base_interaction_proof_support import *
from . import base_interaction_proof_support as original


class InteractionProof(original.InteractionProof):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        budgets = {
            "ForegroundInteractionProof": 360_000,
            "ForegroundWizardInteractionProof": 600_000,
            "WeatherInteractionProof": 360_000,
        }
        budget = budgets.get(type(self).__name__)
        if budget and sys.platform == "win32":
            import ctypes
            if hasattr(ctypes.windll.ntdll, "wine_get_version"):
                self.deadline.setInterval(max(self.deadline.interval(), budget))


def __getattr__(name):
    return getattr(original, name)
