"""Verify one private save, Continue, both guides and a trip back to the saved room."""
import argparse
from pathlib import Path
import re


_ENTRY = re.compile(r"^\[DW1EXT\]\[([^]]+)\] (.*)$")
_BRIDGE = {"logical-resume-armed", "logical-resume-context", "leave-expansion",
           "logical-warp-armed", "logical-warp-rewrite", "logical-warp-change-map",
           "logical-warp-complete"}


def events(lines):
    for line in lines:
        match = _ENTRY.fullmatch(line.strip())
        if not match:
            continue
        tag, body = match.groups()
        parts = body.split()
        if not parts:
            continue
        if tag == "map-bridge" and parts[0] in _BRIDGE:
            tag = parts.pop(0)
        elif tag == "map-resume" and body.startswith("action="):
            tag = parts.pop(0)[7:]
        elif tag == "loading-title" and body.startswith("create="):
            pass
        elif tag not in ("owned-npc", "entity-init-audit", "event-progress"):
            continue
        fields = {}
        for word in parts:
            key, sep, value = word.partition("=")
            if sep:
                if key in fields:
                    raise ValueError(f"Duplicate {key} in {tag}.")
                fields[key] = value
        if tag == "entity-init-audit" and fields.get("slot") not in ("2", "3"):
            continue
        yield tag, fields


def require(record, expected, **values):
    tag, fields = record
    if tag != expected:
        raise ValueError(f"Expected {expected}, found {tag}.")
    for key, value in values.items():
        if fields.get(key) != str(value):
            raise ValueError(f"Unexpected or missing {key} in {tag}.")
    return fields


def check(saved, resumed, *, room, via, models):
    # The progress write commits the revision used by Continue. The preceding
    # map record can carry a different revision.
    writes = [r for r in events(saved) if r[0] in {
        "save-expansion", "save-clear-vanilla", "event-progress"}]
    if len(writes) < 2:
        raise ValueError("Missing save record or progress write.")
    state = require(writes[-2], "save-expansion", logical=room, result=0, bytes=336)
    for key in ("slot", "physical", "exit", "previous", "checksum", "revision"):
        if not re.fullmatch(r"[0-9]+", state.get(key, "")):
            raise ValueError(f"Invalid saved {key}.")
    if not re.fullmatch(r"0x[0-9a-fA-F]+", state.get("fingerprint", "")):
        raise ValueError("Missing map fingerprint.")
    progress = require(writes[-1], "event-progress", operation=1, ready=1, result=0, slot=state["slot"])
    revision = progress.get("revision", "")
    if not re.fullmatch(r"[1-9][0-9]*", revision):
        raise ValueError("Missing committed progress revision.")

    steps = iter(events(resumed))

    def expect(tag, **fields):
        require(next(steps, ("end of log", {})), tag, **fields)

    def guides():
        for slot, model in enumerate(models, 2):
            expect("entity-init-audit", logical=model, slot=slot)

    def talk(slot):
        for phase in (2, 4):
            expect("owned-npc", phase=phase, map=room, slot=slot)

    identity = dict(logical=room, physical=state["physical"])
    warp = dict(identity, exit=state["exit"], slot=state["previous"])
    expect("logical-resume-armed", **identity)
    expect("load-resume-armed", **identity, result=0, revision=revision, slot=state["slot"],
           exit=state["exit"], previous=state["previous"], checksum=state["checksum"],
           fingerprint=state["fingerprint"])
    expect("event-progress", operation=2, ready=1, result=0, revision=revision, slot=state["slot"])
    expect("logical-resume-context", **identity, source="load-map")
    guides()
    talk(0)
    expect("leave-expansion", target=via)
    expect("logical-warp-armed", **warp)
    expect("loading-title", **identity, create="ready")
    expect("logical-warp-rewrite", **warp)
    expect("logical-warp-change-map", **warp)
    guides()
    expect("logical-warp-complete", **warp)
    talk(0)
    talk(1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("save_log", type=Path)
    parser.add_argument("continue_log", type=Path)
    parser.add_argument("--room", type=int, required=True)
    parser.add_argument("--via", type=int, required=True)
    parser.add_argument("--models", nargs=2, type=int, required=True)
    args = parser.parse_args()
    try:
        with args.save_log.open(encoding="utf-8", errors="replace") as saved, \
                args.continue_log.open(encoding="utf-8", errors="replace") as resumed:
            check(saved, resumed, room=args.room, via=args.via, models=args.models)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print("Resume, progress, return trip and three completed conversations confirmed.")
