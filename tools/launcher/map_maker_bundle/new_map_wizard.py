"""Show the paired release's export limits while the settings can still be changed."""
from hashlib import sha256
import json
from .base_new_map_wizard import *
from . import base_new_map_wizard as original
from ..solid_ground_material import DEFAULT_PLAIN_GROUND_STYLE, solid_ground_style
from ..map_size_capabilities import reviewed_new_map_capability

SETUP = "Plain ground, 640 × 512 (M), Amida Forest angled camera"


def launcher_hint(plan):
    # This is only a prediction. The unmodified exporter revalidates the
    # actual saved document, compiler identity and project connections.
    if plan.ground_style == DEFAULT_PLAIN_GROUND_STYLE and plan.implementation_sha256:
        recipe = solid_ground_style(plan.ground_style).recipe
        digest = sha256(json.dumps(recipe, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        if reviewed_new_map_capability(
                plan.size, plan.background_mode, implementation_sha256=plan.implementation_sha256,
                creation_profile=plan.creation_profile, authoring_schema_version=6,
                ground_style_sha256=digest):
            return "This setup matches the launcher format. Connect a return warp before exporting."
    return f"Editable project only. For a launcher mod, use {SETUP}."


class NewMapWizard(original.NewMapWizard):
    def plan_ready(self, plan):
        super().plan_ready(plan)
        if (self.plan is plan and self.purpose is MapCreationPurpose.AUTHORING
                and self.feedback.text() == "Ready to create."):
            self.feedback.setWordWrap(True)
            self.feedback.setText(launcher_hint(plan))
