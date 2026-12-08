#!/usr/bin/env python3
"""Generate the committed hidden challenge for MRK v0.29I.

The evaluator is frozen first.  The challenge seed is derived from the frozen
bundle hash.  Public files contain only anonymous world identifiers, boundary
port geometry, candidate probes and available interventions.  Hidden B/H
realizations and genealogy labels are stored in the private oracle payload.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Any

import numpy as np

from tomograph_core import CD_TO_RAW

SCALES = 6
HORIZON = 18
RMAX = 8
INTERVENTION_COUNT = 6
INTERVENTION_STRENGTH = 0.65


def canonical_json(data: Any) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def target_q(group_index: int) -> np.ndarray:
    """A distinct zero-flash kernel for every endpoint-equivalence group."""
    a_c = 0.90 + 0.07 * group_index
    b_c = 1.00 + 0.05 * group_index
    c_c = np.sqrt(a_c * b_c)  # common relational channel closes at zero
    a_d = 1.25 + 0.04 * group_index
    b_d = 1.15 + 0.03 * group_index
    c_d = (0.48 + 0.025 * group_index) * np.sqrt(a_d * b_d)
    q_cd = np.zeros((4, 4), dtype=float)
    q_cd[0, 0] = -a_c
    q_cd[2, 2] = -b_c
    q_cd[0, 2] = q_cd[2, 0] = c_c
    q_cd[1, 1] = -a_d
    q_cd[3, 3] = -b_d
    q_cd[1, 3] = q_cd[3, 1] = c_d
    return CD_TO_RAW @ q_cd @ CD_TO_RAW.T


def random_factor(memory: np.ndarray, order: int, rng: np.random.Generator) -> np.ndarray:
    vals, vecs = np.linalg.eigh(memory)
    left = vecs @ np.diag(np.sqrt(np.maximum(vals, 0.0)))
    z = rng.normal(size=(order, 4))
    q, _ = np.linalg.qr(z)
    return left @ q.T


def eigenspace_split_factor(
    memory: np.ndarray,
    counts: list[int],
    rng: np.random.Generator,
) -> tuple[np.ndarray, np.ndarray]:
    vals, vecs = np.linalg.eigh(memory)
    columns: list[np.ndarray] = []
    eig_labels: list[int] = []
    for eig_index, (value, count) in enumerate(zip(vals, counts)):
        weights = rng.dirichlet(np.ones(count))
        for weight in weights:
            columns.append(np.sqrt(value * weight) * vecs[:, eig_index])
            eig_labels.append(eig_index)
    return np.column_stack(columns), np.asarray(eig_labels, dtype=int)


def default_masks(births: np.ndarray, order: int) -> np.ndarray:
    masks = np.zeros((INTERVENTION_COUNT, order), dtype=float)
    masks[3, births <= 2] = 1.0
    masks[4, (births >= 3) & (births <= 4)] = 1.0
    masks[5, births >= 5] = 1.0
    return masks


def make_realization(
    memory: np.ndarray,
    factor: np.ndarray,
    poles: np.ndarray,
    births: np.ndarray,
    masks: np.ndarray,
) -> dict[str, np.ndarray | int]:
    order = int(factor.shape[1])
    poles = np.asarray(poles, dtype=float)
    births = np.asarray(births, dtype=int)
    if poles.shape != (order,) or births.shape != (order,):
        raise ValueError("Inconsistent hidden order")
    if np.any(poles <= 0) or np.any(poles >= 0.95):
        raise ValueError("Hidden poles must be stable")
    # B(I-R)^(-1)B^T = F F^T = memory.
    B = factor * np.sqrt(1.0 - poles)[None, :]
    D = -3.0 * np.eye(4)
    residual = np.linalg.norm(D + factor @ factor.T - (memory - 3.0 * np.eye(4)))
    if residual > 1.0e-10:
        raise RuntimeError("Static memory factorization failed")
    return {
        "D": D,
        "B": B,
        "poles": poles,
        "H_diag": 1.0 - poles,
        "births": births,
        "masks": masks,
        "order": order,
    }


def make_probe_library() -> dict[str, Any]:
    c_a, d_a, c_b, d_b = [CD_TO_RAW[:, i] for i in range(4)]
    raw = np.eye(4)
    probes: list[tuple[str, np.ndarray, str]] = [
        ("P_CA", c_a, "common role of family A"),
        ("P_DA", d_a, "difference role of family A"),
        ("P_CB", c_b, "common role of family B"),
        ("P_DB", d_b, "difference role of family B"),
        ("P_C_PLUS", (c_a + c_b) / np.sqrt(2), "shared common cross-family"),
        ("P_C_MINUS", (c_a - c_b) / np.sqrt(2), "opposed common cross-family"),
        ("P_D_PLUS", (d_a + d_b) / np.sqrt(2), "shared difference cross-family"),
        ("P_D_MINUS", (d_a - d_b) / np.sqrt(2), "opposed difference cross-family"),
        ("P_A1", raw[:, 0], "raw endpoint A1"),
        ("P_A2", raw[:, 1], "raw endpoint A2"),
        ("P_B1", raw[:, 2], "raw endpoint B1"),
        ("P_B2", raw[:, 3], "raw endpoint B2"),
        ("P_CA_DB", (c_a + d_b) / np.sqrt(2), "mixed common/difference"),
        ("P_DA_CB", (d_a + c_b) / np.sqrt(2), "mixed difference/common"),
    ]
    return {
        "schema": "MRK_BOUNDARY_PROBE_LIBRARY_v1",
        "port_dimension": 4,
        "family_pairs": [[0, 1], [2, 3]],
        "probes": [
            {"probe_id": pid, "vector": (v / np.linalg.norm(v)).tolist(), "description": desc}
            for pid, v, desc in probes
        ],
    }


def build_worlds(seed: int) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    rng = np.random.default_rng(seed)
    hidden_worlds: list[dict[str, Any]] = []
    truth_worlds: list[dict[str, Any]] = []
    truth_groups: list[dict[str, Any]] = []

    def add_group(
        group_index: int,
        truth_class: str,
        candidates: list[dict[str, np.ndarray | int]],
        minimal_interventions: list[list[str]],
        notes: str,
    ) -> None:
        group_token = hashlib.sha256(f"{seed}:group:{group_index}".encode()).hexdigest()[:12]
        world_ids: list[str] = []
        for j, world in enumerate(candidates):
            world_id = hashlib.sha256(f"{seed}:{group_index}:{j}:{rng.integers(0, 2**63 - 1)}".encode()).hexdigest()[:12]
            world_ids.append(world_id)
            branch_ids = [
                hashlib.sha256(f"{world_id}:hidden:{k}".encode()).hexdigest()[:10]
                for k in range(int(world["order"]))
            ]
            hidden_worlds.append({"world_id": world_id, "group_token": group_token, **world})
            births = np.asarray(world["births"], dtype=int)
            truth_worlds.append(
                {
                    "world_id": world_id,
                    "group_token": group_token,
                    "truth_class": truth_class,
                    "hidden_order": int(world["order"]),
                    "memory_order_profile": [int(np.sum(births <= s)) for s in range(1, SCALES + 1)],
                    "branch_ids": branch_ids,
                }
            )
        truth_groups.append(
            {
                "group_token": group_token,
                "world_ids": world_ids,
                "truth_class": truth_class,
                "minimal_intervention_sets": minimal_interventions,
                "notes": notes,
            }
        )

    # 0. Same endpoint, different final temporal memory and different orders.
    memory = target_q(0) + 3.0 * np.eye(4)
    candidates = []
    for order in (4, 5, 6, 7):
        rr = np.random.default_rng(rng.integers(0, 2**63 - 1))
        factor = random_factor(memory, order, rr)
        poles = np.linspace(0.18, 0.82, order) + rr.normal(scale=0.008, size=order)
        births = np.asarray([(k % SCALES) + 1 for k in range(order)], dtype=int)
        masks = default_masks(births, order)
        candidates.append(make_realization(memory, factor, poles, births, masks))
    add_group(
        0,
        "FINAL_DYNAMIC_MEMORY_RESOLVED",
        candidates,
        [[]],
        "DC flash is identical; final impulse memory and McMillan order distinguish candidates.",
    )

    # 1. Same complete final realization, different scale at which modes enter memory.
    memory = target_q(1) + 3.0 * np.eye(4)
    rr = np.random.default_rng(rng.integers(0, 2**63 - 1))
    factor = random_factor(memory, 6, rr)
    poles = np.asarray([0.16, 0.27, 0.39, 0.52, 0.68, 0.84])
    birth_profiles = [
        [1, 2, 3, 4, 5, 6],
        [1, 1, 2, 4, 6, 6],
        [1, 3, 3, 3, 5, 6],
        [2, 2, 4, 4, 5, 6],
    ]
    candidates = []
    for profile in birth_profiles:
        births = np.asarray(profile, dtype=int)
        candidates.append(make_realization(memory, factor, poles, births, default_masks(births, 6)))
    add_group(
        1,
        "MULTISCALE_HISTORY_RESOLVED",
        candidates,
        [[]],
        "Final flash and final impulse response are identical; scale-resolved rank history separates candidates.",
    )

    # 2. Common response identical, difference memory distinct.
    memory = target_q(2) + 3.0 * np.eye(4)
    rr = np.random.default_rng(rng.integers(0, 2**63 - 1))
    factor, _ = eigenspace_split_factor(memory, [2, 2, 1, 1], rr)
    factor_cd = CD_TO_RAW.T @ factor
    common_columns = (
        np.sum(factor_cd[[0, 2], :] ** 2, axis=0)
        > np.sum(factor_cd[[1, 3], :] ** 2, axis=0)
    )
    fixed_common = np.linspace(0.22, 0.72, int(np.sum(common_columns)))
    difference_sets = [
        np.linspace(0.15, 0.80, int(np.sum(~common_columns))),
        np.linspace(0.25, 0.88, int(np.sum(~common_columns))),
        np.asarray([0.12, 0.44, 0.79])[: int(np.sum(~common_columns))],
        np.asarray([0.34, 0.58, 0.86])[: int(np.sum(~common_columns))],
    ]
    births = np.asarray([1, 2, 2, 3, 4, 5], dtype=int)
    candidates = []
    for difference_poles in difference_sets:
        poles = np.empty(6)
        poles[common_columns] = fixed_common
        poles[~common_columns] = difference_poles
        candidates.append(make_realization(memory, factor, poles, births, default_masks(births, 6)))
    add_group(
        2,
        "DIFFERENCE_MEMORY_REQUIRED",
        candidates,
        [[]],
        "All common-role responses coincide; only the remembered difference channels separate the genealogies.",
    )

    # 3. Identical baseline dynamics; one intervention reveals four susceptibilities.
    memory = target_q(3) + 3.0 * np.eye(4)
    rr = np.random.default_rng(rng.integers(0, 2**63 - 1))
    factor = random_factor(memory, 6, rr)
    poles = np.asarray([0.14, 0.29, 0.41, 0.55, 0.69, 0.83])
    births = np.asarray([1, 2, 3, 4, 5, 6], dtype=int)
    candidates = []
    for j in range(4):
        masks = default_masks(births, 6)
        masks[0, j] = 1.0
        candidates.append(make_realization(memory, factor, poles, births, masks))
    add_group(
        3,
        "ONE_INTERVENTION_REQUIRED",
        candidates,
        [["J0_LOCAL_MEMORY_PULSE"]],
        "Unperturbed boundary behavior is identical; one anonymous memory pulse distinguishes all four lineages.",
    )

    # 4. Two independent bits live specifically in A/B difference memory.
    memory = target_q(4) + 3.0 * np.eye(4)
    rr = np.random.default_rng(rng.integers(0, 2**63 - 1))
    factor, _ = eigenspace_split_factor(memory, [2, 2, 1, 1], rr)
    poles = np.asarray([0.17, 0.31, 0.46, 0.59, 0.73, 0.87])
    births = np.asarray([1, 2, 3, 4, 5, 6], dtype=int)
    factor_cd = CD_TO_RAW.T @ factor
    diff_idx = np.flatnonzero(
        np.sum(factor_cd[[1, 3], :] ** 2, axis=0)
        > np.sum(factor_cd[[0, 2], :] ** 2, axis=0)
    )
    mode_a = int(diff_idx[np.argmax(np.abs(factor_cd[1, diff_idx]))])
    mode_b = int(diff_idx[np.argmax(np.abs(factor_cd[3, diff_idx]))])
    if mode_b == mode_a and diff_idx.size > 1:
        mode_b = int(diff_idx[np.argsort(np.abs(factor_cd[3, diff_idx]))[-2]])
    candidates = []
    for bit_a, bit_b in ((0, 0), (0, 1), (1, 0), (1, 1)):
        masks = default_masks(births, 6)
        if bit_a:
            masks[1, mode_a] = 1.0
        if bit_b:
            masks[2, mode_b] = 1.0
        candidates.append(make_realization(memory, factor, poles, births, masks))
    add_group(
        4,
        "TWO_DIFFERENCE_INTERVENTIONS_REQUIRED",
        candidates,
        [["J1_A_DIFFERENCE_PULSE", "J2_B_DIFFERENCE_PULSE"]],
        "Each difference intervention reveals one independent lineage bit; both are necessary and common-only probes see neither.",
    )

    # 5. Hidden coordinates differ only by permutation, including interventions.
    memory = target_q(5) + 3.0 * np.eye(4)
    rr = np.random.default_rng(rng.integers(0, 2**63 - 1))
    factor = random_factor(memory, 6, rr)
    poles = np.asarray([0.20, 0.33, 0.47, 0.62, 0.75, 0.89])
    births = np.asarray([1, 2, 3, 4, 5, 6], dtype=int)
    base_masks = default_masks(births, 6)
    base = make_realization(memory, factor, poles, births, base_masks)
    candidates = []
    for j in range(4):
        permutation = np.random.default_rng(1000 + j).permutation(6)
        candidates.append(
            {
                "D": np.asarray(base["D"]).copy(),
                "B": np.asarray(base["B"])[:, permutation],
                "poles": np.asarray(base["poles"])[permutation],
                "H_diag": np.asarray(base["H_diag"])[permutation],
                "births": np.asarray(base["births"])[permutation],
                "masks": np.asarray(base["masks"])[:, permutation],
                "order": 6,
            }
        )
    add_group(
        5,
        "OBSERVATIONAL_EQUIVALENCE",
        candidates,
        [],
        "Different private branch labels are related by a hidden permutation and remain identical under every admissible boundary intervention.",
    )

    # 6. Counterpart of group 2: difference response identical, common memory distinct.
    memory = target_q(6) + 3.0 * np.eye(4)
    rr = np.random.default_rng(rng.integers(0, 2**63 - 1))
    factor, _ = eigenspace_split_factor(memory, [2, 2, 1, 1], rr)
    factor_cd = CD_TO_RAW.T @ factor
    common_columns = (
        np.sum(factor_cd[[0, 2], :] ** 2, axis=0)
        > np.sum(factor_cd[[1, 3], :] ** 2, axis=0)
    )
    fixed_difference = np.linspace(0.24, 0.78, int(np.sum(~common_columns)))
    common_sets = [
        np.linspace(0.14, 0.82, int(np.sum(common_columns))),
        np.linspace(0.27, 0.89, int(np.sum(common_columns))),
        np.asarray([0.11, 0.49, 0.84])[: int(np.sum(common_columns))],
        np.asarray([0.36, 0.61, 0.88])[: int(np.sum(common_columns))],
    ]
    births = np.asarray([1, 2, 2, 3, 4, 5], dtype=int)
    candidates = []
    for common_poles in common_sets:
        poles = np.empty(6)
        poles[common_columns] = common_poles
        poles[~common_columns] = fixed_difference
        candidates.append(make_realization(memory, factor, poles, births, default_masks(births, 6)))
    add_group(
        6,
        "COMMON_MEMORY_REQUIRED",
        candidates,
        [[]],
        "All difference-role responses coincide; common memory is independently necessary for complete identity.",
    )

    return hidden_worlds, truth_worlds, truth_groups


def pack_hidden(worlds: list[dict[str, Any]]) -> dict[str, np.ndarray]:
    count = len(worlds)
    D = np.zeros((count, 4, 4), dtype=float)
    B = np.zeros((count, 4, RMAX), dtype=float)
    poles = np.zeros((count, RMAX), dtype=float)
    H_diag = np.zeros((count, RMAX), dtype=float)
    births = np.full((count, RMAX), SCALES + 1, dtype=int)
    masks = np.zeros((count, INTERVENTION_COUNT, RMAX), dtype=float)
    orders = np.zeros(count, dtype=int)
    world_ids: list[str] = []
    for i, world in enumerate(worlds):
        order = int(world["order"])
        world_ids.append(str(world["world_id"]))
        orders[i] = order
        D[i] = np.asarray(world["D"])
        B[i, :, :order] = np.asarray(world["B"])
        poles[i, :order] = np.asarray(world["poles"])
        H_diag[i, :order] = np.asarray(world["H_diag"])
        births[i, :order] = np.asarray(world["births"])
        masks[i, :, :order] = np.asarray(world["masks"])
    return {
        "D": D,
        "B": B,
        "poles": poles,
        "H_diag": H_diag,
        "births": births,
        "intervention_masks": masks,
        "orders": orders,
        "world_ids": np.asarray(world_ids, dtype="U12"),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--evaluator-bundle-hash", required=True)
    args = parser.parse_args()

    seed_material = f"MRK-v0.29I:{args.evaluator_bundle_hash}:BOUNDARY-ONLY".encode()
    seed = int(hashlib.sha256(seed_material).hexdigest()[:16], 16)
    hidden_worlds, truth_worlds, truth_groups = build_worlds(seed)
    rng = np.random.default_rng(seed ^ 0xA5A5A5A5)
    order = rng.permutation(len(hidden_worlds))
    hidden_worlds = [hidden_worlds[i] for i in order]

    truth_by_id = {x["world_id"]: x for x in truth_worlds}
    truth_worlds = [truth_by_id[x["world_id"]] for x in hidden_worlds]

    root = args.root
    (root / "data").mkdir(parents=True, exist_ok=True)
    (root / "private").mkdir(parents=True, exist_ok=True)

    np.savez_compressed(root / "private" / "HIDDEN_ORACLE.npz", **pack_hidden(hidden_worlds))
    private_index = {
        "schema": "MRK_BOUNDARY_HIDDEN_INDEX_v1",
        "worlds": [
            {"world_id": x["world_id"], "group_token": x["group_token"]}
            for x in hidden_worlds
        ],
    }
    (root / "private" / "HIDDEN_INDEX.json").write_bytes(canonical_json(private_index))

    truth = {
        "schema": "MRK_BOUNDARY_ONLY_TRUTH_v1",
        "worlds": truth_worlds,
        "groups": truth_groups,
    }
    truth_bytes = canonical_json(truth)
    (root / "private" / "TRUTH.json").write_bytes(truth_bytes)

    public_metadata = {
        "schema": "MRK_BOUNDARY_ONLY_PUBLIC_v1",
        "world_ids": [x["world_id"] for x in hidden_worlds],
        "world_count": len(hidden_worlds),
        "scale_count": SCALES,
        "impulse_horizon": HORIZON,
        "port_dimension": 4,
        "family_pairs": [[0, 1], [2, 3]],
        "intervention_strength": INTERVENTION_STRENGTH,
        "interventions": [
            {"intervention_id": "J0_LOCAL_MEMORY_PULSE", "cost": 1.0},
            {"intervention_id": "J1_A_DIFFERENCE_PULSE", "cost": 1.0},
            {"intervention_id": "J2_B_DIFFERENCE_PULSE", "cost": 1.0},
            {"intervention_id": "J3_EARLY_MEMORY_WINDOW", "cost": 1.2},
            {"intervention_id": "J4_MIDDLE_MEMORY_WINDOW", "cost": 1.2},
            {"intervention_id": "J5_LATE_MEMORY_WINDOW", "cost": 1.2},
        ],
        "notes": [
            "The tomograph is not given B, H/R, branch count, branch labels, birth scales, or group labels.",
            "Every observation is a boundary flash or boundary impulse response.",
            "Worlds sharing the same endpoint flash must be clustered by the evaluator.",
        ],
    }
    (root / "data" / "PUBLIC_METADATA.json").write_bytes(canonical_json(public_metadata))
    (root / "data" / "PROBE_LIBRARY.json").write_bytes(canonical_json(make_probe_library()))

    oracle_payload_hash = hashlib.sha256((root / "private" / "HIDDEN_ORACLE.npz").read_bytes()).hexdigest()
    protocol = {
        "evaluator_bundle_hash": args.evaluator_bundle_hash,
        "challenge_seed_commitment": hashlib.sha256(seed_material).hexdigest(),
        "truth_commitment": hashlib.sha256(truth_bytes).hexdigest(),
        "oracle_payload_commitment": oracle_payload_hash,
        "world_count": len(hidden_worlds),
        "endpoint_group_count": len(truth_groups),
    }
    (root / "data" / "BLIND_PROTOCOL.json").write_bytes(canonical_json(protocol))
    print(json.dumps(protocol, indent=2))


if __name__ == "__main__":
    main()
