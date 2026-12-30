"""List the two types of room files in a single traversal per catalog request."""
import os
from types import FunctionType

from .base_catalog import *
from . import base_catalog as original


def _inventory(root):
    files = {".MAP": set(), ".TFS": set()}
    todo = [(root / "MAP", "MAP/")]
    while todo:
        folder, prefix = todo.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.is_dir(follow_symlinks=False):
                        todo.append((entry.path, prefix + entry.name + "/"))
                        continue
                    suffix = entry.name[-4:]
                    if os.name == "nt":
                        suffix = suffix.upper()
                    if suffix in files and entry.is_file():
                        files[suffix].add(prefix + entry.name)
        except (FileNotFoundError, NotADirectoryError):
            continue
        except OSError:
            # Delegate unusual filesystem errors to pathlib using the same
            # rules as the original catalog. Never return a partial scan.
            return {key: original._relative_files(root, key) for key in files}
    return files


def build_catalog(extracted_root):
    # The Test 2 catalog requests MAP then TFS. Keep the two sets local
    # to this call so concurrent projects never share results, and the next
    # refresh rechecks the filesystem even when timestamps have not changed.
    inventory = None

    def relative_files(root, suffix):
        nonlocal inventory
        if inventory is None:
            inventory = _inventory(root)
        return inventory[suffix]

    build = original.build_catalog
    scope = dict(build.__globals__, _relative_files=relative_files)
    return FunctionType(build.__code__, scope)(extracted_root)
