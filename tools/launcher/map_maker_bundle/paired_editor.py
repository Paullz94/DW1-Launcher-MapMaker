"""Resolve only the editor shipped with this paired release."""
from hashlib import file_digest
import os
from pathlib import Path
from types import SimpleNamespace
from tools.native_file_io import require_unaliased_output_path
from .resource_layout import packaged_host_paths

EDITOR_SHA256 = "@EDITOR_SHA256@"


def first_disc(game):
    """Offer the launcher's validated disc on first use. Honour separate editor setups."""
    local = os.environ.get("LOCALAPPDATA")
    if not local or game is None or os.environ.get("DW1EXT_MAP_MAKER_HOME"):
        return ()
    data = Path(local) / "DW1Extended Map Maker/local_game_data"
    disc = data / "extracted/disc/slus_010_32"
    for saved in (data / "editor-source-folder.json", disc / "map-maker-game-source-selection.json"):
        try:
            saved.lstat()
        except FileNotFoundError:
            continue
        except OSError:
            return ()
        return ()
    try:
        cue = Path(game.cue_path)
        if cue.is_absolute() and cue.suffix.lower() == ".cue" and cue.is_file():
            return ("--game-source", str(cue))
    except OSError:
        pass
    return ()


def editor_command(game=None):
    suite, _ = packaged_host_paths()
    path = suite / "Map Maker" / "DW1MapMaker.exe"
    try:
        require_unaliased_output_path(path)
        if path.resolve(strict=True) != path:
            raise ValueError("Unexpected editor path")
        with path.open("rb") as stream:
            if file_digest(stream, "sha256").hexdigest() != EDITOR_SHA256:
                raise ValueError("Different editor version")
        if not (path.parent / "_internal" / "Qt6Core.dll").is_file():
            raise ValueError("Missing Qt runtime")
    except (OSError, ValueError) as exc:
        raise ValueError("Map Maker is missing or has changed. Extract the entire ZIP into a new folder.") from exc
    return SimpleNamespace(command=(str(path), *first_disc(game)), cwd=path.parent)
