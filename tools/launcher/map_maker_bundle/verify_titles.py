"""Check Play title selection and layout against a locally imported US disc."""
from dataclasses import replace
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from verify_package import BundledModules


class PlayTitle(unittest.TestCase):
    def setUp(self):
        from tools.map_editor import editor_test_content_build as content
        self.content = content
        self.plan = content.BuildPlan("USA", "SLUS_010.32", "1" * 64, "1", "1", "1",
                                      "editor-test-session", configuration={
                                          "scope": "isolated_editor_test", "other": 12})

    def selected(self, plan, rooms=("Brook Path",)):
        manifest = SimpleNamespace(expansion_rooms=rooms)
        room = SimpleNamespace(package=SimpleNamespace(manifest=manifest))
        with patch.object(self.content, "_make_plan", return_value=(plan, "audio")):
            result, music = self.content._editor_content_plan(None, None, room, None, {})
        self.assertEqual(music, "audio")
        return result

    def test_expansion(self):
        selected = self.selected(self.plan)
        self.assertEqual(dict(selected.configuration), dict(self.plan.configuration, editor_expansion_titles=True))
        self.assertNotIn("editor_expansion_titles", self.plan.configuration)
        self.assertIs(self.content.editor_content_build_plan.__globals__["_editor_content_plan"],
                      self.content._editor_content_plan)

    def test_original_only(self):
        self.assertIs(self.selected(self.plan, ()), self.plan)

    def test_scope_and_game(self):
        for changed in (dict(profile_id="vanilla"), dict(game_region="EU"),
                        dict(game_serial="OTHER"), dict(configuration={"scope": "other"})):
            with self.subTest(changed=changed):
                plan = replace(self.plan, **changed)
                self.assertIs(self.selected(plan), plan)

    def test_explicit_setting(self):
        for flag in (True, False):
            plan = replace(self.plan, configuration=dict(self.plan.configuration, editor_expansion_titles=flag))
            self.assertIs(self.selected(plan), plan)

    def test_disc_font(self):
        from tools.map_editor import map_loading_title_layout as layout
        metrics = layout.load_usa_loading_font_metrics(disc / "SLUS_010.32")
        for name in ("Brook Path", "Café du Lac", "池", "W" * 120):
            with self.subTest(name=name):
                converted = layout.editor_loading_title_text(name, metrics)
                if name in ("Brook Path", "Café du Lac"):
                    self.assertEqual(converted, name.replace("é", "e"))
                lines = layout.plan_loading_title_layout(converted, metrics)["lines"]
                self.assertEqual("".join(row["text"] for row in lines), converted)
                self.assertTrue(all(row["texture_width"] <= layout.TEXT_CANVAS_PIXELS for row in lines))


if __name__ == "__main__":
    sys.meta_path.insert(0, BundledModules(Path(sys.argv.pop(1)).resolve()))
    disc = Path(sys.argv.pop(1)).resolve()
    unittest.main()
