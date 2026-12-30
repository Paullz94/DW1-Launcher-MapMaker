"""Compare one saved, stationary Enemy or Boss to its prepared Play MAP, read-only."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

from verify_package import BundledModules


def verify(population, manifest, raw, original_exe):
    from tools.map_editor.map_binary import parse_map_file
    from tools.map_editor.vanilla_workspace import parse_usa_registry

    def expect(name, actual, expected):
        if actual != expected:
            raise ValueError(f"{name} differs from the expected value.")

    expect("NPC count", len(population["npcs"]), 1)
    actor = population["npcs"][0]
    if actor["role"] not in ("boss", "enemy") or actor["movement"]["kind"] != "stationary":
        raise ValueError("Choose a stationary Enemy or Boss.")
    profile = actor.get("combat_profile")
    if not profile:
        raise ValueError("Choose starting settings first.")
    room = manifest["room"]
    expect("Room", room["logical_map_id"], population["logical_map_id"])
    info = manifest["npc_materialization"]
    expect("Actor", info["authored_npc_ids"], [actor["id"]])
    expect("Species", info["authored_species_ids"], [actor["species_id"]])
    expect("Combat data", info["materialized_combat_profiles"], [True])
    expect("Slot", info["map_slots"], [0])
    digest = sha256(raw).hexdigest()
    expect("MAP hash", digest, manifest["assets"]["map"]["sha256"])
    expect("Materialized MAP hash", digest, info["output_sha256"])
    registry = parse_usa_registry(original_exe)
    template = room["authoring_template_map_id"]
    if not isinstance(template, int) or not 0 <= template < len(registry):
        raise ValueError("Unexpected map template.")
    actors = parse_map_file(raw, registry[template].record).elements.digimon
    expect("Prepared NPC count", len(actors), 1)
    entry = actors[0]
    expect("Model", entry.species_id, actor["species_id"])
    expect("Location", entry.position, tuple(actor["position"]))
    expect("Facing", entry.rotation[1], actor["rotation_y"])
    stats = profile["stats"]
    names = ("hp", "mp", "hp", "mp", "offense", "defense", "speed", "brain")
    expect("Battle statistics", entry.stats, tuple(stats[key] for key in names))
    expect("Bits", entry.bits, profile["bits"])
    expect("Attacks", entry.moves, tuple(move["id"] for move in profile["moves"]))
    expect("Attack weights", entry.move_weights, tuple(move["weight"] for move in profile["moves"]))


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("editor", type=Path)
    parser.add_argument("filesystem", type=Path, help="Imported US filesystem")
    parser.add_argument("population", type=Path, help="Saved npc_population.json")
    parser.add_argument("prepared", type=Path, help="Prepared .MAP beside expansion-room.json")
    args = parser.parse_args()
    sys.meta_path.insert(0, BundledModules(args.editor.resolve(strict=True)))
    try:
        verify(json.loads(args.population.read_bytes()),
               json.loads(args.prepared.with_name("expansion-room.json").read_bytes()),
               args.prepared.read_bytes(), (args.filesystem / "SLUS_010.32").read_bytes())
    except (OSError, KeyError, TypeError, IndexError, ValueError) as error:
        parser.exit(1, f"Could not verify the prepared encounter. {error}\n")
    print("Prepared map matches the saved model, position, facing, statistics, Bits and attacks.")
