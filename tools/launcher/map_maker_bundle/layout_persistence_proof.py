"""Check both immediate and deferred shutdown of the restored editor."""
from .base_layout_persistence_proof import *
from . import base_layout_persistence_proof as original


class LayoutPersistenceProof(original.LayoutPersistenceProof):
    _waiting_for_close = False

    def exercise(self):
        # Multiple ready signals may arrive before the first held read starts.
        if self.result or self.phase == "closing-first":
            return
        page = self.window.editor
        if not page or self.window.editor_loading or any(s.busy for s in page_task_scopes(page)):
            return
        if page._rail is None:
            return super().exercise()
        try:
            evidence = model_preview_evidence(page)
            self.model_count = evidence["actual_models"]
            require(self.model_count > 0, "No model previews on the restored map.")
            key = EditorSelection("npc", evidence["active_npc_ids"][0])
            page.scene_tree.setCurrentItem(page.scene_rows[key])
            page.constrain_panels()
            self.check_compact(page)
            self.checks.append("actual_extreme_panel_restore_keeps_real_map_models_and_inspector")
            # Persist a valid wide layout, never the temporary empty column.
            self.expected_sizes = [210, 680, 310]
            page.set_map_panel_sizes(self.expected_sizes)
            self.store.capture_panels(page)
            require(self.store.values["panels"]["editor"] == self.expected_sizes,
                    "Compact panel sizes overwrote wide-screen preferences.")
            self.expected_studio = self.store.values["studio"]
            self.checks.append("actual_splitter_sizes_captured_as_layout_scalars")
            self.phase = "closing-first"

            def held_read(token):
                self.closing_worker_started.emit()
                self.release_worker.wait(3)
                token.checkpoint()
                return self.fixture.exists()

            self.window.tasks.submit(held_read, lambda value: None, self.fail)
        except Exception as error:
            self.fail(error)

    @staticmethod
    def check_compact(page):
        require(page.view.viewport().width() >= 390 and page.scene_panel.isVisible()
                and page.inspector_panel.isVisible() and page._rail is not None
                and page._rail.widget(0) is page.scene_panel and page._rail.widget(1) is page.inspector_panel
                and min(page._rail.sizes()) >= 100, "Compact layout clips required panels.")

    def finish(self, error):
        if not error and not self.result and self.phase == "closing-first" and self.window.editor._rail is not None:
            self.expected_sizes = self.window.editor.map_panel_sizes()
            return InteractionProof.finish(self, error)
        return super().finish(error)

    def verify_second(self):
        window = self.secondary
        page = window.editor
        if self.second_finished or self._waiting_for_close or not page or window.editor_loading:
            return
        if any(scope.busy for scope in page_task_scopes(page)):
            return
        try:
            evidence = model_preview_evidence(page)
            require(evidence["actual_models"] == self.model_count, "Restored map lost its model previews.")
            selection = EditorSelection("npc", evidence["active_npc_ids"][0])
            page.scene_tree.setCurrentItem(page.scene_rows[selection])
            require(page.view.viewport().width() >= 390 and page.scene_panel.isVisible()
                    and page.inspector_panel.isVisible(), "Restored layout clips required panels.")
            if page._rail is not None:
                self.check_compact(page)
                sizes = page.map_panel_sizes()
            else:
                sizes = page.splitter.sizes()
            require(len(sizes) == len(self.expected_sizes)
                    and all(abs(x - y) <= 12 for x, y in zip(sizes, self.expected_sizes)),
                    "Restored panel sizes differ on the same display.")
            self.checks.append("fresh_host_restores_panels_and_actual_map_model_pipeline")
            # Closing the page is asynchronous when other window tasks are
            # still active. Request it once and let the normal close path run.
            self._waiting_for_close = True
            self.result["second_close_deferred"] = not window.close()
            self._check_second_close()
        except Exception as error:
            self.second_failed(error)

    def _check_second_close(self):
        if self.second_finished or self.result["status"] != "passed":
            return
        if self.secondary.isVisible() or not self.secondary._all_drained():
            # The existing second-host deadline still fails a stalled close.
            QTimer.singleShot(40, self, self._check_second_close)
            return
        try:
            store = LayoutPreferences(self.fixture)
            require(store.writable, "Could not read the layout after closing the second window.")
            self.checks.append("fresh_host_safe_close_and_preference_reparse")
            self.result["checks"] = list(self.checks)
            self.second_finished = True
            super().closed()
        except Exception as error:
            self.second_failed(error)


def run_layout_persistence_proof(report_path, *, filesystem_root):
    return run_private_map_interaction_proof(
        report_path, filesystem_root=filesystem_root, map_id=0,
        build_proof=lambda window, projects, loop: LayoutPersistenceProof(window, projects, loop),
    )
