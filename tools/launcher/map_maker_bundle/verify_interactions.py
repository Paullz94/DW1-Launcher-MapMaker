"""Run Map Maker's Windows UI diagnostics one by one in a private local folder."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import sys

SYNTHETIC = ("events", "event-fields", "graph-performance", "graph-branches")
# Minimum evidence from the pinned Test 2 diagnostics. A successful process
# exit alone does not establish that the selected scenario ran to completion.
SCENARIOS = {
    "events": ("synthetic_event_ui_interactions", 11),
    "event-fields": ("synthetic_event_field_ui", 7),
    "graph-performance": ("synthetic_graph_performance_ui", 8),
    "graph-branches": ("synthetic_branched_graph_performance_ui", 10),
    "spawn-points": ("npc_spawn_point_authoring", 6),
    "layout-persistence": ("private_layout_persistence_ui", 8),
    "vanilla-map": ("private_vanilla_map_ui_interactions", 14),
    "expansion-map": ("private_expansion_map_ui_interactions", 14),
    "foreground-map": ("private_owned_foreground_map_ui_interactions", 31),
    "foreground-wizard": ("private_foreground_wizard_creation", 12),
    "camera-assets": ("private_camera_asset_editor_workflow", 11),
    "depth-assets": ("private_packaged_depth_asset_editor", 9),
    "weather-map": ("private_weather_authoring_preview_only", 6),
    "vanilla-scripts": ("private_vanilla_script_ui_interactions", 4),
    "vanilla-disc": ("private_qt_original_disc_consistency", 5),
    "navigation": ("private_map_navigation_ui_interactions", 17),
    "specialists": ("private_room_specialist_ui_interactions", 16),
    "application": ("private_application_ui_interactions", 10),
    "navigation-stress": ("private_navigation_stress", 7),
    "standalone-visual": ("private_standalone_visual_ui", 14),
    "room-scripts": ("private_room_script_ui", 11),
    "npc-project": ("private_npc_project_ui", 10),
    "custom-items": ("private_custom_item_ui", 10),
    "island": ("private_island_ui", 11),
    "resources": ("private_resource_ui", 12),
    "objects-profile": ("private_object_profile_ui", 13),
    "browser-readiness": ("private_browser_readiness_ui", 8),
}
MIB = 1024 * 1024


def navigation_memory(report):
    """Use one comparable memory counter throughout the warmed interval."""
    samples = report.get("samples")
    if (report.get("editor_opens") != 50 or report.get("gallery_selections") != 100
            or report.get("roundtrips") != {"vanilla": 25, "expansion": 25}
            or not isinstance(samples, list) or len(samples) != 50):
        raise ValueError("Incomplete navigation run")
    for number, row in enumerate(samples, 1):
        if not isinstance(row, dict) or row.get("open") != number:
            raise ValueError("Missing or out-of-order navigation sample")
        if row.get("surviving_pages") != 0:
            raise ValueError(f"Retired editor still present or unmeasured at opening {number}")

    # The pinned diagnostic starts comparing memory at the tenth opening.
    warmed = samples[9:]
    private = [row.get("private_bytes") for row in warmed]
    if any(type(n) is not int or n < 0 for n in private):
        raise ValueError("Invalid private memory measurement")
    if all(private):
        source, values = "private", private
    elif any(private):
        raise ValueError("Incomplete private memory series")
    else:
        # Some Wine versions return success but always report PrivateUsage=0.
        source = "resident (RSS)"
        values = [row.get("rss_bytes") for row in warmed]
        if any(type(n) is not int or n <= 0 for n in values):
            raise ValueError("No consistent memory measurement")
    span = max(values) - min(values)
    summary = f"{source} range {span / MIB:.2f} MiB across openings 10 to 50"
    if span > 64 * MIB:
        raise ValueError(f"Memory limit of 64 MiB exceeded, {summary}")
    return summary


def verify_report(scenario, result):
    scope, minimum = SCENARIOS[scenario]
    if not isinstance(result, dict) or result.get("scope") != scope:
        raise ValueError("Report belongs to a different scenario or has no scope")
    if result.get("status") != "passed":
        raise ValueError(result.get("reason") or "Scenario did not pass")
    if result.get("frozen") is not True or result.get("closed_after_task_drain") is not True:
        raise ValueError("Missing packaged editor or safe shutdown evidence")
    checks = result.get("checks")
    if (not isinstance(checks, list) or len(checks) < minimum
            or not all(isinstance(item, str) and item.strip() for item in checks)
            or len(set(checks)) != len(checks)):
        raise ValueError(f"Expected at least {minimum} distinct checks without duplicates")
    if scenario not in SYNTHETIC:
        count = result.get("game_source_files_checked")
        if (result.get("private_game_inputs_used") is not True
                or result.get("temporary_authoring_only") is not True
                or type(count) is not int or count < 1
                or result.get("game_source_inputs_unchanged") is not True):
            raise ValueError("Missing evidence of temporary edits and unchanged game files")
    if scenario == "vanilla-disc":
        raw = result.get("raw_files_matched")
        if (result.get("disc_files_matched") != result["game_source_files_checked"]
                or type(raw) is not int or not 0 <= raw <= result["disc_files_matched"]
                or result.get("disc_export_performed") is not False
                or result.get("original_cue_bin_unchanged") is not True
                or not {"import_matches_all_disc_extents", "original_cue_bin_hashes_unchanged",
                        "legacy_disc_writer_hidden"}.issubset(checks)):
            raise ValueError("Missing or inconsistent read-only disc comparison evidence")
        return f'{result["disc_files_matched"]} files matched, including {raw} raw files'
    if scenario == "navigation-stress":
        return navigation_memory(result)
    return ""


def sha(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def inventory(folder):
    return {path.relative_to(folder): sha(path) for path in folder.rglob("*") if path.is_file()}


def run(args, scenario):
    report = args.output / (scenario + ".json")
    command = [args.editor.name, "--interaction-smoke", scenario]
    if scenario not in SYNTHETIC:
        command.extend(["--root", args.root])
    if scenario == "vanilla-disc":
        command.extend(["--cue", args.cue])
    if args.wine:
        command.insert(0, args.wine)
        # Input paths are already Windows paths. Convert the report path
        # through Wine's default mapping of the host filesystem.
        command.extend(["--report", "Z:" + str(report).replace("/", "\\")])
    else:
        command[0] = str(args.editor)
        command.extend(["--report", str(report)])
    print("Running", scenario, flush=True)
    with report.with_suffix(".log").open("xb") as log:
        process = subprocess.run(command, cwd=args.editor.parent, stdout=log,
                                 stderr=subprocess.STDOUT, timeout=args.timeout)
    if not report.is_file():
        print(f"FAILED {scenario} (exit {process.returncode}, no report)", flush=True)
        return False
    try:
        result = json.loads(report.read_text(encoding="utf-8-sig"))
    except (UnicodeError, ValueError):
        print(f"FAILED {scenario} (unreadable report)", flush=True)
        return False
    try:
        detail = verify_report(scenario, result)
        if process.returncode:
            raise ValueError(f"Process exited with code {process.returncode}")
    except ValueError as error:
        print("FAILED", scenario, str(error), flush=True)
        return False
    print("PASS", scenario, len(result["checks"]), detail, flush=True)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("output", type=Path, help="New folder for private logs and screenshots")
    parser.add_argument("--root", help="Imported US filesystem, as a Windows path")
    parser.add_argument("--cue", help="Private US disc CUE, as a Windows path")
    parser.add_argument("--wine", help="Wine executable on a Linux test host")
    parser.add_argument("--timeout", type=int, default=900)
    parser.add_argument("--only", nargs="+", choices=SCENARIOS)
    args = parser.parse_args()
    args.editor = args.editor.resolve(strict=True)
    args.output = args.output.resolve()
    cases = tuple(dict.fromkeys(args.only or SCENARIOS))
    if args.timeout <= 0:
        parser.error("Use a positive timeout in seconds.")
    if any(case not in SYNTHETIC for case in cases) and not args.root:
        parser.error("The selected scenarios need --root.")
    if "vanilla-disc" in cases and not args.cue:
        parser.error("The read-only disc comparison needs --cue.")
    if args.output.is_relative_to(args.editor.parents[1]):
        parser.error("Keep the report folder outside the application.")
    source = None
    if not args.wine and args.root:
        source = Path(args.root).resolve(strict=True)
        if args.output.is_relative_to(source):
            parser.error("Keep the report folder outside the game source.")
    args.output.mkdir(mode=0o700)
    before = inventory(source) if source else None
    results = {}
    for case in cases:
        try:
            results[case] = run(args, case)
        except subprocess.TimeoutExpired:
            print("TIMEOUT", case, flush=True)
            results[case] = False
            break
        if source and before != inventory(source):
            raise RuntimeError(f"Game files changed during {case}. Stopping verification.")
    print(sum(results.values()), "of", len(cases), "scenarios passed")
    return int(sum(results.values()) != len(cases))


if __name__ == "__main__":
    sys.exit(main())
