"""Run Map Maker's Windows UI diagnostics one by one in a private local folder."""
import argparse
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import sys

SYNTHETIC = ("events", "event-fields", "graph-performance", "graph-branches")
SCENARIOS = SYNTHETIC + (
    "spawn-points", "layout-persistence", "vanilla-map", "expansion-map",
    "foreground-map", "foreground-wizard", "camera-assets", "depth-assets",
    "weather-map", "vanilla-scripts", "vanilla-disc", "navigation", "specialists",
    "application", "navigation-stress", "standalone-visual", "room-scripts",
    "npc-project", "custom-items", "island", "resources", "objects-profile",
    "browser-readiness",
)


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
    passed = (process.returncode == 0 and result.get("status") == "passed"
              and result.get("game_source_inputs_unchanged", True) is True)
    print("PASS" if passed else "FAILED", scenario, len(result.get("checks", [])), flush=True)
    return passed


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
        parser.error("The copied-disc scenario needs --cue.")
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
