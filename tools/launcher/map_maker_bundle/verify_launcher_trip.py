"""Check two arrivals and both guides in a private launcher test log."""
import argparse
from pathlib import Path
import re


def check(lines, room, via, models):
    armed = re.compile(r"\[map-bridge\] logical-warp-armed logical=(\d+)\b")
    title = re.compile(r"\[loading-title\] create=ready logical=(\d+)\b")
    actor = re.compile(r"\[entity-init-audit\] call=\d+ logical=(\d+) slot=(\d+)\b")
    arrival = re.compile(r"\[map-bridge\] logical-warp-complete logical=(\d+)\b")
    leave = re.compile(r"\[map-bridge\] leave-expansion target=(\d+)\b")
    dialogue = re.compile(r"\[owned-npc\] phase=(2|4) map=(\d+) slot=(\d+)\b")
    expected = ((0, 0, 1), (0,))
    visit = count = 0
    phase = "outside"
    talking = None
    for line in lines:
        if match := armed.search(line):
            if phase != "outside" or int(match[1]) != room:
                raise ValueError("Expected a direct trip to the test map.")
            phase = "loading"
            seen = {}
            titled = False
        elif phase == "loading":
            if match := title.search(line):
                titled = int(match[1]) == room
            elif match := actor.search(line):
                seen[int(match[2])] = int(match[1])
            elif match := arrival.search(line):
                if not titled or int(match[1]) != room:
                    raise ValueError("Map arrival or loading title does not match.")
                if (seen.get(2), seen.get(3)) != tuple(models):
                    raise ValueError("Expected both guide models in actor slots 2 and 3.")
                phase = "inside"
        elif phase == "inside":
            if match := dialogue.search(line):
                slot = int(match[3])
                if int(match[2]) != room or count >= len(expected[visit]) or slot != expected[visit][count]:
                    raise ValueError("Expected two talks with the first guide, one with the second, then a return visit.")
                if match[1] == "2" and talking is None:
                    talking = slot
                elif match[1] == "4" and talking == slot:
                    count += 1
                    talking = None
                    if visit == 1:
                        return
                else:
                    raise ValueError("Unpaired conversation start or completion.")
            elif match := leave.search(line):
                if int(match[1]) != via or count != len(expected[visit]):
                    raise ValueError("Incorrect exit destination or unfinished conversation sequence.")
                visit += 1
                count = 0
                phase = "outside"
    raise ValueError("The log ends before the repeat conversation on the second visit.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--room", type=int, required=True)
    parser.add_argument("--via", type=int, required=True)
    parser.add_argument("--models", nargs=2, type=int, required=True)
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8", errors="replace") as stream:
            check(stream, args.room, args.via, args.models)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print("Both arrivals and four conversations confirmed. Check the visible titles and dialogue in the game.")
