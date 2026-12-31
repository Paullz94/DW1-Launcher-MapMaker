"""Preserve historical heater identities alongside the current disc render."""
from .base_native_object_scenery import *
from .base_native_object_scenery import _FREEZELAND_88

# Same verified source map, sprite, palette and treatment. The renderer in
# Test 2 produces a different 105 x 126 image from the historical v2 record.
# Keep both identities so saved references still resolve to their own hashes.
_PREVIOUS = "slus_010_32_native_heater_v2"
HEATER = replace(
    next(p for p in NATIVE_OBJECT_SCENERY_PROFILES if p.profile_id == _PREVIOUS),
    profile_id="slus_010_32_native_heater_v3",
    rgba_sha256="4d85f7f21be8d87a20d4f3ab167bea3bcfa72242b0c167c627ba8131117e477e",
    png_sha256="9e21898a5f679bf9745abb4119b8ba402316087df7f25d0820e31db77c9f4e69",
)
NATIVE_OBJECT_SCENERY_PROFILES += (HEATER,)
NATIVE_OBJECT_REPLACEMENTS = {**NATIVE_OBJECT_REPLACEMENTS, _PREVIOUS: HEATER.profile_id}
