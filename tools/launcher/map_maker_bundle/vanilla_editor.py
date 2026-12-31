"""Original map save guard and read-only views of repeated script sections."""
import struct

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel

from .base_vanilla_editor import *
from . import base_vanilla_editor as original


def _index_pair(data, section):
    """Locate two distinct entries in a complete little-endian DG index."""
    matches = []
    used = set()
    for pos in range(2, len(data) - 1, 4):
        key, = struct.unpack_from("<H", data, pos)
        if key == 0xFFFF:
            if len(matches) != 2 or matches[0][1] == matches[1][1]:
                return None
            if any(not pos + 2 <= offset < len(data) for _, offset in matches):
                return None
            alias = next((n for n in range(0xFFFE, 0, -1) if n not in used), None)
            return (matches, alias) if alias is not None else None
        if pos + 4 > len(data):
            return None
        used.add(key)
        if key == section:
            offset, = struct.unpack_from("<H", data, pos + 2)
            matches.append((pos, offset))
    return None


def _repeated_section(workspace, section):
    """Inspect both offsets without changing the project's script lookup."""
    if workspace.script_source_error != f"duplicate script section {section}":
        return None
    from ..script_resources import parse_dg_script_table
    from ..vanilla_script_edit_project import _resolve_map_binding
    from ..vanilla_script_inspection import inspect_original_interaction

    maphead, dg = workspace.original_script_payloads
    script = _resolve_map_binding(maphead, workspace.map_id).script_id
    start, end = parse_dg_script_table(dg).span(script)
    pair = _index_pair(memoryview(dg)[start:end], section)
    if pair is None:
        return None
    entries, alias = pair
    first = workspace.original_tile_interaction(section)
    # The reader resolves a repeated number to its first occurrence. Give
    # only the second index record an unused key on a throwaway copy. Calls
    # to the original number still follow the normal lookup. No instruction,
    # offset, project or on-disk file is modified.
    view = bytearray(dg)
    struct.pack_into("<H", view, start + entries[1][0], alias)
    names = {i: option.display_name for i, option in workspace.species_by_id.items()}
    second = inspect_original_interaction(
        maphead, bytes(view), script_id=script, section_id=alias, species_names=names)
    if not first.complete or not second.complete:
        return None
    return ((entries[0][1], first), (entries[1][1], second))


class VanillaEditorPage(original.VanillaEditorPage):
    def autosave(self):
        # Manual Save commits in-progress input. A timer must let the user
        # finish or cancel it first, even if an earlier edit is already dirty.
        assets = getattr(self, "asset_comparison", None)
        if (getattr(getattr(self, "item_spawn_tool", None), "pending", False)
                or getattr(assets, "pending_fields", ())
                or getattr(getattr(assets, "colors", None), "pending", False)):
            return False
        return super().autosave()

    @property
    def saves(self):
        # Original maps save synchronously. Their save() checks builds.busy,
        # while custom maps have a separate background save queue. The shared
        # warp endpoint checks page.saves.busy before it verifies both files.
        return self.builds

    def _row(self, group, label, selection):
        if selection.kind != "trigger":
            return super()._row(group, label, selection)
        # Keep the section visible even when the narrow tree elides the name.
        number = selection.identity
        short = {f"Interact on tile {number}": "Interact",
                 f"Step on tile {number}": "Step on"}.get(label, label)
        super()._row(group, f"{number} · {short}", selection)
        row = self.scene_rows[selection]
        full = f"Section {number} · {label}"
        row.setToolTip(0, full)
        row.setData(0, Qt.ItemDataRole.AccessibleTextRole, full)

    def _duplicate_number(self):
        error = getattr(self.workspace, "script_source_error", None)
        if not error or not error.startswith("duplicate script section "):
            return None
        if self.selection.kind == "trigger":
            section = self.selection.identity
        elif self.selection.kind in ("npc", "event"):
            section = self.workspace.map_file.elements.digimon[self.selection.identity].script_id
        else:
            return None
        return section if error == f"duplicate script section {section}" else None

    def _refresh_inspector(self):
        super()._refresh_inspector()
        section = self._duplicate_number()
        if section is None and not hasattr(self, "_compare_button"):
            return
        if hasattr(self, "_compare_button"):
            button, label, tip = self._compare_button
            button.setText(label)
            button.setToolTip(tip)
            del self._compare_button
        if section is not None:
            button = self.tile_flow_button if self.selection.kind == "trigger" else self.npc_inspector.advanced
            self._compare_button = button, button.text(), button.toolTip()
            button.setText("Compare entries…")
            button.setToolTip(f"View both entries for section {section}. The originals are read-only.")

    def _show_context_flow(self):
        section = self._duplicate_number()
        if section is None:
            return super()._show_context_flow()
        try:
            views = _repeated_section(self.workspace, section)
        except (ValueError, IndexError, struct.error):
            views = None
        if not views:
            super()._show_context_flow()
            self.status.emit("Only the original view is available. The second entry could not be verified.")
            return
        self._show_entry(section, views, 0)

    def _show_entry(self, section, views, index):
        graph = EventGraphPanel(self, original_inspection=views[index][1])
        graph.section_views = views
        picker = QComboBox(graph)
        picker.setAccessibleName("Original script entry")
        picker.setObjectName("originalSectionEntry")
        for number, (offset, inspection) in enumerate(views, 1):
            count = len(inspection.steps)
            unit = "step" if count == 1 else "steps"
            picker.addItem(f"Entry {number} · {count} {unit}", offset)
            picker.setItemData(number - 1, f"Script offset 0x{offset:04X}", Qt.ItemDataRole.ToolTipRole)
        picker.setCurrentIndex(index)
        notice = QLabel(f"Section {section} · Read only. " + (
            "Both entries show the same steps." if views[0][1] == views[1][1]
            else "Choose an entry to compare its steps."), graph)
        notice.setWordWrap(True)
        row = QHBoxLayout()
        row.addWidget(picker)
        row.addWidget(notice, 1)
        graph.chrome_layout.insertLayout(0, row)
        graph.section_picker = picker
        picker.currentIndexChanged.connect(self._switch_entry)
        self.graph_context = int(self.selection.identity)
        self._replace_graph(graph)

    def _switch_entry(self, index):
        section = self._duplicate_number()
        if (section is None or index not in (0, 1)
                or self.sender() is not getattr(self.graph, "section_picker", None)):
            return
        self._show_entry(section, self.graph.section_views, index)
        self.graph.section_picker.setFocus()
