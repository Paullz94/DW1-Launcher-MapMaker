"""Detach scene and catalogue rows without keeping a second Python reference."""
from .base_scene_asset_catalog import *
from . import base_scene_asset_catalog as original
from .editor_shell import SceneRow


original.QTreeWidgetItem = SceneRow
