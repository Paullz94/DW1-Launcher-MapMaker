"""Check the first F3 actor sample and optional return trip of a private Play session."""
import argparse
from pathlib import Path
import re


def check(lines, room, actors, via=None):
    entry = re.compile(r"\[DW1EXT\]\[editor-test-entry\] complete=1 map=(\d+)\b")
    sample = re.compile(r"\[DW1EXT\]\[editor-play\] drawn map=(\d+) .*?\bactors=(\d+)\b")
    leave = re.compile(r"\[DW1EXT\]\[map-bridge\] leave-expansion target=(\d+)\b")
    arrival = re.compile(r"\[DW1EXT\]\[map-bridge\] logical-warp-complete logical=(\d+)\b")
    title = re.compile(r"\[DW1EXT\]\[loading-title\] create=ready logical=(\d+)\b")
    started = departed = titled = returned = False
    observed = None
    for line in lines:
        if match := entry.search(line):
            if started or int(match[1]) != room:
                raise ValueError("Use the log of a single Play session starting on the requested map.")
            started = True
        if not started:
            continue
        if not departed and observed is None and (match := sample.search(line)):
            if int(match[1]) != room:
                raise ValueError("Toggle F3 on the starting map before leaving.")
            observed = int(match[2])
        if via is None or returned:
            continue
        if not departed and (match := leave.search(line)):
            if int(match[1]) != via:
                raise ValueError("The first exit went to a different original map.")
            departed = True
        if departed and (match := title.search(line)):
            titled |= int(match[1]) == room
        if departed and (match := arrival.search(line)):
            if int(match[1]) != room:
                raise ValueError("The return warp went to another map.")
            returned = True
    if not started:
        raise ValueError("The game did not confirm the starting map.")
    if observed is None:
        raise ValueError("No F3 sample on the starting map. Toggle F3 after the transition finishes.")
    if actors != observed:
        raise ValueError(f"Map {room} expected {actors} actors including the player and partner. F3 reported {observed}.")
    if via is not None:
        if not returned:
            raise ValueError("The game did not confirm the return trip.")
        if not titled:
            raise ValueError("The game did not create an authored loading title during the return trip.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--room", type=int, required=True)
    parser.add_argument("--actors", type=int, required=True, help="Include the player and partner.")
    parser.add_argument("--via", type=int, help="Require a return trip via this original map.")
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8", errors="replace") as stream:
            check(stream, args.room, args.actors, args.via)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print("Log checks passed. Check identities, conversation text and visible titles in the game.")
