"""Check the first encounter of a private single-enemy Play session with an F3 sample."""
from argparse import ArgumentParser
from pathlib import Path
import re


def check(lines, room, model, position, *, escape_to=None, victory=False, defeat=False):
    text = "\n".join(line.rstrip() for line in lines)
    if "Battle could not finish safely" in text or "[enemy-contact-data] refused:" in text:
        raise ValueError("The game reported a problem with this encounter.")
    if text.count("[editor-test-entry] complete=1 ") != 1:
        raise ValueError("Use the complete log of a single Play session.")

    cursor = 0

    def next_event(pattern, message):
        nonlocal cursor
        match = re.search(pattern, text[cursor:], flags=re.MULTILINE)
        if not match:
            raise ValueError(message)
        cursor += match.end()
        return match

    next_event(r"\[enemy-contact-data\] authenticated=1$", "Missing enemy contact data.")
    next_event(r"\[enemy-contact-catalog\] installed=1$", "Missing enemy contact catalogue.")
    next_event(rf"\[map-bridge\] transition logical={room} ", "Wrong map transition.")
    for actor in ("player", "partner"):
        next_event(rf"\[editor-test-spawn\] actor={actor} map={room} applied=1$",
                   f"Missing placement for {actor}.")
    actor = next_event(rf"\[entity-init-audit\] call=\d+ logical={model} slot=(\d+) core={model} ",
                       "Expected enemy model missing.")
    slot = int(actor[1])
    if slot < 2:
        raise ValueError("The requested model belongs to the player or partner.")
    next_event(rf"\[editor-test-entry\] complete=1 map={room}$", "Starting map not confirmed.")
    before = cursor
    coords = ",".join(map(str, position))
    next_event(rf"\[editor-play\] label slot={slot} [^\n]*root={coords} [^\n]*role=combat$",
               "Toggle F3 before contact and check the enemy coordinates.")
    next_event(rf"\[editor-play\] drawn map={room} [^\n]*actors=3\b", "Expected one enemy in F3.")
    if "[enemy-contact] phase=" in text[before:cursor]:
        raise ValueError("An encounter started before the first sample.")
    enter = next_event(r"\[enemy-contact\] phase=(\w+) entity=(\d+)", "No battle entry.")
    if enter[1] != "enter" or int(enter[2]) != slot:
        raise ValueError("The sampled enemy did not start the first encounter.")
    first = next_event(r"\[enemy-contact\] phase=([^\n]*)", "Battle did not finish.")
    if "[map-bridge] leave-expansion" in text[before:cursor]:
        raise ValueError("The player left the map before completing the encounter.")
    exit_event = re.fullmatch(r"exit result=(-?\d+) selection-restored=1", first[1])
    if not exit_event:
        raise ValueError("Missing battle result or restored selection.")
    result = int(exit_event[1])
    if result not in (-1, 0, 1):
        raise ValueError("Unrecognised encounter result.")
    if victory:
        if result != 1:
            raise ValueError("Expected a victory.")
        after = cursor
        sample = next_event(r"\[editor-play\] drawn map=(\d+) [^\n]*actors=(\d+)\b",
                            "Toggle F3 again after winning.")
        if (int(sample[1]) != room or int(sample[2]) != 2 or
                "[map-bridge] leave-expansion" in text[after:cursor]):
            raise ValueError("Expected player and partner on the starting map after victory.")
    if defeat and result != -1:
        raise ValueError("Expected a defeat.")
    if escape_to is not None:
        if result != 0:
            raise ValueError("The encounter did not end in escape.")
        leave = next_event(r"\[map-bridge\] leave-expansion target=(\d+)", "No exit after escape.")
        if int(leave[1]) != escape_to:
            raise ValueError("Unexpected destination after escape.")
    return result


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--room", type=int, required=True)
    parser.add_argument("--model", type=int, required=True)
    parser.add_argument("--position", type=int, nargs=3, required=True, metavar=("X", "Y", "Z"))
    outcome = parser.add_mutually_exclusive_group()
    outcome.add_argument("--escape-to", type=int)
    outcome.add_argument("--victory", action="store_true", help="Require a second F3 sample after winning")
    outcome.add_argument("--defeat", action="store_true")
    args = parser.parse_args()
    try:
        with args.log.open(encoding="utf-8", errors="replace") as stream:
            result = check(stream, args.room, args.model, args.position, escape_to=args.escape_to,
                           victory=args.victory, defeat=args.defeat)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print(f"Encounter completed with result {result}. Check the dialogue and visible outcome in game.")
