"""Use authored loading titles for US expansions during portable Play."""
from dataclasses import replace

from .base_editor_test_content_build import *
from . import base_editor_test_content_build as original
from .editor_loading_titles import editor_title_plan

_make_plan = original._editor_content_plan


def _editor_content_plan(controller, snapshot, room_package, filesystem_root, implementation):
    plan, music = _make_plan(controller, snapshot, room_package, filesystem_root, implementation)
    if room_package.package.manifest.expansion_rooms and "editor_expansion_titles" not in plan.configuration:
        candidate = replace(plan, configuration={**plan.configuration, "editor_expansion_titles": True,
                                                  "editor_event_titles": 1, "editor_npc_variants": 1})
        if editor_title_plan(candidate):
            plan = candidate
    return plan, music


# Planning, cache lookup and compilation must all see the same option.
original._editor_content_plan = _editor_content_plan
_build_editor_content = original._build_editor_content


# Event maps take a second route through the native input builders. Scope the
# retail font to that operation, including its repeated verification pass.
from contextvars import ContextVar
from functools import wraps
from . import editor_loading_titles as _titles
from .map_loading_title_layout import load_usa_loading_font_metrics, USA_EXECUTABLE_SHA256
from tools.launcher import vanilla_layer_expansion_inputs as _layers

_event_plan = ContextVar("event_title_plan", default=None)
_original_font = _titles.ordinary_title_font


def _event_font(plan, executable):
    if plan is _event_plan.get() and editor_title_plan(plan):
        return load_usa_loading_font_metrics(executable)
    return _original_font(plan, executable)


def _with_event_font(prepare, index):
    @wraps(prepare)
    def stage(self, *args, **kwargs):
        context = args[index] if len(args) > index else kwargs["context"]
        if not editor_title_plan(context.plan) or kwargs.get("loading_titles"):
            return prepare(self, *args, **kwargs)
        token = _event_plan.set(context.plan)
        try:
            return prepare(self, *args, **kwargs)
        finally:
            _event_plan.reset(token)
    return stage


def _editor_receipt(plan, details, rooms):
    if not editor_title_plan(plan) or "ordinary_loading_title_count" not in details:
        return details
    checked = dict(details)
    count = checked.pop("ordinary_loading_title_count")
    digest = checked.pop("ordinary_loading_font_source_sha256", None)
    if (type(count) is not int or count < 1 or count != rooms
            or digest != USA_EXECUTABLE_SHA256 or "editor_loading_title_count" in checked):
        raise ValueError("The test map names do not match the prepared maps and US game font.")
    checked["editor_loading_title_count"] = count
    return checked


_normalize = _layers.prepare_normalized_expansion_inputs
_prepare_events = original.NativeRuntimeContentCompiler._prepare_editor_event_content


def _normalized_inputs(request, context, normalized, root):
    bundle = _normalize(request, context, normalized, root)
    metadata = bundle["metadata"]
    checked = _editor_receipt(context.plan, metadata, len(metadata["rooms"]))
    return bundle if checked is metadata else {**bundle, "metadata": checked}


def _event_inputs(self, context, pending):
    details, selected, verify = _prepare_events(self, context, pending)
    return _editor_receipt(context.plan, details, details["expansion_rooms"]), selected, verify


_titles.ordinary_title_font = _event_font
_layers.prepare_normalized_expansion_inputs = _normalized_inputs
original.NativeRuntimeContentCompiler._prepare_editor_event_content = _event_inputs
for _method, _index in (("materialize_staged_owned_npc_native_inputs", 1),
                        ("materialize_staged_spatial_native_inputs", 0),
                        ("_materialize_staged_enemy_room_inputs", 0)):
    _class = original.DW1ModContentCompiler
    setattr(_class, _method, _with_event_font(getattr(_class, _method), _index))


# Older projects can store a partner ID for species with a separate NPC
# model. Play must ask for the same model the room writer put in its MAP.
from . import room_script_compiler as _scripts, owned_npc_script_source as _owned
from .room_species_variants import build_vanilla_room_species_aliases

_room_aliases = ContextVar("editor_room_aliases", default=None)
_entry = _scripts._room_entry_instructions
_build = original._build_editor_content


@wraps(_entry)
def _entry_models(*, npcs_by_id, **kwargs):
    aliases = _room_aliases.get()
    if aliases:
        npcs_by_id = dict(npcs_by_id)
        for key, npc in npcs_by_id.items():
            if npc.get("role") != "ambient" or npc.get("joins_battle"):
                continue
            species = npc["species_id"]
            chosen = aliases.get(species, species)
            if chosen != species:
                npcs_by_id[key] = dict(npc, species_id=chosen)
    return _entry(npcs_by_id=npcs_by_id, **kwargs)


@wraps(_build)
def _build_editor_content(controller, snapshot, runtime, room_package, filesystem_root, **kwargs):
    aliases = None
    if room_package.package.manifest.expansion_rooms:
        aliases = build_vanilla_room_species_aliases(filesystem_root)
    token = _room_aliases.set(aliases)
    try:
        return _build(controller, snapshot, runtime, room_package, filesystem_root, **kwargs)
    finally:
        _room_aliases.reset(token)


_scripts._room_entry_instructions = _owned._room_entry_instructions = _entry_models
original._build_editor_content = _build_editor_content
