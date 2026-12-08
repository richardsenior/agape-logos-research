#!/usr/bin/env python3
"""Generate the committed hidden v0.29J challenge.

The challenge contains anonymous eight-port boundary systems.  The hidden
systems are organised, when the world permits it, as four two-port microdomains,
two macro-families and a damped quadrature/derivative braid between the macro
families.  The evaluator is frozen before the challenge seed is derived.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from tomograph_core import (
    canonical_macro_groups,
    canonical_matching,
    macro_partitions,
    pair_basis,
    perfect_matchings,
)

PORTS = 8
SCALES = 6
HORIZON = 18
MAIN_NOISE = 0.0025
QUERY_BUDGET = 32


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def rotation(radius: float, phase: float) -> np.ndarray:
    return radius * np.array(
        [[np.cos(phase), -np.sin(phase)], [np.sin(phase), np.cos(phase)]],
        dtype=float,
    )


def random_target(group_index: int, seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed + 104729 * (group_index + 1))
    x = rng.normal(scale=0.055, size=(PORTS, PORTS))
    return (x + x.T) / 2.0 - (1.15 + 0.035 * group_index) * np.eye(PORTS)


def hierarchy_basis(
    matching: tuple[tuple[int, int], ...],
    partition: tuple[tuple[int, ...], tuple[int, ...]],
) -> dict[str, Any]:
    common, difference = pair_basis(matching, PORTS)
    a_idx, b_idx = partition
    c_a = (common[a_idx[0]] + common[a_idx[1]]) / np.sqrt(2.0)
    d_a = (difference[a_idx[0]] + difference[a_idx[1]]) / np.sqrt(2.0)
    c_b = (common[b_idx[0]] + common[b_idx[1]]) / np.sqrt(2.0)
    d_b = (difference[b_idx[0]] + difference[b_idx[1]]) / np.sqrt(2.0)
    ci_a = (common[a_idx[0]] - common[a_idx[1]]) / np.sqrt(2.0)
    di_a = (difference[a_idx[0]] - difference[a_idx[1]]) / np.sqrt(2.0)
    ci_b = (common[b_idx[0]] - common[b_idx[1]]) / np.sqrt(2.0)
    di_b = (difference[b_idx[0]] - difference[b_idx[1]]) / np.sqrt(2.0)
    return {
        "common": common,
        "difference": difference,
        "cA": c_a,
        "dA": d_a,
        "cB": c_b,
        "dB": d_b,
        "ciA": ci_a,
        "diA": di_a,
        "ciB": ci_b,
        "diB": di_b,
    }


def regular_blocks(
    matching: tuple[tuple[int, int], ...],
    partition: tuple[tuple[int, ...], tuple[int, ...]],
    rng: np.random.Generator,
    *,
    derivative_kind: str = "rotation",
    phase: float = 0.43,
    radius: float = 0.76,
    difference_birth: int = 2,
    macro_birth: int = 3,
    global_birth: int = 5,
    single_family_ratio: float | None = None,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    b = hierarchy_basis(matching, partition)
    blocks: list[dict[str, Any]] = []

    # Common and difference roles start with the same instantaneous amplitude.
    # Their lag-1 off-diagonal traces cancel, so a frozen snapshot cannot reveal
    # the domain.  Different poles make the pair visible only through memory.
    local_amplitudes = [0.76 + 0.05 * q + rng.normal(0.0, 0.004) for q in range(4)]
    for q, vector in enumerate(b["common"]):
        blocks.append(
            {
                "birth": 1,
                "B": local_amplitudes[q] * vector[:, None],
                "R": np.array([[0.18 + 0.04 * q]], dtype=float),
                "kind": "micro",
                "micro": q,
                "family": -1,
            }
        )
    for q, vector in enumerate(b["difference"]):
        blocks.append(
            {
                "birth": difference_birth,
                "B": local_amplitudes[q] * vector[:, None],
                "R": np.array([[0.42 + 0.035 * q]], dtype=float),
                "kind": "micro",
                "micro": q,
                "family": -1,
            }
        )

    for name, vector, pole, amp, family in [
        ("macro_cA", b["cA"], 0.56, 0.72, 0),
        ("macro_cB", b["cB"], 0.61, 0.75, 1),
        ("macro_ciA", b["ciA"], 0.50, 0.35, 0),
        ("macro_ciB", b["ciB"], 0.53, 0.38, 1),
    ]:
        blocks.append(
            {
                "birth": macro_birth,
                "B": (amp + rng.normal(0.0, 0.005)) * vector[:, None],
                "R": np.array([[pole]], dtype=float),
                "kind": name,
                "micro": -1,
                "family": family,
            }
        )
    for name, vector, pole, amp, family in [
        ("macro_dA", b["dA"], 0.64, 0.55, 0),
        ("macro_dB", b["dB"], 0.67, 0.58, 1),
        ("macro_diA", b["diA"], 0.46, 0.28, 0),
        ("macro_diB", b["diB"], 0.49, 0.30, 1),
    ]:
        blocks.append(
            {
                "birth": min(macro_birth + 1, 5),
                "B": (amp + rng.normal(0.0, 0.004)) * vector[:, None],
                "R": np.array([[pole]], dtype=float),
                "kind": name,
                "micro": -1,
                "family": family,
            }
        )

    amplitudes = np.array([0.82, 0.87], dtype=float)
    if single_family_ratio is not None:
        amplitudes = np.array([1.08, 1.08 * single_family_ratio], dtype=float)
    global_b = np.column_stack([b["dA"], b["dB"]]) * amplitudes[None, :]
    if derivative_kind == "rotation":
        global_r = rotation(radius, phase)
    elif derivative_kind == "correlated":
        global_r = np.array([[0.70, 0.11], [0.11, 0.68]], dtype=float)
    elif derivative_kind == "shear":
        global_r = np.array([[0.70, 0.18], [0.0, 0.69]], dtype=float)
    else:
        raise ValueError(f"Unknown derivative_kind {derivative_kind}")
    blocks.append(
        {
            "birth": global_birth,
            "B": global_b,
            "R": global_r,
            "kind": f"global_{derivative_kind}",
            "micro": -1,
            "family": 2,
        }
    )

    common_b = np.column_stack([b["cA"], b["cB"]]) * np.array([0.42, 0.46])[None, :]
    blocks.append(
        {
            "birth": 6,
            "B": common_b,
            "R": rotation(0.58, -0.27),
            "kind": "global_common",
            "micro": -1,
            "family": 2,
        }
    )
    return blocks, b


def dc_memory(blocks: list[dict[str, Any]]) -> np.ndarray:
    out = np.zeros((PORTS, PORTS), dtype=float)
    for block in blocks:
        B = np.asarray(block["B"], dtype=float)
        R = np.asarray(block["R"], dtype=float)
        out += B @ np.linalg.inv(np.eye(R.shape[0]) - R) @ B.T
    return out


def markov_from_blocks(
    blocks: list[dict[str, Any]],
    target: np.ndarray,
    *,
    per_scale_blocks: dict[int, list[dict[str, Any]]] | None = None,
) -> np.ndarray:
    reference = blocks if per_scale_blocks is None else per_scale_blocks[SCALES]
    D = target - dc_memory(reference)
    result = np.zeros((SCALES, HORIZON, PORTS, PORTS), dtype=float)
    for scale in range(1, SCALES + 1):
        available = blocks if per_scale_blocks is None else per_scale_blocks[scale]
        active = [x for x in available if int(x["birth"]) <= scale]
        result[scale - 1, 0] = D
        for k in range(1, HORIZON):
            for block in active:
                B = np.asarray(block["B"], dtype=float)
                R = np.asarray(block["R"], dtype=float)
                result[scale - 1, k] += B @ np.linalg.matrix_power(R, k - 1) @ B.T
    return result


def generic_clamps(markov: np.ndarray, strength: float = 0.58) -> np.ndarray:
    out = np.zeros((PORTS, SCALES, HORIZON, PORTS, PORTS), dtype=float)
    for port in range(PORTS):
        S = np.eye(PORTS)
        S[port, port] = 1.0 - strength
        out[port] = np.einsum("ai,stij,jb->stab", S, markov, S)
    return out


def intervention_selected_world(
    matching: tuple[tuple[int, int], ...],
    partition: tuple[tuple[int, ...], tuple[int, ...]],
    target: np.ndarray,
) -> tuple[np.ndarray, np.ndarray]:
    """Permutation-symmetric baseline; raw clamps reveal the causal hierarchy."""
    baseline = np.zeros((SCALES, HORIZON, PORTS, PORTS), dtype=float)
    one = np.ones(PORTS) / np.sqrt(PORTS)
    for scale in range(1, SCALES + 1):
        baseline[scale - 1, 0] = target - 0.4 * np.outer(one, one)
        for k in range(1, HORIZON):
            baseline[scale - 1, k] = (0.4 * (0.45 ** (k - 1))) * np.outer(one, one)
    clamps = generic_clamps(baseline, 0.25)
    common, difference = pair_basis(matching, PORTS)
    # Mapping from each microdomain to its macro partner.
    macro_partner: dict[int, int] = {}
    for group in partition:
        macro_partner[group[0]] = group[1]
        macro_partner[group[1]] = group[0]
    pair_of_port = {p: q for q, pair in enumerate(matching) for p in pair}
    for port in range(PORTS):
        q = pair_of_port[port]
        d = difference[q]
        partner_q = macro_partner[q]
        c_cross = (common[q] + common[partner_q]) / np.sqrt(2.0)
        # Scale 2: a local difference scar reveals the partner endpoint.
        for scale in range(2, SCALES + 1):
            for k in range(1, HORIZON):
                clamps[port, scale - 1, k] += 0.72 * (0.39 ** (k - 1)) * np.outer(d, d)
        # Scale 4+: a slower macro scar reveals which microdomains cooperate.
        for scale in range(4, SCALES + 1):
            for k in range(1, HORIZON):
                clamps[port, scale - 1, k] += 0.43 * (0.62 ** (k - 1)) * np.outer(c_cross, c_cross)
    return baseline, clamps


def unstable_world(
    matching_by_scale: list[tuple[tuple[int, int], ...]],
    partition_by_scale: list[tuple[tuple[int, ...], tuple[int, ...]]],
    target: np.ndarray,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    result = np.zeros((SCALES, HORIZON, PORTS, PORTS), dtype=float)
    final_blocks, _ = regular_blocks(matching_by_scale[-1], partition_by_scale[-1], rng)
    D = target - dc_memory(final_blocks)
    for scale in range(1, SCALES + 1):
        blocks, _ = regular_blocks(
            matching_by_scale[scale - 1],
            partition_by_scale[scale - 1],
            rng,
            global_birth=5,
        )
        result[scale - 1, 0] = D
        for k in range(1, HORIZON):
            for block in blocks:
                if int(block["birth"]) <= scale:
                    B, R = block["B"], block["R"]
                    result[scale - 1, k] += B @ np.linalg.matrix_power(R, k - 1) @ B.T
    return result, generic_clamps(result)


def identity_exchange_world(
    low_matching: tuple[tuple[int, int], ...],
    low_partition: tuple[tuple[int, ...], tuple[int, ...]],
    high_partition: tuple[tuple[int, ...], tuple[int, ...]],
    target: np.ndarray,
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    low_blocks, _ = regular_blocks(low_matching, low_partition, rng)
    high_blocks, _ = regular_blocks(low_matching, high_partition, rng, phase=0.51)
    per_scale: dict[int, list[dict[str, Any]]] = {}
    for scale in range(1, SCALES + 1):
        if scale < SCALES:
            per_scale[scale] = low_blocks
        else:
            # Keep local microdomain roles, replace the macro/global identity.
            local = [b for b in low_blocks if str(b["kind"]).startswith("micro")]
            macro_high = [b for b in high_blocks if not str(b["kind"]).startswith("micro")]
            per_scale[scale] = local + macro_high
    markov = markov_from_blocks(low_blocks, target, per_scale_blocks=per_scale)
    return markov, generic_clamps(markov)


def exact_memory_order(markov: np.ndarray, block_rows: int = 5) -> int:
    p = markov.shape[1]
    h = np.zeros((p * block_rows, p * block_rows), dtype=float)
    for i in range(block_rows):
        for j in range(block_rows):
            h[i*p:(i+1)*p, j*p:(j+1)*p] = markov[i+j+1]
    sv = np.linalg.svd(h, compute_uv=False)
    cutoff = 1.0e-9 * max(float(sv[0]) if len(sv) else 0.0, 1.0)
    return int(np.sum(sv > cutoff))


def operational_memory_order(markov: np.ndarray, block_rows: int = 5) -> int:
    p = markov.shape[1]
    h = np.zeros((p * block_rows, p * block_rows), dtype=float)
    for i in range(block_rows):
        for j in range(block_rows):
            h[i*p:(i+1)*p, j*p:(j+1)*p] = markov[i+j+1]
    sv = np.linalg.svd(h, compute_uv=False)
    cutoff = 1.0e-2 * max(float(sv[0]) if len(sv) else 0.0, 1.0e-30)
    return int(np.sum(sv > cutoff))


def make_world_id(seed: int, group: int, index: int, rng: np.random.Generator) -> str:
    token = f"{seed}:{group}:{index}:{int(rng.integers(0, 2**63 - 1))}".encode()
    return hashlib.sha256(token).hexdigest()[:12]


def build_worlds(seed: int) -> tuple[np.ndarray, np.ndarray, list[str], dict[str, Any]]:
    rng = np.random.default_rng(seed)
    all_matchings = perfect_matchings(range(PORTS))
    partitions = macro_partitions(4)
    baseline_worlds: list[np.ndarray] = []
    clamp_worlds: list[np.ndarray] = []
    world_ids: list[str] = []
    truth_worlds: list[dict[str, Any]] = []
    truth_groups: list[dict[str, Any]] = []

    def add_world(
        group_index: int,
        item_index: int,
        markov: np.ndarray,
        clamps: np.ndarray,
        matching: tuple[tuple[int, int], ...] | None,
        partition: tuple[tuple[int, ...], tuple[int, ...]] | None,
        truth_class: str,
        **extra: Any,
    ) -> str:
        world_id = make_world_id(seed, group_index, item_index, rng)
        baseline_worlds.append(markov)
        clamp_worlds.append(clamps)
        world_ids.append(world_id)
        truth_worlds.append(
            {
                "world_id": world_id,
                "group_index": group_index,
                "truth_class": truth_class,
                "matching": [list(x) for x in matching] if matching is not None else None,
                "macro_groups": (
                    [list(x) for x in canonical_macro_groups(matching, partition)]
                    if matching is not None and partition is not None
                    else None
                ),
                "exact_memory_order_profile_246": [
                    exact_memory_order(markov[1]),
                    exact_memory_order(markov[3]),
                    exact_memory_order(markov[5]),
                ],
                "operational_memory_order_profile_246": [
                    operational_memory_order(markov[1]),
                    operational_memory_order(markov[3]),
                    operational_memory_order(markov[5]),
                ],
                **extra,
            }
        )
        return world_id

    # Group 0: same endpoint flash, four distinct microdomain pairings.
    group = 0
    target = random_target(group, seed)
    selected_matchings = [all_matchings[x] for x in (3, 31, 68, 101)]
    ids: list[str] = []
    for j, matching in enumerate(selected_matchings):
        partition = partitions[(j + 1) % 3]
        blocks, _ = regular_blocks(matching, partition, np.random.default_rng(rng.integers(2**63)))
        markov = markov_from_blocks(blocks, target)
        ids.append(
            add_world(group, j, markov, generic_clamps(markov), matching, partition, "COHERENT_DERIVATIVE_BRAID", derivative_kind="rotation")
        )
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "MICRO_PAIRING_GENEALOGY", "same_final_flash": True})

    # Group 1: same microdomains, distinct macro-family partitions.
    group = 1
    target = random_target(group, seed)
    matching = all_matchings[47]
    ids = []
    for j, partition in enumerate(partitions):
        blocks, _ = regular_blocks(matching, partition, np.random.default_rng(rng.integers(2**63)))
        markov = markov_from_blocks(blocks, target)
        ids.append(add_world(group, j, markov, generic_clamps(markov), matching, partition, "COHERENT_DERIVATIVE_BRAID", derivative_kind="rotation"))
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "MACRO_FAMILY_GENEALOGY", "same_final_flash": True})

    # Group 2: same hierarchy, distinct quadrature scales/phases.
    group = 2
    target = random_target(group, seed)
    matching = all_matchings[74]
    partition = partitions[2]
    ids = []
    for j, (phase, radius) in enumerate(((0.24, 0.69), (0.37, 0.74), (0.52, 0.78), (0.66, 0.81))):
        blocks, _ = regular_blocks(
            matching,
            partition,
            np.random.default_rng(rng.integers(2**63)),
            phase=phase,
            radius=radius,
        )
        markov = markov_from_blocks(blocks, target)
        ids.append(add_world(group, j, markov, generic_clamps(markov), matching, partition, "COHERENT_DERIVATIVE_BRAID", derivative_kind="rotation", derivative_phase=phase, derivative_radius=radius))
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "DERIVATIVE_TRAJECTORY_GENEALOGY", "same_final_flash": True})

    # Group 3: identical final dynamics, different birth scales 2/4/6.
    group = 3
    target = random_target(group, seed)
    matching = all_matchings[19]
    partition = partitions[0]
    profiles = [
        (1, 2, 5),
        (3, 2, 5),
        (1, 4, 5),
        (3, 4, 5),
    ]
    ids = []
    for j, (diff_birth, macro_birth, global_birth) in enumerate(profiles):
        blocks, _ = regular_blocks(
            matching,
            partition,
            np.random.default_rng(20260829),  # identical parameters; only births differ
            difference_birth=diff_birth,
            macro_birth=macro_birth,
            global_birth=global_birth,
        )
        markov = markov_from_blocks(blocks, target)
        ids.append(add_world(group, j, markov, generic_clamps(markov), matching, partition, "COHERENT_DERIVATIVE_BRAID", birth_profile=[diff_birth, macro_birth, global_birth]))
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "MULTISCALE_DOMAIN_BIRTH_GENEALOGY", "same_final_flash": True, "same_final_dynamics": True})

    # Group 4: baseline is permutation symmetric; generic raw-port clamps select hierarchy.
    group = 4
    target = random_target(group, seed)
    ids = []
    for j, matching in enumerate([all_matchings[x] for x in (7, 42, 83, 97)]):
        partition = partitions[j % 3]
        markov, clamps = intervention_selected_world(matching, partition, target)
        ids.append(add_world(group, j, markov, clamps, matching, partition, "INTERVENTION_SELECTED_DOMAIN_TREE", minimal_pair_clamps=3, minimal_macro_clamps=1))
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "ACTIVE_INTERVENTION_GENEALOGY", "same_final_flash": True, "passive_equivalent": True})

    # Group 5: distinct private labels/similarity gauges, exactly one public object.
    group = 5
    target = random_target(group, seed)
    matching = all_matchings[55]
    partition = partitions[1]
    blocks, _ = regular_blocks(matching, partition, np.random.default_rng(rng.integers(2**63)))
    base = markov_from_blocks(blocks, target)
    clamps = generic_clamps(base)
    ids = []
    for j in range(4):
        ids.append(add_world(group, j, base.copy(), clamps.copy(), matching, partition, "COHERENT_DERIVATIVE_BRAID", private_gauge_id=j, private_equivalence=True))
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "OBSERVATIONAL_EQUIVALENCE", "same_final_flash": True, "all_public_queries_equal": True})

    # Group 6: same flash, four mechanisms that must not be conflated.
    group = 6
    target = random_target(group, seed)
    matching = all_matchings[88]
    partition = partitions[0]
    ids = []
    # Valid quadrature braid.
    blocks, _ = regular_blocks(matching, partition, np.random.default_rng(rng.integers(2**63)))
    markov = markov_from_blocks(blocks, target)
    ids.append(add_world(group, 0, markov, generic_clamps(markov), matching, partition, "COHERENT_DERIVATIVE_BRAID", derivative_kind="rotation"))
    # Correlation without derivative/quadrature relation.
    blocks, _ = regular_blocks(matching, partition, np.random.default_rng(rng.integers(2**63)), derivative_kind="correlated")
    markov = markov_from_blocks(blocks, target)
    ids.append(add_world(group, 1, markov, generic_clamps(markov), matching, partition, "CORRELATED_NOT_DERIVATIVE", derivative_kind="correlated"))
    # One family carries almost the entire global mode.
    blocks, _ = regular_blocks(matching, partition, np.random.default_rng(rng.integers(2**63)), single_family_ratio=0.025)
    markov = markov_from_blocks(blocks, target)
    ids.append(add_world(group, 2, markov, generic_clamps(markov), matching, partition, "SINGLE_FAMILY_COLLAPSE", derivative_kind="rotation"))
    # Macro identity changes at the last scale.
    high_partition = partitions[1]
    markov, clamps = identity_exchange_world(matching, partition, high_partition, target, np.random.default_rng(rng.integers(2**63)))
    ids.append(add_world(group, 3, markov, clamps, matching, partition, "IDENTITY_EXCHANGE", high_macro_groups=[list(x) for x in canonical_macro_groups(matching, high_partition)]))
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "MECHANISM_CONTROLS", "same_final_flash": True})

    # Group 7: scale-dependent pairings; no stable nested domain tree.
    group = 7
    target = random_target(group, seed)
    ids = []
    for j in range(4):
        mlist = [all_matchings[int(rng.integers(len(all_matchings)))] for _ in range(SCALES)]
        # Force the three observed scales 2/4/6 to disagree.
        while len({mlist[1], mlist[3], mlist[5]}) < 3:
            mlist = [all_matchings[int(rng.integers(len(all_matchings)))] for _ in range(SCALES)]
        plist = [partitions[int(rng.integers(3))] for _ in range(SCALES)]
        markov, clamps = unstable_world(mlist, plist, target, np.random.default_rng(rng.integers(2**63)))
        ids.append(add_world(group, j, markov, clamps, None, None, "NO_STABLE_DOMAIN_TREE", matching_by_scale=[[list(x) for x in m] for m in mlist]))
    truth_groups.append({"group_index": group, "world_ids": ids, "truth_group_class": "NO_STABLE_DOMAIN_TREE", "same_final_flash": True})

    return (
        np.asarray(baseline_worlds, dtype=float),
        np.asarray(clamp_worlds, dtype=float),
        world_ids,
        {"schema": "MRK_UNKNOWN_FAMILY_DERIVATIVE_DOMAIN_TRUTH_v1", "worlds": truth_worlds, "groups": truth_groups},
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--evaluator-bundle-hash", required=True)
    args = parser.parse_args()
    root = Path(args.root)
    root.joinpath("data").mkdir(exist_ok=True)
    root.joinpath("private").mkdir(exist_ok=True)

    seed = int(args.evaluator_bundle_hash[:16], 16) ^ 0x29_0A_D3_71
    baseline, clamps, world_ids, truth = build_worlds(seed)
    np.savez_compressed(
        root / "private" / "HIDDEN_BOUNDARY_RESPONSES.npz",
        baseline=baseline,
        clamps=clamps,
        world_ids=np.asarray(world_ids, dtype="U16"),
        noise_seed=np.asarray([seed ^ 0xB0A7D4], dtype=np.uint64),
    )
    (root / "private" / "TRUTH.json").write_bytes(canonical_json(truth))

    public = {
        "schema": "MRK_UNKNOWN_FAMILY_DERIVATIVE_DOMAIN_PUBLIC_v1",
        "world_ids": world_ids,
        "port_count": PORTS,
        "scale_count": SCALES,
        "impulse_horizon": HORIZON,
        "main_relative_noise": MAIN_NOISE,
        "query_budget_per_world": QUERY_BUDGET,
        "allowed_queries": {
            "baseline_impulse": "choose scale and arbitrary unit-norm probe",
            "raw_port_clamp": "choose one anonymous port, scale and arbitrary unit-norm probe",
        },
        "not_provided": [
            "port pairings",
            "macro-family assignments",
            "common/difference basis",
            "hidden B/H/R matrices",
            "memory order",
            "domain birth scales",
            "derivative relation",
            "endpoint-equivalence groups",
        ],
    }
    protocol = {
        "schema": "MRK_BLIND_PROTOCOL_v1",
        "evaluator_bundle_sha256": args.evaluator_bundle_hash,
        "challenge_seed_derivation": "int(first_16_hex(bundle_hash),16) XOR 0x290AD371",
        "truth_commitment_sha256": hashlib.sha256(canonical_json(truth)).hexdigest(),
        "procedural_blindness": "Evaluator accesses hidden arrays only through BoundaryOracle responses.",
    }
    (root / "data" / "PUBLIC_METADATA.json").write_bytes(canonical_json(public))
    (root / "data" / "BLIND_PROTOCOL.json").write_bytes(canonical_json(protocol))
    print(f"Generated {len(world_ids)} hidden worlds with seed {seed}.")


if __name__ == "__main__":
    main()
