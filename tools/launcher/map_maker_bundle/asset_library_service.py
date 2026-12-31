"""Overlap two file reads while retaining both full checks of the disc."""
import os
from collections import deque
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from types import FunctionType

from .base_asset_library_service import *
from . import base_asset_library_service as _base


def _start_readers(pool):
    # Start both workers before passing any paths to them. On a constrained
    # machine fall back to the sequential implementation, without mistaking
    # a read, validation or progress callback error for a thread limit.
    gate = Event()
    try:
        pool.submit(gate.wait)
        pool.submit(gate.wait)
    except RuntimeError:
        return False
    finally:
        gate.set()
    return True


def _read_digest(path):
    return _base._digest(path.read_bytes()) if path.is_file() else None


def _collect(pending, hashes):
    key, job = pending.popleft()
    hashes[key] = job.result()


_PARALLEL_READS = os.name == "nt"


def _disc_hashes(root, progress):
    # Only the calling thread manages path guards, progress, and results.
    # The batch rechecks all paths on exit. Finish each batch of 32 before
    # calling UI code so a callback cannot invalidate a queued path.
    with batched_source_paths(), ThreadPoolExecutor(max_workers=2, thread_name_prefix="DW1Asset") as pool:
        if not _start_readers(pool):
            return None
        exe = _base._source_path(root / "SLUS_010.32")
        payload = native_file_path(exe).read_bytes()
        paths = {exe}
        for entry in parse_usa_registry(payload):
            if entry.record.filename:
                paths.update((root / entry.map_path, root / entry.tfs_path))
        pending = deque()
        hashes = {}
        for index, path in enumerate(sorted(paths)):
            if index % 32 == 0 or path == exe:
                while pending:
                    _collect(pending, hashes)
            if index % 32 == 0:
                progress(f"Checking local asset files: {index}/{len(paths)}…")
            if path == exe:
                hashes["SLUS_010.32"] = _base._digest(payload)
                continue
            # At most two in flight and two waiting. Never enqueue the whole disc.
            if len(pending) == 4:
                _collect(pending, hashes)
            source = native_file_path(_base._source_path(path))
            key = path.relative_to(root).as_posix()
            pending.append((key, pool.submit(_read_digest, source)))
        while pending:
            _collect(pending, hashes)
    return hashes


class LocalAssetLibrary(_base.LocalAssetLibrary):
    def _snapshot(self):
        result = _disc_hashes(self.root, self.progress) if _PARALLEL_READS else None
        if result is None:
            return super()._snapshot()
        if self.project_path is not None:
            from .project_background_store import (
                owned_project_decorations, generated_sprite_hashes_for_decorations,
            )
            self.decoration_references = owned_project_decorations(self.project_path)
            self.generated_sprite_hashes = generated_sprite_hashes_for_decorations(
                self.project_path, self.decoration_references)
            result.update({"project:" + ref.local_path: ref.sha256 for ref in self.decoration_references})
            result.update({"project:asset_renders/" + key + ".png": key for key in self.generated_sprite_hashes})
        return result


# The packaged editor factory looks up the service in its own module globals.
# Keep the original defaults and species loading without modifying that module.
_factory = _base.load_editor_asset_library
load_editor_asset_library = FunctionType(
    _factory.__code__, dict(_factory.__globals__, LocalAssetLibrary=LocalAssetLibrary),
    _factory.__name__, _factory.__defaults__, _factory.__closure__)
load_editor_asset_library.__kwdefaults__ = _factory.__kwdefaults__
