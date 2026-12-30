"""Private round trips for bounded dialogue edits using disposable text only."""
from argparse import ArgumentParser
import os
from pathlib import Path
import sys
import tempfile
import unittest

from verify_package import BundledModules


class Dialogue(unittest.TestCase):
    def setUp(self):
        from tools.map_editor.vanilla_workspace import VanillaWorkspace

        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.work = VanillaWorkspace(filesystem_root=root, projects_root=self.folder, map_id=88)
        self.head = self.work.source_maphead_path.read_bytes()
        self.dg = self.work.source_dg_path.read_bytes()
        self.addCleanup(self.check_sources)

    def check_sources(self):
        self.assertTrue(self.work.source_maphead_path.read_bytes() == self.head)
        self.assertTrue(self.work.source_dg_path.read_bytes() == self.dg)

    def project(self, number):
        return scripts.new_vanilla_script_edit_project(
            source_map_id=number, source_filename=entries[number].filename,
            maphead_payload=self.head, dg_payload=self.dg)

    def test_bounds_and_guarded_save(self):
        original = self.project(88)
        site = scripts.inspect_vanilla_dialogue_catalog(self.head, self.dg, map_id=88)[0]
        with self.assertRaisesRegex(ValueError, "exactly"):
            scripts.replace_bounded_vanilla_dialogue(
                original, self.head, self.dg, section_id=site.section_id,
                textbox_start=site.textbox_start, replacement_text="X" * (site.textbox_size + 1))
        path = self.folder / "untouched.json"
        scripts.save_vanilla_script_edit_project(path, original)
        digest = scripts.vanilla_script_edit_project_file_sha256(path)
        path.write_bytes(b"changed by another editor")
        with self.assertRaises(ValueError):
            scripts.assert_vanilla_script_edit_project_current(path, digest)
        self.assertEqual(path.read_bytes(), b"changed by another editor")

    def test_original_catalog(self):
        # The same bytes can be referenced by multiple maps. Check each
        # context independently with a fresh project based on the original.
        duplicate_sections = {3: 6, 53: 81, 106: 81}
        byte_ranges = set()
        maps = boxes = checked = 0
        first = len(scripts.encode_simple_inline_textbox("A"))
        step = len(scripts.encode_simple_inline_textbox("AA")) - first
        self.assertGreater(step, 0)
        for number in entries:
            if number in duplicate_sections:
                with self.assertRaisesRegex(ValueError, f"duplicate script section {duplicate_sections[number]}"):
                    scripts.inspect_vanilla_dialogue_catalog(self.head, self.dg, map_id=number)
                continue
            catalog = scripts.inspect_vanilla_dialogue_catalog(self.head, self.dg, map_id=number)
            if not catalog:
                continue
            maps += 1
            boxes += len(catalog)
            byte_ranges.update((r.textbox_start, r.textbox_end) for r in catalog)
            project = self.project(number)
            for record in catalog if full else catalog[:1]:
                with self.subTest(map_id=number, section=record.section_id, start=record.textbox_start):
                    size, remainder = divmod(record.textbox_size - first, step)
                    self.assertEqual(remainder, 0)
                    self.assertGreaterEqual(size, 0)
                    text = "A" * (size + 1)
                    if scripts.normalize_simple_dialogue_text(text) == record.text:
                        text = "B" * len(text)
                    self.check_edit(project, record, text)
                    checked += 1
        self.assertEqual((maps, boxes, len(byte_ranges)), (225, 4227, 2490))
        self.assertEqual(checked, boxes if full else maps)

    def check_edit(self, original, site, text):
        changed = scripts.replace_bounded_vanilla_dialogue(
            original, self.head, self.dg, section_id=site.section_id,
            textbox_start=site.textbox_start, replacement_text=text)
        self.assertNotEqual(original, changed)
        where = self.folder / f"{site.map_id}-{site.section_id}-{site.textbox_start}.json"
        scripts.save_vanilla_script_edit_project(where, changed)
        reopened = scripts.load_vanilla_script_edit_project(where)
        self.assertEqual(changed, reopened)
        result = scripts.compile_vanilla_script_edit_project(self.head, self.dg, reopened)
        self.assertEqual(len(result.data), len(self.dg))
        self.assertTrue(result.changed_offsets)
        self.assertGreaterEqual(min(result.changed_offsets), site.textbox_start)
        self.assertLess(max(result.changed_offsets), site.textbox_end)
        self.assertTrue(result.data[:site.textbox_start] == self.dg[:site.textbox_start])
        self.assertTrue(result.data[site.textbox_end:] == self.dg[site.textbox_end:])
        sites = scripts.inspect_bounded_vanilla_dialogues(
            self.head, result.data, map_id=site.map_id, section_id=site.section_id)
        self.assertEqual([r.text for r in sites if r.textbox_start == site.textbox_start],
                         [scripts.normalize_simple_dialogue_text(text)])


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("filesystem", type=Path)
    parser.add_argument("--all", action="store_true", help="Check all contexts instead of one per map")
    args, unittest_args = parser.parse_known_args()
    root = args.filesystem.resolve(strict=True)
    full = args.all
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    with tempfile.TemporaryDirectory() as home:
        os.environ["DW1EXT_MAP_MAKER_HOME"] = home
        from tools.map_editor import vanilla_script_edit_project as scripts
        from tools.map_editor.vanilla_workspace import build_catalog
        entries = {e.map_id: e for e in build_catalog(root).entries if e.status == "resolved"}
        unittest.main(argv=[sys.argv[0], *unittest_args])
