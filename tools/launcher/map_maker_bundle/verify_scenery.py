"""Verify every available original scenery preview and its cached counterpart."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import tempfile


def check(root, cache, log=print):
    from PIL import features
    import PIL
    import numpy
    from tools.map_editor.asset_library_service import LocalAssetLibrary

    log("Libraries", PIL.__version__, numpy.__version__, features.version("zlib"),
        features.version("zlib_ng"))
    library = LocalAssetLibrary(root, cache_root=cache)
    presets = library.native_objects()
    if not presets or len({p.profile_id for p in presets}) != len(presets):
        raise ValueError("Missing or repeated catalog identifiers")
    failures = 0
    log("Available", len(presets))
    for profile in presets:
        key = profile.profile_id
        try:
            # The editor checks the reviewed artwork, encoded PNG and inputs
            # before producing the first thumbnail. Do not replace these checks.
            first = library.native_preview(key, size=512)
            repeat = library.native_preview(key, size=512)
            if (first.size != repeat.size or first.mode != repeat.mode
                    or first.tobytes() != repeat.tobytes()):
                raise ValueError("Cached preview differs")
            if max(first.size) > 512:
                raise ValueError("Invalid thumbnail bounds")
            if max(profile.size_px) <= 512 and (
                    first.size != profile.size_px
                    or hashlib.sha256(first.tobytes()).hexdigest() != profile.rgba_sha256):
                raise ValueError("Unscaled preview differs from the profile")
        except Exception as error:
            log("FAIL", key, type(error).__name__, str(error))
            failures += 1
        else:
            log("PASS", key)
    log("TOTAL", len(presets) - failures, failures)
    if failures:
        raise ValueError("Preview checks failed. Check the game inputs and the image libraries.")
    return len(presets)


def check_imports(root, room, log=print):
    """Import into one disposable room and read the complete library again."""
    from tools.map_editor.asset_library_service import LocalAssetLibrary
    from tools.map_editor.native_scenery import import_native_scenery
    from verify_building import inventory
    import shutil

    if room.name != "room.json" or not (room.parent / "visual.json").is_file():
        raise ValueError("Select an exterior test room with a visual.json project")
    before = inventory(room.parent)
    with tempfile.TemporaryDirectory() as working:
        folder = Path(working) / "rooms" / room.parent.name
        shutil.copytree(room.parent, folder)

        def open_library():
            return LocalAssetLibrary(root, cache_root=Path(working) / "cache",
                                     project_path=folder / "visual.json")

        library = open_library()
        profiles = library.native_objects()
        seen = set()
        for profile in profiles:
            ref = import_native_scenery(library, profile.profile_id)
            digest = hashlib.sha256((folder / ref.local_path).read_bytes()).hexdigest()
            if (ref.sha256 != profile.png_sha256 or digest != ref.sha256
                    or (ref.width_px, ref.height_px) != profile.size_px
                    or ref not in library.decoration_references):
                raise ValueError(f"Incorrect import for {profile.profile_id}")
            seen.add(digest)
            log("Imported", profile.profile_id)
        if not seen or not seen.issubset({ref.sha256 for ref in open_library().decoration_references}):
            raise ValueError("Missing scenery on reopen")
        log("Reopened", len(seen), "different images from", len(profiles), "entries")
    if inventory(room.parent) != before:
        raise ValueError("Test source room changed")


if __name__ == "__main__":
    from verify_package import BundledModules

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("filesystem", type=Path)
    parser.add_argument("--import-room", type=Path, help="Also import into a temporary copy of a room")
    args = parser.parse_args()
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    with tempfile.TemporaryDirectory() as home:
        os.environ["DW1EXT_MAP_MAKER_HOME"] = home
        source = args.filesystem.resolve(strict=True)
        check(source, Path(home) / "cache")
        if args.import_room:
            check_imports(source, args.import_room.resolve(strict=True))
