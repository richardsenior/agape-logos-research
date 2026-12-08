from __future__ import annotations

from pathlib import Path
from typing import Any
import random

from .io_utils import stable_hash, write_json


Element = tuple[int, int]


def d4_elements() -> list[Element]:
    return [(r, f) for f in range(2) for r in range(4)]


def d4_mul(left: Element, right: Element) -> Element:
    r1, f1 = left
    r2, f2 = right
    return ((r1 + (-1 if f1 else 1) * r2) % 4, (f1 + f2) % 2)


def d4_label(value: Element) -> str:
    r, f = value
    return f"R{r}" if not f else f"R{r}F"


def reference_machine_spec() -> dict[str, Any]:
    elements = d4_elements()
    states = [d4_label(item) for item in elements]
    generators = {"ROTATE": (1, 0), "REFLECT": (0, 1)}
    transitions = {
        action: {d4_label(state): d4_label(d4_mul(state, generator)) for state in elements}
        for action, generator in generators.items()
    }
    outputs = {d4_label(state): int(state == (0, 0)) for state in elements}
    return {
        "schema_version": "MRK-RIL-ADAPTER-SOURCE-1.0",
        "adapter_id": "FORMAL_D4_ROOTED_ACCEPTOR_REFERENCE_v1",
        "pillar": "formal_geometry_topology",
        "kind": "finite_machine",
        "evidence_level": "EXHAUSTIVE",
        "claims_boundary": "Finite rooted D4 acceptor used only to validate the compiler and blind bisimulation evaluator.",
        "core_primitives": ["ROUTE", "WRITE", "RECHART"],
        "requests_extend": False,
        "allow_action_permutation": True,
        "machine": {
            "states": states,
            "actions": list(generators),
            "initial_state": "R0",
            "outputs": outputs,
            "transitions": transitions,
        },
    }


def generate_opaque_challenges(seed: int = 2402) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any]]:
    rng = random.Random(seed)
    source = reference_machine_spec()
    src_machine = source["machine"]
    src_states = list(src_machine["states"])
    src_actions = list(src_machine["actions"])

    opaque_states = [f"X{index:02d}_{rng.randrange(16**8):08x}" for index in range(len(src_states))]
    rng.shuffle(opaque_states)
    state_forward = dict(zip(src_states, opaque_states))
    state_inverse = {target: source_state for source_state, target in state_forward.items()}

    opaque_actions = [f"G{index}_{rng.randrange(16**6):06x}" for index in range(len(src_actions))]
    rng.shuffle(opaque_actions)
    action_forward = dict(zip(src_actions, opaque_actions))
    action_inverse = {target: source_action for source_action, target in action_forward.items()}

    target_transitions: dict[str, dict[str, str]] = {}
    for source_action, target_action in action_forward.items():
        target_transitions[target_action] = {
            state_forward[source_state]: state_forward[target_state]
            for source_state, target_state in src_machine["transitions"][source_action].items()
        }
    target_outputs = {state_forward[state]: value for state, value in src_machine["outputs"].items()}
    exact = {
        "schema_version": "MRK-RIL-ADAPTER-SOURCE-1.0",
        "adapter_id": "FORMAL_OPAQUE_D4_BLIND_TARGET_v1",
        "pillar": "sealed_formal_holdout",
        "kind": "finite_machine",
        "evidence_level": "EXHAUSTIVE",
        "claims_boundary": "Opaque state/action labels; evaluator is not given the hidden isomorphism.",
        "core_primitives": ["ROUTE", "WRITE", "RECHART"],
        "requests_extend": False,
        "allow_action_permutation": True,
        "machine": {
            "states": opaque_states,
            "actions": opaque_actions,
            "initial_state": state_forward[src_machine["initial_state"]],
            "outputs": target_outputs,
            "transitions": target_transitions,
        },
    }

    near_miss = {**exact, "adapter_id": "FORMAL_OPAQUE_D4_SINGLE_EDGE_NEAR_MISS_v1"}
    near_machine = {
        **exact["machine"],
        "outputs": dict(exact["machine"]["outputs"]),
        "transitions": {action: dict(table) for action, table in exact["machine"]["transitions"].items()},
    }
    near_miss["machine"] = near_machine
    chosen_action = opaque_actions[0]
    candidate_states = [state for state in opaque_states if state != near_machine["initial_state"]]
    chosen_state = candidate_states[0]
    original_target = near_machine["transitions"][chosen_action][chosen_state]
    alternative = next(state for state in opaque_states if state not in {original_target, chosen_state})
    near_machine["transitions"][chosen_action][chosen_state] = alternative

    key = {
        "seed": seed,
        "state_forward": state_forward,
        "state_inverse": state_inverse,
        "action_forward": action_forward,
        "action_inverse": action_inverse,
        "near_miss_mutation": {
            "opaque_action": chosen_action,
            "opaque_state": chosen_state,
            "original_target": original_target,
            "mutated_target": alternative,
        },
        "exact_target_sha256": stable_hash(exact),
        "near_miss_sha256": stable_hash(near_miss),
    }
    return exact, near_miss, key


def write_formal_challenges(root: Path, seed: int = 2402) -> dict[str, Any]:
    reference = reference_machine_spec()
    exact, near_miss, key = generate_opaque_challenges(seed)
    write_json(root / "adapters/formal_reference_d4.json", reference)
    write_json(root / "sealed/formal_opaque_exact.json", exact)
    write_json(root / "sealed/formal_opaque_near_miss.json", near_miss)
    write_json(root / "unblind/formal_hidden_isomorphism_key.json", key)
    return {
        "reference_sha256": stable_hash(reference),
        "exact_sha256": stable_hash(exact),
        "near_miss_sha256": stable_hash(near_miss),
        "unblind_key_sha256": stable_hash(key),
        "seed": seed,
    }
