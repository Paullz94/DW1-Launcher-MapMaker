"""Verify original encounter settings on a disposable, imported Plain map."""
from argparse import ArgumentParser
import os
from pathlib import Path
import sys
import tempfile
import unittest

from verify_package import BundledModules


class Encounters(unittest.TestCase):
    def check_role(self, role):
        from tools.map_editor.enemy_starting_settings import EnemyStartingSettingsCatalog
        from tools.map_editor.single_map_exchange import import_single_map
        from tools.map_editor.visual_room_editor_model import VisualRoomDocument

        library = home / role
        library.mkdir()
        path = import_single_map(fixture, library, root, name="Encounter check").path
        room = VisualRoomDocument.open(path, root)
        self.assertFalse(room.npcs, "Use a Plain map without characters")
        catalog = EnemyStartingSettingsCatalog(root)
        choices = catalog.load()
        self.assertEqual(len(choices), 370)
        self.assertEqual(len({entry.species_id for entry in choices}), 51)
        tested = set()
        for entry in choices:
            model = entry.species_id
            if not full and model in tested:
                continue
            with self.subTest(role=role, model=model, original_map=entry.map_id, key=entry.key):
                key = room.add_npc(model, world_position=(-550, 0, -50))
                room.update_npc(key, role=role, rotation_y=1024)
                profile = catalog.choose_for_model(entry.key, species_id=model)
                room.set_npc_enemy_profile(key, profile)
                actor = room.npc(key)
                self.assertEqual(actor["role"], role)
                self.assertEqual(actor["species_id"], model)
                self.assertTrue(actor["joins_battle"])
                self.assertEqual(actor["combat_profile"], entry.profile())
                room.save()
                room = VisualRoomDocument.open(path, root)
                self.assertEqual(room.npc(key), actor)
                self.assertEqual(room.script_binding_state, "ready")
                room.delete_npc(key)
                tested.add(model)
            # Do not cascade one failed edit into unrelated test cases.
            if room.npcs:
                break
        self.assertEqual(len(tested), 51)

    def test_enemy(self):
        self.check_role("enemy")

    def test_boss(self):
        self.check_role("boss")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("filesystem", type=Path)
    parser.add_argument("plain_map", type=Path)
    parser.add_argument("--all", action="store_true", help="Test every starting profile per model")
    args, unittest_args = parser.parse_known_args()
    root = args.filesystem.resolve(strict=True)
    fixture = args.plain_map.resolve(strict=True)
    full = args.all
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    with tempfile.TemporaryDirectory() as folder:
        home = Path(folder).resolve()
        os.environ["DW1EXT_MAP_MAKER_HOME"] = str(home)
        unittest.main(argv=[sys.argv[0], *unittest_args])
