"""Drive the currently visible conversation, advanced graph and extension actions."""
from PySide6.QtWidgets import QAbstractButton
from .base_vanilla_script_interaction_proof import *
from . import base_vanilla_script_interaction_proof as original


class VanillaScriptInteractionProof(original.VanillaScriptInteractionProof):
    @staticmethod
    def open_original(page):
        advanced = next((b for b in page.inspector_panel.findChildren(QAbstractButton)
                         if b.isVisible() and b.text() == "Advanced…"), None)
        require(advanced is not None and advanced.isEnabled(), "Advanced graph not accessible")
        advanced.click()
        require(page.graph_open and page.graph is not None and page.graph.document.read_only,
                "Original graph is editable or inaccessible")
        page.graph.fit_button.click()
        require(page.return_to_map.isVisible(), "Return to map is hidden")
        page.return_to_map.click()

    @staticmethod
    def run_action(page, button):
        action = next(a for control, a in page.secondary_actions if control is button or control.text() == button.text())
        require(action.isVisible() and action.isEnabled(), "Extension command unavailable")
        action.trigger()

    def check_original_and_extension(self, page):
        candidates = [s for s in page.scene_rows if s.kind == "npc"]
        require(candidates, "No original NPC to inspect")
        for selected in candidates:
            self.select(page, selected)
            if page.edit_dialogue.isEnabled():
                break
        require(page.open_flow_button.isVisible(), "Conversation is hidden")
        source = page.workspace.original_interaction(selected.identity)
        if not page.open_flow_button.isChecked():
            page.open_flow_button.click()
        self.open_original(page)
        self.checks.append("original_npc_interaction_opens_read_only_and_fit_works")
        path = extension_project_path(page.workspace, selected.identity)
        self.run_action(page, page.edit_dialogue)
        require(page.graph_open and page.graph is not None and not page.graph.document.read_only,
                "Add Extension did not open an editable graph")
        _, draft = VanillaExtensionFileSession.open(path)
        require(draft["enabled"] is False, "New extension affected Play")
        page.return_to_map.click()
        other = next((s for s in candidates if s != selected), None)
        if other:
            self.select(page, other)
            require(page.view.isVisible() and not page.graph_open, "Selection reopened the graph")
            self.select(page, selected)
        require(page.edit_dialogue.text() == "Edit Extension…", "Missing extension")
        self.run_action(page, page.edit_dialogue)
        require(page.graph_open and page.graph is not None and not page.graph.document.read_only,
                "Edit Extension did not reopen")
        page.return_to_map.click()
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes):
            self.run_action(page, page.remove_extension_button)
        require(not path.exists() and page.workspace.original_interaction(selected.identity) == source,
                "Removing a draft must preserve the original interaction")
        self.checks.append("add_edit_and_remove_inactive_extension_preserves_original_interaction")

    def save_sign(self, page):
        self.select(page, EditorSelection("trigger", 81))
        require(page.selected_name.text() == "Sign · Cold warning", "Freezeland sign missing")
        require(page.dialogue_text.isReadOnly() and page.edit_sign_button.isVisible(), "Sign draft unavailable")
        self.original_sign = page.dialogue_text.toPlainText()
        self.open_original(page)
        with patch.object(QInputDialog, "getMultiLineText", return_value=("Discarded QA text", False)):
            page.edit_sign_button.click()
        require(page.dialogue_text.toPlainText() == self.original_sign and not page.sign_draft[0].exists(),
                "Cancelling changed the sign")
        with patch.object(QInputDialog, "getMultiLineText", return_value=(self.draft_text, True)):
            page.edit_sign_button.click()
        require(page.sign_draft[0].is_file() and page.dialogue_text.toPlainText() == self.draft_text,
                "Sign text draft did not save")
        self.checks.append("freezeland_sign_original_graph_and_draft_cancel_save")
        self.phase = "sign-reopen"
        require(self.window.open_vanilla(self.map_id), "Cannot reopen Freezeland")


def run_vanilla_script_interaction_proof(report_path, *, filesystem_root, map_id=88):
    with patch.object(original, "VanillaScriptInteractionProof", VanillaScriptInteractionProof):
        return original.run_vanilla_script_interaction_proof(
            report_path, filesystem_root=filesystem_root, map_id=map_id)
