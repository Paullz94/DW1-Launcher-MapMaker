"""Check a private launcher trip with a single stationary boss on the second visit."""
import argparse
from pathlib import Path
import re


def check(lines, room, via, warp, model):
    # Keep only milestones so a failed first visit cannot silently be skipped.
    markers = ("[enemy-contact-catalog]", "[map-bridge] logical-warp-armed",
               "[map-bridge] logical-warp-rewrite", "[map-bridge] logical-warp-change-map",
               "[loading-title] create=", "[map-bridge] transition logical=",
               "[map-bridge] logical-warp-complete", "[map-bridge] leave-expansion",
               "[enemy-contact] phase=")
    events = []
    loading = False
    for line in lines:
        if any(s in line for s in ("[editor-test-entry]", "Battle could not finish safely",
                                   "[enemy-contact-data] refused:")):
            raise ValueError("Expected a complete launcher session without encounter errors.")
        if "[map-bridge] logical-warp-armed" in line:
            loading = True
        if "[map-bridge] logical-warp-complete" in line:
            loading = False
        if any(s in line for s in markers) or (loading and "[entity-init-audit]" in line):
            events.append(line.strip())

    milestones = iter(events)

    def expect(pattern, message):
        match = re.search(pattern, next(milestones, ""))
        if not match:
            raise ValueError(message)
        return match

    expect(r"\[enemy-contact-catalog\] installed=1$", "Missing enemy contact catalogue.")
    physical = None
    for visit in (1, 2):
        start = expect(rf"logical-warp-armed logical={room} physical=(\d+) exit={via} slot={warp}$",
                       f"Wrong entrance on visit {visit}.")
        if physical is not None and physical != start[1]:
            raise ValueError("The second visit used a different physical map.")
        physical = start[1]
        destination = rf"logical={room} physical={physical}"
        expect(rf"\[loading-title\] create=ready {destination} lines=[1-9]\d*\b",
               "Missing map title registration.")
        expect(rf"logical-warp-rewrite {destination} exit={via} slot={warp}$",
               "Unexpected destination during warp preparation.")
        expect(rf"\[map-bridge\] transition {destination} exit={via} .*script-binding=expansion ",
               "Missing map transition or script binding.")
        expect(rf"logical-warp-change-map {destination} exit={via} slot={warp}$",
               "Unexpected destination during map change.")
        expect(rf"\[entity-init-audit\] call=\d+ logical={model} slot=2 core={model} ",
               "Expected one boss in slot 2.")
        expect(rf"logical-warp-complete {destination} exit={via} slot={warp}$",
               "Map arrival was not confirmed.")
        if visit == 1:
            expect(rf"leave-expansion target={via}$", "The return warp went to the wrong map.")
    expect(r"\[enemy-contact\] phase=enter entity=2$", "Unexpected battle participant.")
    expect(r"\[enemy-contact\] phase=exit result=1 selection-restored=1$",
           "Missing victory or restored selection.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    for name in ("room", "via", "warp", "model"):
        parser.add_argument("--" + name, type=int, required=True)
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8", errors="replace") as stream:
            check(stream, args.room, args.via, args.warp, args.model)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print("Both arrivals, the return and victory confirmed. Check the dialogue and rewards in game.")
