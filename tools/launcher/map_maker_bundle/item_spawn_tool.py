"""Keep the item inspector in step with the draft, including rejected edits."""
from .base_item_spawn_tool import *
from . import base_item_spawn_tool as original


class ItemSpawnTool(original.ItemSpawnTool):
    def __init__(self, page):
        super().__init__(page)
        self.nothing.setWordWrap(True)
        self.start.valueChanged.connect(self.edited)
        self.end.valueChanged.connect(self.edited)

    def edited(self, *_):
        if not self.syncing:
            self._show_chances()
        super().edited()

    def inspect(self):
        super().inspect()
        self._show_chances()

    def edit(self, *_):
        super().edit()
        self._show_chances()

    def _show_chances(self):
        if self.syncing or self.page.selection.kind != "item_spawn" or not self.fields:
            return
        total = sum(chance.value() for _, chance in self.fields)
        start, end = self.start.value(), self.end.value()
        timed = self.timed.isChecked()
        enabled = self.enabled.isChecked()
        # Clear only validation messages for the fields we can recheck here.
        # Save, catalog and sprite errors still belong to the editor.
        message = self.error.text()
        if ((message.startswith("Total is ") and message.endswith("Reduce the chances to 100% or less."))
                or message == "Choose different start and end hours."):
            self.error.clear()
            self.error.hide()
        if total > 100:
            summary = f"Total {total}% · Maximum 100%"
        elif not enabled:
            summary = "Disabled · No item appears"
        elif not total:
            summary = "No item · 100%"
        elif timed and start == end:
            summary = "Choose different start and end hours."
        else:
            summary = f"No item · {100 - total}%"
        self.nothing.setText(summary)
        self.nothing.show()
        if timed and start == end:
            hint = "Start and end must differ. Turn off the time limit for all day."
        elif not enabled:
            hint = "Enable this point to use its item chances."
        elif not total:
            hint = "Give at least one item a chance above 0% to make it appear."
        elif timed:
            overnight = " the next day" if end < start else ""
            hint = (f"Enter from {start:02}:00 until {end:02}:00{overnight}. "
                    "Outside these hours no item appears. At most one item per entry.")
        else:
            hint = "At most one item appears each time you enter the map."
        self.hint.setText(hint)

    def sync(self, wanted):
        result = super().sync(wanted)
        for point in self.document.item_spawn_project["points"]:
            actor = self.page.view.actors.get(EditorSelection("item_spawn", point["id"]))
            if actor is None:
                continue
            total = sum(row["chance"] for row in point["items"])
            active = point["enabled"] and total > 0
            actor.setOpacity(1 if active else 0.45)
            text = f"Item chance on entry · {total}%" if point["enabled"] else "Disabled"
            if active and point["hours"]:
                start, end = point["hours"]
                text += f" · {start:02}:00–{end:02}:00"
            actor.setToolTip(point["name"] + "\n" + text)
        return result
