"""Register the four approved finishes for the current heater render."""
from .base_native_scenery_finishes import *
from . import base_native_scenery_finishes as _base
from .native_object_scenery import HEATER

# Fixed RGBA and PNG fingerprints. Never derive approval from the user's files.
_HEATER_FINISHES = {
    "bronze": ("09ac4f09a1807f7373f665ad3ed8a30b888439a3d92fd91a6593252700c140c6",
               "2fed2bc2a8b6d51bd43ff49c937c806969eabecf573481b3cac2c3dec421bb20"),
    "sooty": ("b070ef583625e104bfd6af1aadaf1a567cc3c676f2517da29da229441c65ec2a",
              "725d5a3166085d5a613fd75dd61abfb4102b6f30e967cb69a528a2df46a56609"),
    "rusty": ("adeb08757607adfe5d5807e957e39226bcf7619de0cf37812b6db6a35fa2e5a1",
              "841bd2524c4ae3afc1b1c0129c4f9d0a33c32109f803acf4565de9fb7b73bf72"),
    "frosted": ("1928ee250baa5868a96f5b09182fc635355124b20088c651368f2ebbbba6d757",
                "52d1ead3753536a44967a46c8d8ba632ece36d9331833e62ad0ecf64eb7edcbc"),
}


def _register():
    for finish, fingerprints in _HEATER_FINISHES.items():
        key = f"slus_010_32_native_heater_{finish}_finish"
        previous = _base._FINISHES[key + "_v1"]
        # Reuse the same display name, family, treatment index and renderer.
        entry = (HEATER.profile_id, *previous[1:5], *fingerprints)
        if _base._FINISHES.setdefault(key + "_v2", entry) != entry:
            raise ValueError(f"Duplicate scenery finish for {key}")
    _base._SOURCE_IDS = _base._SOURCE_IDS | {HEATER.profile_id}
    _base._finish_profiles.cache_clear()


_register()
