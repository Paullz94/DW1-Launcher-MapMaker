"""Item inspector tests and deterministic checks of assembled entry scripts."""
from collections import Counter
import os
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from verify_package import BundledModules


def point(name="Basket", *, hours=None, chances=(70, 30), enabled=True, tile=(44, 50)):
    return dict(id=name, name=name, hours=hours, enabled=enabled, tile=list(tile),
                items=[dict(item_id=index, chance=p) for index, p in enumerate(chances)])


def program(*points):
    from tools.map_editor.item_spawn_project import new_project, entry_instructions
    from tools.map_editor.vanilla_script_assembler import assemble
    from tools.map_editor.vanilla_script_section_decoder import decode_known_script_section

    data = new_project(257)
    data["points"] = list(points)
    instructions = entry_instructions(data, scratch_pstat_base=12)
    start = 32
    encoded = assemble(instructions, base_offset=start)
    ops = {op.offset: op for op in decode_known_script_section(encoded, base_offset=start)}

    def trace(hour, draw):
        pc, slots, items = start, {}, []
        for _ in range(len(ops) + 1):
            if pc == start + len(encoded):
                return items
            op = ops[pc]
            pc += op.size
            match op.kind, op.args:
                case "capture_clock", (12,):
                    slots[14] = hour
                case "store_random", (12, 99):
                    slots[12] = draw
                case "branch_pstat", (key, "lt", value, yes, no):
                    pc = yes if slots[key] < value else no
                case "branch_pstat", (key, "ge", value, yes, no):
                    pc = yes if slots[key] >= value else no
                case "spawn_item", (item, x, y):
                    items.append((item, x, y))
                case "jump", (target,):
                    pc = target
                case _:
                    raise AssertionError(op)
        raise AssertionError("Unexpected cycle in item selection")

    return trace


class EntryScript(unittest.TestCase):
    def test_all_daily_windows(self):
        for start in range(24):
            for duration in range(1, 24):
                end = (start + duration) % 24
                active = {(start + step) % 24 for step in range(duration)}
                trace = program(point(hours=[start, end]))
                for hour in range(24):
                    expected = [(1, 44, 50)] if hour in active else []
                    self.assertEqual(trace(hour, 99), expected, (start, end, hour))

    def test_all_chance_splits(self):
        for first in range(101):
            for second in range(101 - first):
                trace = program(point(chances=(first, second)))
                counts = Counter(tuple(trace(12, draw)) for draw in range(100))
                self.assertEqual(counts, Counter({((0, 44, 50),): first, ((1, 44, 50),): second,
                                                  (): 100 - first - second}), (first, second))

    def test_mixed_points(self):
        trace = program(point("Day", hours=[6, 21]), point("Night", hours=[21, 6], tile=(56, 50)),
                        point("Off", enabled=False, tile=(56, 45)), point("Zero", chances=(0,), tile=(44, 45)),
                        point("Always", chances=(100,), tile=(50, 45)))
        for hour in range(24):
            for draw in range(100):
                self.assertEqual(trace(hour, draw), [(int(draw >= 70), 44 if 6 <= hour < 21 else 56, 50),
                                                    (0, 50, 45)])


class Inspector(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from PySide6.QtWidgets import QApplication
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        from PySide6.QtCore import Signal
        from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel
        from tools.map_editor import item_spawn_project as items
        from tools.map_editor.qt.item_spawn_tool import EditorSelection, ItemSpawnTool, original

        class Page(QWidget):
            changed = Signal()
            status = Signal(str)

            def _intent(self, command, *args, **kwargs):
                return command()

        page = Page()
        self.page = page
        self.addCleanup(page.deleteLater)
        page.inspector = QVBoxLayout(page)
        page.more_properties = QLabel()
        page.inspector.addWidget(page.more_properties)
        project = items.with_point(items.new_project(257), point())
        catalog = SimpleNamespace(items=[SimpleNamespace(item_id=i, name=f"Item {i}") for i in range(3)])
        page.document = SimpleNamespace(item_spawn_project=project, item_catalog=catalog)
        page.selection = EditorSelection("item_spawn", "Basket")
        page.editing_locked = False
        page.selection_type, page.selected_name, page.info = QLabel(), QLabel(), QLabel()
        page.controller = None
        self.tool = ItemSpawnTool(page)

        def stage(controller, candidate, remove=None):
            page.document.item_spawn_project = items.with_point(page.document.item_spawn_project, candidate)
            self.tool.inspect()
            return True

        self.enterContext(patch.object(original, "stage", stage))
        self.tool.inspect()

    def test_change_without_focus_loss(self):
        t = self.tool
        t.fields[0][1].setValue(50)
        self.assertIn("20%", t.nothing.text())
        self.assertTrue(t.pending)
        self.assertEqual(t.point()["items"][0]["chance"], 70)
        self.assertTrue(t.finish())
        self.assertEqual(t.point()["items"][0]["chance"], 50)

    def test_invalid_then_repaired(self):
        t = self.tool
        t.fields[0][1].setValue(90)
        self.assertIn("120%", t.nothing.text())
        self.assertFalse(t.finish())
        self.assertEqual(t.point()["items"][0]["chance"], 70)
        t.fields[0][1].setValue(30)
        self.assertIn("40%", t.nothing.text())
        self.assertTrue(t.error.isHidden())
        self.assertFalse(t.nothing.isHidden())
        self.assertTrue(t.finish())

    def test_disabled_zero_and_hours(self):
        t = self.tool
        t.enabled.setChecked(False)
        self.assertIn("Disabled", t.nothing.text())
        t.enabled.setChecked(True)
        t.timed.setChecked(True)
        t.start.setValue(21)
        t.end.setValue(6)
        self.assertIn("next day", t.hint.text())
        self.assertTrue(t.finish())
        t.end.setValue(21)
        self.assertFalse(t.finish())
        self.assertEqual(t.point()["hours"], [21, 6])
        t.end.setValue(7)
        self.assertIn("07:00", t.hint.text())
        self.assertTrue(t.finish())
        for _, spin in t.fields:
            spin.setValue(0)
        self.assertIn("100%", t.nothing.text())

    def test_unrelated_error_is_kept(self):
        self.tool.error.setText("Item image unavailable.")
        self.tool.fields[0][1].setValue(40)
        self.assertEqual(self.tool.error.text(), "Item image unavailable.")


if __name__ == "__main__":
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(Path(sys.argv.pop(1)).resolve()))
    unittest.main()
