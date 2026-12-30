"""Resolve friendly model variants only in a playable export's private snapshot."""
from contextvars import ContextVar
from functools import wraps
import hashlib
import json
from pathlib import Path

from .base_community_project_package import *
from . import base_community_project_package as original, saved_room_package as saved
from .npc_population_project import validate_npc_population_project
from .room_species_variants import build_vanilla_room_species_aliases

_export = ContextVar("launcher_export", default=None)
_capture = saved._capture_saved_room_sources


def __getattr__(name):
    return getattr(original, name)


def _models(body, aliases):
    population = json.loads(body)
    validate_npc_population_project(population)
    # Scheduled spawn groups have their own compiler, which checks both
    # sides of the binding. Combat models require an exact source match.
    if population["schema_version"] == 6:
        return body
    changed = False
    for npc in population["npcs"]:
        if npc.get("role") != "ambient" or npc.get("joins_battle"):
            continue
        model = npc["species_id"]
        target = aliases.get(model, model)
        if target != model:
            npc["species_id"] = target
            changed = True
    if not changed:
        return body
    validate_npc_population_project(population)
    return (json.dumps(population, sort_keys=True, indent=2) + "\n").encode("utf-8")


@wraps(_capture)
def _playable_sources(*args, **kwargs):
    captured = _capture(*args, **kwargs)
    scope = _export.get()
    if scope is None or kwargs["manifest_identity"].get("id") == "dw1ext.editor-test":
        return captured
    root, scratch = scope
    manifest, sources, hashes, allocations, fingerprint, verify = captured
    files, archive_hashes = dict(sources), dict(hashes)
    aliases = None
    for i, (name, source) in enumerate(sources.items()):
        if not name.endswith("/npc_population.json"):
            continue
        path = saved.require_unaliased_output_path(source)
        data = saved.native_file_path(path).read_bytes()
        if hashlib.sha256(data).hexdigest() != hashes[name]:
            raise ValueError("NPC settings changed during export. Save the map and try again.")
        if aliases is None:
            aliases = build_vanilla_room_species_aliases(root)
        body = _models(data, aliases)
        if data == body:
            continue
        target = scratch / f"population-{i}.json"
        with saved.native_file_path(target).open("xb") as stream:
            stream.write(body)
        files[name] = target
        archive_hashes[name] = hashlib.sha256(body).hexdigest()
    if archive_hashes == hashes:
        return captured
    # Keep the original verifier bound to its unchanged input dictionaries.
    # The package writer independently compares the ZIP with archive_hashes.
    verify()
    return manifest, files, archive_hashes, allocations, fingerprint, verify


@wraps(original.export_project_package)
def export_project_package(room_path, output_path=None, **options):
    root = options.get("filesystem_root")
    if options.get("artifact_kind") != "playable_mod" or root is None:
        return original.export_project_package(room_path, output_path, **options)
    with original.NativeTemporaryDirectory(prefix="map-launcher-models-") as directory:
        token = _export.set((Path(root), Path(directory)))
        try:
            return original.export_project_package(room_path, output_path, **options)
        finally:
            _export.reset(token)


saved._capture_saved_room_sources = _playable_sources
