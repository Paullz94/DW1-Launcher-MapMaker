"""Private checks for the inline NPC inspector and saved conversation branches."""
import argparse
from copy import deepcopy
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from verify_package import BundledModules


class ConversationEditor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from PySide6.QtCore import Signal
        from PySide6.QtWidgets import QWidget
        from tools.map_editor.qt.npc_conversation import NpcConversationPanel
        from tools.map_editor.simple_npc_dialogue import with_simple_conversation

        class Page(QWidget):
            changed = Signal()

        page = Page()
        self.addCleanup(page.deleteLater)
        self.page = page
        self.npc = {"display_name": "Guide", "role": "ambient"}
        self.event = with_simple_conversation(None, speaker="guide", name="Meeting", text="Hello")
        page.document = SimpleNamespace(events={"guide": deepcopy(self.event)}, npc=lambda identity: self.npc)
        page.tasks = SimpleNamespace(closed=False)
        page.builds = SimpleNamespace(busy=False)
        page.selection = SimpleNamespace(identity="guide", kind="npc")
        page.editing_locked = False
        self.panel = NpcConversationPanel(page)
        self.panel.inspect("guide")

    def test_bad_character_preserves_source_and_cursor(self):
        p = self.panel
        for char, suggestion in (("é", "“e”"), ("’", "“'”"), ("\t", "space"), ("😃", "remove")):
            with self.subTest(char=char):
                text = "North\nGate " + char + " end"
                p.text.setPlainText("North\nGate  end")
                cursor = p.text.textCursor()
                cursor.setPosition(len("North\nGate "))
                p.text.setTextCursor(cursor)
                p.text.insertPlainText(char)
                expected = len(("North\nGate " + char).encode("utf-16-le")) // 2
                self.assertEqual(p.text.textCursor().position(), expected)
                self.assertEqual(p.text.toPlainText(), text)
                self.assertIn("line 2, column 6", p.error.text())
                self.assertIn(suggestion, p.error.text())
                self.assertEqual([s.cursor.selectedText() for s in p.text.extraSelections()], [char])
                self.assertFalse(p.text.textCursor().hasSelection())
                self.assertFalse(p.finish())
                self.assertIn("Escape", p.error.text())
                self.assertEqual(self.page.document.events["guide"], self.event)
                p.discard()
                self.assertEqual(p.text.toPlainText(), "Hello")
                self.assertFalse(p.pending)
                self.assertTrue(p.error.isHidden())
                self.assertFalse(p.text.extraSelections())

    def test_fixing_one_glyph_moves_the_mark(self):
        p = self.panel
        for text, expected in (("Hé isn’t", "é"), ("He isn’t", "’"), ("He isn't", "")):
            p.text.setPlainText(text)
            self.assertEqual("".join(s.cursor.selectedText() for s in p.text.extraSelections()), expected)
        self.assertTrue(p.error.isHidden())
        self.assertEqual(p.hint.text(), "1 dialogue page")

    def test_layout_and_length(self):
        p = self.panel
        p.text.setPlainText("I walked along the hill. " * 4)
        self.assertEqual(p.hint.text(), "2 dialogue pages")
        self.assertIn(p.pages[1], p.hint.toolTip())
        p.text.setPlainText("W" * 21)
        self.assertIn("too wide", p.hint.text())
        p.text.setPlainText("A" + "\n" * 6 + "B")
        self.assertIn("Page 2 is blank", p.hint.text())
        p.text.setPlainText("x" * 2001)
        self.assertIn("2,000", p.error.text())
        self.assertFalse(p.text.extraSelections())
        p.text.clear()
        self.assertTrue(p.hint.isHidden())
        self.assertTrue(p.error.isHidden())

    def test_graph_and_combat_hints(self):
        from tools.map_editor.simple_npc_dialogue import blueprint_conversation
        p = self.panel
        self.page.document.events["guide"] = blueprint_conversation(self.event)
        p.inspect("guide")
        self.assertTrue(p.text.isHidden())
        self.assertIn("Blueprint", p.hint.text())
        self.assertFalse(p.hint.isHidden())
        self.npc["role"] = "boss"
        p.inspect("guide")
        self.assertIn("battle", p.hint.text())

    def test_stale_draft_is_rejected(self):
        p = self.panel
        p.text.setPlainText("My draft")
        self.page.document.events["guide"]["nodes"][0]["text"] = "Other version"
        self.assertFalse(p.finish())
        self.assertIn("changed", p.error.text())
        p.discard()
        self.assertEqual(p.text.toPlainText(), "Other version")


class SavedBranches(unittest.TestCase):
    def test_entry_models(self):
        if not root:
            self.skipTest("Pass --map and --root to check private room models.")
        from tools.map_editor import editor_test_content_build as play
        from tools.map_editor.vanilla_script_assembler import assemble
        from tools.map_editor.vanilla_script_section_decoder import decode_known_script_section

        home = self.enterContext(tempfile.TemporaryDirectory())
        self.enterContext(patch.dict(os.environ, {"DW1EXT_MAP_MAKER_HOME": home}))
        aliases = play.build_vanilla_room_species_aliases(root)
        self.assertEqual(len(aliases), 180)
        self.assertEqual(sum(a != b for a, b in aliases.items()), 53)
        token = play._room_aliases.set(aliases)
        self.addCleanup(play._room_aliases.reset, token)
        for model, chosen in aliases.items():
            with self.subTest(model=model):
                actor = dict(id="guide", display_name="Guide", species_id=model, role="ambient",
                             position=[0, 0, 0], rotation_y=0, movement=dict(kind="stationary"),
                             visibility=dict(kind="always", preset="always"), joins_battle=False,
                             dialogue_event_id="guide")
                inputs = dict(npcs_by_id={"guide": actor}, ordered_npc_ids=("guide",),
                              map_slots_by_npc_id={"guide": 0}, scratch_pstat_base=240,
                              autotalk_by_npc_id={"guide": 0})
                code = assemble(play._entry_models(**inputs), base_offset=301)
                ops = [(op.kind, op.args) for op in decode_known_script_section(code, base_offset=301)]
                self.assertEqual(ops[1:3], [("load_digimon_model", (chosen,)), ("set_digimon", (chosen, 0, 0))])
                self.assertEqual(actor["species_id"], model)
                for role in ("enemy", "boss"):
                    actor["role"] = role
                    with patch.object(play, "_entry") as entry:
                        play._entry_models(**inputs)
                        self.assertEqual(entry.call_args.kwargs["npcs_by_id"]["guide"]["species_id"], model)

    def test_map_and_project_import(self):
        if not fixture:
            self.skipTest("Pass --map and --root to check private map imports.")
        from tools.map_editor import simple_npc_dialogue as dialogue
        from tools.map_editor import single_map_exchange as exchange, single_map_expansion as expansion
        from tools.map_editor import community_project_package as packages
        from tools.map_editor.visual_room_editor_model import VisualRoomDocument
        from tools.map_editor.event_extension_nodes import room_progress_namespace

        home = Path(self.enterContext(tempfile.TemporaryDirectory())).resolve()
        self.enterContext(patch.dict(os.environ, {"DW1EXT_MAP_MAKER_HOME": str(home)}))
        library = home / "library"
        library.mkdir()

        def opened(path):
            return VisualRoomDocument.open(path, root)

        def namespace(doc):
            return room_progress_namespace(doc.room.logical_map_id, doc.room.script_key)

        def check(doc):
            self.assertEqual(doc.script_binding_state, "ready")
            event = doc.events[key]
            self.assertEqual(event["entry_node_id"], "check")
            self.assertEqual([n["flag_key"] for n in event["nodes"] if "flag_key" in n],
                             [namespace(doc) + ":met_guide"] * 2)
            self.assertEqual([n["speaker"] for n in event["nodes"] if "speaker" in n], [key, key])
            self.assertIsNone(dialogue.simple_conversation_text(event, key))
            with self.assertRaises(ValueError):
                dialogue.with_simple_conversation(event, speaker=key, name="Meeting", text="Replacement")

        room = opened(exchange.import_single_map(fixture, library, root, name="Guide test").path)
        key = room.add_npc(31, world_position=(-550, 0, -50))
        room.update_npc(key, display_name="River Guide", rotation_y=1024)
        flag = namespace(room) + ":met_guide"
        event = dialogue.with_simple_conversation(None, speaker=key, name="Meeting", text="First visit.")
        event.update(schema_version=2, entry_node_id="check")
        event["nodes"][0]["next"] = "remember"
        event["nodes"].extend([
            dict(id="check", kind="branch_expansion_flag", flag_key=flag, equals=1,
                 true_next="again", false_next="talk"),
            dict(id="remember", kind="set_expansion_flag", flag_key=flag, value=1, next="end"),
            dict(id="again", kind="dialogue", speaker=key, text="Welcome back.", next="end"),
        ])
        room.update_event_flow(key, dialogue.blueprint_conversation(event))
        room.save()
        room = opened(room.room_project_path)
        check(room)
        art = expansion.export_expansion_map(room.room_project_path, home / "guide.dw1map", root)
        namespaces = {namespace(room)}
        for name in ("East", "West"):
            result = exchange.import_single_map(art.source_path, library, root, name=name,
                                                expected_package_sha256=art.package_sha256)
            copy = opened(result.path)
            check(copy)
            self.assertNotIn(namespace(copy), namespaces)
            namespaces.add(namespace(copy))

        archive = home / "guide.dw1mod"
        package = packages.export_project_package(room.room_project_path, archive, filesystem_root=root,
                                                  author="Local QA", version="1.0.0",
                                                  artwork_rights_confirmed=True)
        other = home / "other"
        other.mkdir()
        imported = packages.import_project_package(archive, other, filesystem_root=root,
                                                    expected_package_sha256=package.package.package_sha256)
        reopened = opened(next(imported.workspace.rglob("room.json")))
        self.assertEqual(reopened.events, room.events)
        check(reopened)

        # These tests cover the generated entry instructions only. Check
        # actor creation independently in Play with the F3 / F4 overlay.
        from tools.map_editor.owned_npc_script_source import compile_owned_npc_script_source
        from tools.map_editor.vanilla_script_section_decoder import decode_known_script_section

        def check_entry(doc, species):
            built = compile_owned_npc_script_source(doc.room_project_path, prefix=bytes(2), filesystem_root=root)
            offset = built.metadata["room_entry_offset"]
            instructions = decode_known_script_section(built.data[offset:], base_offset=offset)
            actual = []
            for op in instructions:
                if op.kind == "jump":
                    self.assertEqual(op.args, (op.offset + op.size,))
                else:
                    actual.append((op.kind, op.args))
            expected = []
            for slot, model in enumerate(species):
                expected.append(("load_digimon_model", (model,)))
                expected.append(("set_digimon", (model, slot, 0)))
            self.assertEqual(actual, expected + [("return_script", ())])

        check_entry(reopened, [31])
        other_key = reopened.add_npc(30, world_position=(650, 0, -50))
        greeting = dialogue.with_simple_conversation(None, speaker=other_key, name="East", text="East gate.")
        reopened.update_event_flow(other_key, greeting)
        reopened.save()
        reopened = opened(reopened.room_project_path)
        check_entry(reopened, [31, 30])

        # Run the same imports through Play's alias scope and compare to
        # the ordinary compiler after the context exits, including on errors.
        from tools.map_editor import editor_test_content_build as play
        package = SimpleNamespace(package=SimpleNamespace(
            manifest=SimpleNamespace(expansion_rooms=[reopened.room.logical_map_id])))
        before = {p: p.read_bytes() for p in reopened.room_project_path.parent.rglob("*.json")}

        def emit(*args, **kwargs):
            check_entry(reopened, [151, 30])
            raise RuntimeError("cancel test build")

        with patch.object(play, "_build", side_effect=emit):
            with self.assertRaisesRegex(RuntimeError, "cancel test build"):
                play._build_editor_content(None, None, None, package, root)
        self.assertIsNone(play._room_aliases.get())
        self.assertEqual(before, {p: p.read_bytes() for p in reopened.room_project_path.parent.rglob("*.json")})
        check_entry(reopened, [31, 30])

        # Exercise the native source collector using the same two-NPC map.
        # Windows still runs the full package and launcher checks separately.
        from tools.map_editor import saved_room_package as saved
        import hashlib
        import json
        identity = dict(format="dw1mod", format_version=1, id="test.brook-path", name="Brook Path",
                        version="1.0.0", author="Private QA", description="Regression test",
                        game=dict(region="USA", serial="SLUS_010.32"))

        def capture(path):
            return saved._capture_saved_room_sources(path, manifest_identity=identity,
                                                     original_target=None, scratch=None)

        path = reopened.room_project_path
        _, sources, hashes, *_ = capture(path)
        key = next(name for name in sources if name.endswith("/npc_population.json"))
        aliases = packages.build_vanilla_room_species_aliases(root)
        population = json.loads(sources[key].read_bytes())
        self.assertEqual([n["species_id"] for n in population["npcs"]], [31, 30])
        for model, chosen in aliases.items():
            with self.subTest(export_model=model):
                population["npcs"][0]["species_id"] = model
                data = json.dumps(population).encode()
                resolved = packages._models(data, aliases)
                population["npcs"][0]["species_id"] = chosen
                self.assertEqual(json.loads(resolved), population)
                self.assertEqual(data != resolved, model != chosen)
                self.assertEqual(packages._models(resolved, aliases), resolved)

        staged = []

        def write_archive(*args, **kwargs):
            _, files, archive_hashes, _, _, verify_sources = capture(path)
            self.assertEqual([name for name in files if files[name] != sources[name]], [key])
            data = files[key].read_bytes()
            self.assertEqual(archive_hashes[key], hashlib.sha256(data).hexdigest())
            self.assertEqual([k for k in hashes if hashes[k] != archive_hashes[k]], [key])
            self.assertEqual([n["species_id"] for n in json.loads(data)["npcs"]], [151, 30])
            staged.append(files[key])
            verify_sources()
            old = sources[key].read_bytes()
            try:
                sources[key].write_bytes(old + b" ")
                with self.assertRaisesRegex(ValueError, "changed"):
                    verify_sources()
            finally:
                sources[key].write_bytes(old)

        with patch.object(packages.original, "export_project_package", side_effect=write_archive):
            packages.export_project_package(path, home / "playable.dw1mod", artifact_kind="playable_mod",
                                            filesystem_root=root, artwork_rights_confirmed=True)
        self.assertEqual(len(staged), 1)
        self.assertFalse(staged[0].exists())
        self.assertIsNone(packages._export.get())
        self.assertEqual(capture(path)[2], hashes)
        self.assertEqual(before, {p: p.read_bytes() for p in path.parent.rglob("*.json")})


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    parser = argparse.ArgumentParser()
    parser.add_argument("editor", type=Path)
    parser.add_argument("--root", type=Path)
    parser.add_argument("--map", type=Path)
    args, extra = parser.parse_known_args()
    if bool(args.root) != bool(args.map):
        parser.error("Provide both the imported filesystem and your own plain map.")
    root = args.root.resolve() if args.root else None
    fixture = args.map.resolve() if args.map else None
    sys.meta_path.insert(0, BundledModules(args.editor.resolve()))
    unittest.main(argv=[sys.argv[0], *extra])
