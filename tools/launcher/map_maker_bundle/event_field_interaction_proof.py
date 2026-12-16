"""Supply model and actor data to the existing synthetic UI exercise only."""
from . import base_event_field_interaction_proof as proof
from ..event_logic_compiler import compile_event_logic_fragment
from ..object_animation_event import ObjectAnimationTarget

DOOR = "0:" + "a" * 64 + ":0:1"


class SyntheticDefaults(proof.EventGraphDefaults):
    def _default_node(self, kind, node_id):
        node = super()._default_node(kind, node_id)
        if node.get("speaker") == "":
            node["speaker"] = "npc"
        if node.get("object_target") == "":
            node["object_target"] = DOOR
        return node


def compile_synthetic(project, **kwargs):
    return compile_event_logic_fragment(
        project, npc_animation_slots={"@player": (0,), "@partner:3": (0,), "npc": (0,)},
        npc_spawn_bindings={"npc": (3, 7, 0)},
        object_animation_bindings={DOOR: ObjectAnimationTarget(DOOR, "Door", 0, 1, ((5, 6),))}, **kwargs)


class FieldProof(proof.EventFieldProof):
    def edit(self, page):
        if self.kind != "travel_vanilla":
            return super().edit(page)

        # The shared test uses expansion map 300. Vanilla uses a byte with
        # 255 reserved. Exercise the highest selectable ID in the real form.
        def vanilla_values(*args, **fields):
            if fields.get("target_map_id") == 300:
                fields["target_map_id"] = 254
            return dict(*args, **fields)

        with proof.patch.object(proof, "dict", vanilla_values, create=True):
            return super().edit(page)


def run_event_field_proof(report_path):
    with proof.patch.object(proof, "EventFieldProof", FieldProof), \
         proof.patch.object(proof, "EventGraphDefaults", SyntheticDefaults), \
         proof.patch.object(proof, "compile_event_logic_fragment", compile_synthetic):
        return proof.run_event_field_proof(report_path)
