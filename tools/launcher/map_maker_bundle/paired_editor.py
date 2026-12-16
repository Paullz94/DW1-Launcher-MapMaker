"""Resolve only the editor shipped with this paired release."""
from hashlib import file_digest
from types import SimpleNamespace
from tools.native_file_io import require_unaliased_output_path
from .resource_layout import packaged_host_paths

EDITOR_SHA256 = "@EDITOR_SHA256@"


def editor_command():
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
    return SimpleNamespace(command=(str(path),), cwd=path.parent)
