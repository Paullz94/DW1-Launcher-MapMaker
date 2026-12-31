"""Use the existing heater footprint for both 105 x 126 renders."""
from .base_winter_scenery import *
from . import base_winter_scenery as _base
from .native_object_scenery import HEATER
from .native_scenery_finishes import _HEATER_FINISHES

_HEATER_IMAGES = {HEATER.png_sha256, *(png for _, png in _HEATER_FINISHES.values())}


def _geometry_key(png_sha256):
    return _base._HEATER_SHA if png_sha256 in _HEATER_IMAGES else png_sha256


def winter_depth_contact(png_sha256):
    return _base.winter_depth_contact(_geometry_key(png_sha256))


def winter_ground_polygons(png_sha256, crop_box):
    return _base.winter_ground_polygons(_geometry_key(png_sha256), crop_box)
