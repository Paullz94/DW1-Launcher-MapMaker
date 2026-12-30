"""Exercise both directions on a temporary copy of a trusted two-map project."""
import argparse
from dataclasses import replace
import json
from pathlib import Path
import shutil
import sys
import tempfile

from verify_package import BundledModules


def verify(project, game):
    from tools.map_editor.authoring_file_transaction import authoring_file_sha256
    from tools.map_editor import warp_pair as warps

    def choice(path, map_id):
        choices = warps.free_warp_choices(path, project, map_id)
        if len(choices) != 1:
            raise ValueError("Leave exactly one free warp on each test map.")
        return choices[0][1]

    vanilla, = (project / "vanilla_maps").glob("*/vanilla_map_edit.json")
    room, = (project / "rooms").glob("*/room.json")
    original_id = json.loads(vanilla.read_bytes())["source"]["map_id"]
    custom_id = json.loads(room.read_bytes())["logical_map_id"]

    def endpoints():
        return choice(vanilla, original_id), choice(room, custom_id)

    def contents():
        return vanilla.read_bytes(), room.read_bytes()

    def expect_conflict(task, message):
        before = contents()
        try:
            task()
        except ValueError as exc:
            if message not in str(exc):
                raise
        else:
            raise AssertionError("A stale warp was accepted.")
        if contents() != before:
            raise AssertionError("A rejected operation changed a map.")

    expected = None
    for reverse in (False, True):
        pair = endpoints()
        slots = [p.slot for p in pair]
        if reverse:
            pair = pair[::-1]
        stale = replace(pair[1], project_sha256="0" * 64)
        expect_conflict(lambda: warps.pair_warps(pair[0], stale, game), "Save both maps")
        warps.pair_warps(*pair, game)
        if expected is not None and contents() != expected:
            raise AssertionError("The connection depends on which editor initiated it.")
        expected = contents()
        linked = tuple(replace(p, project_sha256=authoring_file_sha256(p.project_path)) for p in pair)
        for source, target in (linked, linked[::-1]):
            saved = warps._paired_project(source)
            if warps.paired_warp_target(saved, source.slot) != (target.map_id, target.slot):
                raise AssertionError("The return warp does not point back to its peer.")
        expect_conflict(lambda: warps.unlink_warps(*pair, game), "changed on disk")
        warps.unlink_warps(*linked, game)
        if [p.slot for p in endpoints()] != slots:
            raise AssertionError("Unlinking did not release both original slots.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("filesystem", type=Path, help="Imported US filesystem")
    parser.add_argument("project", type=Path, help="Private two-map project folder containing .dw1project")
    args = parser.parse_args()
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    source = (args.project / ".dw1project").resolve(strict=True)
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve() / ".dw1project"
        if copy.is_relative_to(source) or any(p.is_symlink() for p in source.rglob("*")):
            parser.error("Choose a standalone project without symbolic links.")
        shutil.copytree(source, copy)
        verify(copy, args.filesystem.resolve(strict=True))
    print("Both directions agree. Stale writes were blocked and both warp slots released.")
