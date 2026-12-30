"""Verify original encounter settings on a disposable, imported Plain map."""
from argparse import ArgumentParser
from copy import deepcopy
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest

from verify_package import BundledModules


class Encounters(unittest.TestCase):
    def test_statistics_dialog(self):
        from PySide6.QtCore import Signal
        from PySide6.QtWidgets import QApplication, QWidget
        from tools.map_editor.qt.digimon_details import DigimonDetailsDialog, ExpansionEditController
        from tools.map_editor.qt.enemy_combat import EnemyCombatPanel
        from tools.map_editor.single_map_exchange import import_single_map
        from tools.map_editor.visual_room_editor_model import VisualRoomDocument

        class Page(QWidget):
            changed = Signal()
            status = Signal(str)
            use_modal_digimon_details = True
            workspace = SimpleNamespace(filesystem_root=root)

            def refresh_content(self):
                pass

            def _apply_pending_inspector(self):
                pass

        app = QApplication.instance() or QApplication([])
        library = home / "statistics"
        library.mkdir()
        for role in ("enemy", "boss"):
            with self.subTest(role=role):
                page = Page()
                self.addCleanup(page.deleteLater)
                page.task_scopes = []
                page.enemy_combat = EnemyCombatPanel(page)
                catalog = page.enemy_combat.catalog
                entry = catalog.load()[0]
                path = import_single_map(fixture, library, root, name=role.title()).path
                room = page.document = VisualRoomDocument.open(path, root)
                key = room.add_npc(entry.species_id, world_position=(-550, 0, -50))
                room.update_npc(key, role=role)
                profile = catalog.choose_for_model(entry.key, species_id=entry.species_id)
                profile.update(can_escape=True, bits=321)
                room.set_npc_enemy_profile(key, profile)
                room.save()
                page.controller = ExpansionEditController(room)
                before = deepcopy(room.npc(key))
                dialog = DigimonDetailsDialog(page, key)
                dialog.show()
                app.processEvents()
                panel = dialog.draft.enemy_combat
                self.assertTrue(panel.escape.isVisible())
                self.assertTrue(panel.escape.currentData())
                self.assertIsNone(panel.draft_profile())
                panel.escape.setCurrentIndex(1)
                dialog.reject()
                self.assertEqual(room.npc(key), before)
                dialog = DigimonDetailsDialog(page, key)
                panel = dialog.draft.enemy_combat
                for allowed in (True, False):
                    panel.escape.setCurrentIndex(0 if allowed else 1)
                    panel.boss.click()
                    self.assertFalse(panel.escape.isEnabled())
                    self.assertFalse(panel.draft_profile()["can_escape"])
                    panel.boss.click()
                    self.assertTrue(panel.escape.isEnabled())
                    self.assertIs(panel.escape.currentData(), allowed)
                dialog.save()
                self.assertEqual(dialog.result(), 1, dialog.error.text())
                after = deepcopy(before)
                after["combat_profile"]["can_escape"] = False
                self.assertEqual(room.npc(key), after)
                page.controller.undo()
                self.assertEqual(room.npc(key), before)
                page.controller.redo()
                self.assertEqual(room.npc(key), after)
                room.save()
                self.assertEqual(VisualRoomDocument.open(path, root).npc(key), after)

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
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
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
