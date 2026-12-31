"""Private checks on an isolated copy of a plain exterior QA room."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile

from verify_package import BundledModules


def inventory(root):
    files = {}
    for path in root.rglob("*"):
        if path.is_symlink() or path.is_junction():
            raise ValueError("Use a private fixture without links.")
        if path.is_file():
            with path.open("rb") as stream:
                files[path.relative_to(root)] = hashlib.file_digest(stream, "sha256").digest()
    return files


def run(root, room, home, scenery=False):
    from PySide6.QtCore import QEventLoop, QPointF, QTimer
    from tools.map_editor import map_service_profile as profile, room_map_services as services
    from tools.map_editor import single_map_expansion, single_map_exchange
    from tools.map_editor.native_scenery import render_native_scenery
    from tools.map_editor.qt import expansion_interaction_proof as expansion
    from tools.map_editor.qt.interaction_proof_support import require
    from tools.map_editor.qt.private_shared_toilet_proof import compile_collision_layers, EditorSelection

    def settle(ready, description, timeout=60000):
        if ready():
            return
        loop = QEventLoop()
        timer = QTimer()
        timer.timeout.connect(lambda: loop.quit() if ready() else None)
        timer.start(30)
        QTimer.singleShot(timeout, loop, loop.quit)
        loop.exec()
        timer.stop()
        require(ready(), description)

    class BuildingProof(expansion.ExpansionInteractionProof):
        def reopen(self):
            self.awaiting_save = True
            old = self.window.editor
            require(self.window.open_expansion(self.fixture), "Reopen refused")

            def ready():
                editor = self.window.editor
                return (editor and editor is not old and not self.window.editor_loading
                        and not any(scope.busy for scope in expansion.page_task_scopes(editor)))

            settle(ready, "New editor did not settle")
            return self.window.editor

        def check_scenery(self, page):
            from tools.map_editor.native_scenery import native_scenery_profile
            from tools.map_editor.winter_scenery import winter_ground_polygons

            page.open_library()
            page.library_page.group_tabs.setCurrentIndex(2)
            diagnostics = []
            page.status.connect(lambda message: diagnostics.append(message) if "could not load" in message else None)
            catalog = page.scene_catalog
            keys = [k for k in catalog.items if k[1].startswith("native:slus_010_32_native_heater_")]
            require(len(keys) == 5, "Expected the heater and four finishes")
            world = tuple(page.document.player_spawn["position"])
            setup = page.document.render_state.map_file.setup
            expected = {}
            for index, key in enumerate(keys):
                profile = native_scenery_profile(key[1].split(":")[1])
                catalog.tree.setCurrentItem(catalog.items[key])
                settle(lambda: diagnostics or getattr(page.scenery_tool.armed, "sha256", None) == profile.png_sha256,
                       "Library could not prepare " + profile.display_name)
                if diagnostics:
                    raise ValueError(diagnostics[-1])
                position = (-550 + index * 500, 0, world[2] - 600)
                point = page.coordinates_for(setup).world_to_scene(position)
                require(point is not None, "No ground projection")
                screen = page.view.mapFromScene(QPointF(point.x, point.y))
                require(page.view.viewport().rect().contains(screen), "Point outside the viewport")
                last = page.selection
                expansion.click(page.view.viewport(), screen)
                settle(lambda: page.selection != last and not page.editing_locked
                       and not any(s.busy for s in expansion.page_task_scopes(page)),
                       "Could not place " + profile.display_name)
                require(page.selection.kind == "scenery" and not self.alerts, "Unexpected placement")
                expected[page.selection.identity] = profile.png_sha256
            require(len(expected) == len(set(expected.values())) == 5, "Lost a distinct placement")
            self.checks.append("five_distinct_heaters_from_library")

            def placements(editor):
                project = editor.document.inline_visual
                assets = {asset.asset_id: asset for asset in project.png_world_assets}
                result = {}
                for instance in project.png_world_instances:
                    if instance.placement_id not in expected:
                        continue
                    asset = assets[instance.asset_id]
                    digest = expected[instance.placement_id]
                    require(asset.source_sha256 == digest, "Wrong image on map")
                    require(instance.mode == "depth_sorted", "Heater lost depth sorting")
                    require(instance.collision_polygons_px == winter_ground_polygons(digest, asset.crop_box),
                            "Heater footprint differs")
                    result[instance.placement_id] = (asset, instance)
                return result

            before = placements(page)
            require(before.keys() == expected.keys(), "Incomplete map")
            self.window.undo_action.trigger()
            require(len(placements(page)) == 4, "Undo placement failed")
            self.window.redo_action.trigger()
            require(placements(page) == before, "Redo placement failed")
            self.checks.append("depth_footprints_undo_and_redo")
            self.save_from_header(page)
            require(not page.dirty and not self.alerts, "Could not save scenery")
            current = self.reopen()
            require(not current.dirty and placements(current) == before, "Scenery changed on reopen")
            self.checks.append("reopen_preserves_all_five_assets_and_instances")
            exported = single_map_expansion.export_expansion_map(
                self.fixture, home / "heaters.dw1map", root, map_type="exterior")
            library = home / "destination"
            library.mkdir()
            target = single_map_exchange.import_single_map(
                exported.source_path, library, root, expected_package_sha256=exported.package_sha256,
                name="Scenery round trip")

            def visual(room):
                location = json.loads(room.read_bytes())["visual_project_path"]
                return json.loads((room.parent / location).read_bytes())

            saved, imported = visual(self.fixture), visual(target.path)
            for name in ("png_world_registry", "asset_placements"):
                require(saved[name] and saved[name] == imported[name], "Scenery changed in exchange: " + name)
            for digest in expected.values():
                payload = target.path.parent / "png_sources" / (digest + ".png")
                require(hashlib.sha256(payload.read_bytes()).hexdigest() == digest, "Missing original image")
            self.checks.append("scenery_round_trip")
            self.phase = "closing"
            self.finish(None)

        def author(self, page):
            self.phase = "testing_service"
            self.awaiting_save = True
            if scenery:
                return self.check_scenery(page)
            page.open_library()
            page.library_page.group_tabs.setCurrentIndex(2)
            tool = page.toilet_service_tool
            require(not tool.saved(), "Use a fresh room without a toilet")
            # Reuse a locally verified graphic only inside the temporary test.
            # Import as a fixed-view PNG. The angled library version is ineligible.
            ref = home / "placement.png"
            ref.write_bytes(render_native_scenery(root, "slus_010_32_native_forest_long_fence_v1")[1])
            asset = page.world_asset_tool.import_source(ref, name="Test structure", category="Structures")
            require(asset and page.scenery_tool.armed_png == asset, "PNG import failed")
            world = tuple(page.document.player_spawn["position"])

            def click_world(position):
                setup = page.document.render_state.map_file.setup
                point = page.coordinates_for(setup).world_to_scene(position)
                require(point is not None, "No ground projection")
                screen = page.view.mapFromScene(QPointF(point.x, point.y))
                require(page.view.viewport().rect().contains(screen), "Point outside the viewport")
                expansion.click(page.view.viewport(), screen)

            click_world(world)
            settle(lambda: tool.image() is not None and not page.editing_locked
                   and not any(s.busy for s in expansion.page_task_scopes(page)), "Placement failed")
            tool.section.setChecked(True)
            require(tool.convert_button.isVisible() and tool.convert_button.isEnabled(), "Setup unavailable")
            tool.convert_button.click()
            require(tool.group() is not None, tool.feedback.text())
            if tool.snap_button.isVisible():
                tool.snap_button.click()
            tool.pick_buttons["entrance"].click()
            require(tool.picking == "entrance", "Entrance selection unavailable")
            click_world(world)
            require(tool.entrance and tool.pending, "Lost unfinished entrance")
            before = page.controller.snapshot()
            self.window.autosave._tick()
            require(self.window.autosave.timer.interval() == 10000 and before == page.controller.snapshot(),
                    "Autosave interrupted setup")
            tool.cancel_button.click()
            require(not tool.pending and not tool.saved(), "Cancel changed the building")
            for key, point in [("entrance", world), ("inside", (world[0] + 100, 0, world[2]))]:
                tool.pick_buttons[key].click()
                require(tool.picking == key, "Picker unavailable")
                click_world(point)
            require(not tool.pending and tool.saved(), tool.feedback.text())
            self.checks.append("png_convert_autosave_cancel_and_set")
            tool.width.setValue(2)
            tool.height.setValue(2)
            service = tool.saved()
            expected = profile.profile_dict(page.document.map_service_profile)
            require(len(service.trigger_cells) == 4 and not tool.pending, "Resize failed")
            self.window.undo_action.trigger()
            require(len(tool.saved().trigger_cells) == 2, "Undo resize failed")
            self.window.redo_action.trigger()
            require(service == tool.saved(), "Redo resize failed")
            self.checks.append("resize_area_undo_redo")
            self.save_from_header(page)
            require(not page.dirty and not self.alerts, "Service save failed")
            current = self.reopen()
            doc = current.document
            # Serialization sorts the cells by column. Compare all saved fields
            # and independently verify the exact set of native grid offsets.
            require(not current.dirty and profile.profile_dict(doc.map_service_profile) == expected,
                    "Building settings changed on reopen")
            services.preflight(doc)
            service = doc.map_service_profile.toilet
            grid = compile_collision_layers(doc.walkability_foundation[1].walkability).to_bytes()
            native = profile.prepare_service_collision(doc.map_service_profile, grid,
                                                       owner_group_ids={service.owner_group_id})
            changed = {i for i, (a, b) in enumerate(zip(grid, native, strict=True)) if a != b}
            require(changed == {y * 100 + x for x, y in service.trigger_cells}, "Wrong collision cells")
            require(all(native[i] == 120 for i in changed), "Wrong service trigger")
            self.checks.append("reopen_preflight_and_compile_four_trigger_cells")
            exported = single_map_expansion.export_expansion_map(
                self.fixture, home / "service.dw1map", root, map_type="exterior")
            library = home / "destination"
            library.mkdir()
            options = {"name": "Service round trip"}
            numbers = set()
            for _ in range(2):
                target = single_map_exchange.import_single_map(
                    exported.source_path, library, root, expected_package_sha256=exported.package_sha256,
                    **options)
                options = {"project": single_map_exchange.load_project(target.path.parents[3])}
                meta = target.path.parent / services.MAP_SERVICE_PROFILE_FILENAME
                restored = json.loads(meta.read_bytes())
                number = json.loads(target.path.read_bytes())["logical_map_id"]
                require(restored == dict(expected, logical_map_id=number), "Service lost during import")
                numbers.add(number)
            require(len(numbers) == 2, "Two map copies share an identity")
            self.checks.append("service_survives_two_single_map_imports")
            selection = EditorSelection("world_group", service.owner_group_id)
            current.scene_tree.setCurrentItem(current.scene_rows[selection])
            tool = current.toilet_service_tool
            tool.section.setChecked(True)
            require(tool.remove_button.isVisible() and tool.remove_button.isEnabled(), "Remove unavailable")
            tool.remove_button.click()
            require(tool.saved() is None and current.dirty, "Remove failed")
            self.window.undo_action.trigger()
            require(tool.saved() == service, "Undo removal failed")
            self.window.redo_action.trigger()
            require(tool.saved() is None, "Redo removal failed")
            self.save_from_header(current)
            require(not current.dirty and not self.alerts, "Save after removal failed")
            third = self.reopen()
            saved = third.document.map_service_profile
            require(not third.dirty and not (saved and saved.toilet), "Removal lost on reopen")
            require(selection in third.scene_rows, "Removal deleted artwork")
            self.checks.append("remove_undo_redo_reopen_keeps_artwork")
            self.phase = "closing"
            self.finish(None)

    report = home / "building.json"
    workspace = room.parents[2]
    require(room.name == "room.json" and room.parents[1].name == "rooms", "Select a test room.json")
    before = inventory(workspace)

    def build(window, projects, loop):
        for folder in ("rooms", "vanilla_maps"):
            if (workspace / folder).exists():
                shutil.copytree(workspace / folder, projects / folder)
        proof = BuildingProof(window, projects / room.relative_to(workspace), loop)
        proof.diagnostic_report = report
        return proof

    status = expansion.run_private_map_interaction_proof(
        report, filesystem_root=root, map_id=24, build_proof=build)
    data = json.loads(report.read_bytes())
    print(data["status"], data["checks"], data.get("reason", ""))
    require(inventory(workspace) == before, "Original project changed")
    require(data["game_source_inputs_unchanged"] and data["closed_after_task_drain"]
            and len(data["checks"]) == (4 if scenery else 5), "Incomplete test")
    return status


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("editor", "filesystem", "room"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--scenery", action="store_true", help="Test the heater library and placement instead")
    args = parser.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    with tempfile.TemporaryDirectory() as working:
        os.environ["DW1EXT_MAP_MAKER_HOME"] = working
        sys.exit(run(args.filesystem.resolve(strict=True), args.room.resolve(strict=True), Path(working), args.scenery))
