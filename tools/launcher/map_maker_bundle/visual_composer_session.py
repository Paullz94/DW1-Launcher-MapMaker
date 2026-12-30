"""Surface an unreadable owning room through the normal Save As error path."""
from .base_visual_composer_session import *
from . import base_visual_composer_session as original


class VisualComposerFileSession(original.VisualComposerFileSession):
    def __init__(self, path, sha):
        try:
            super().__init__(path, sha)
        except (KeyError, TypeError, IndexError, AttributeError) as error:
            room = getattr(self, "room_path", None)
            if room is None or not getattr(self, "room_sha", None):
                raise
            raise ValueError(
                f"Cannot read the map project at {room}. Check room.json before saving. "
                "For a separate visual project, choose a folder outside this map."
            ) from error
