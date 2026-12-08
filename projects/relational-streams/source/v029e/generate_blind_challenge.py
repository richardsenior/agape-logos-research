#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import random
from pathlib import Path
from typing import Any

from src.core import canonical_json, read_json, sha256_bytes, sha256_file, write_json
from src.generation import make_unstable_loop_world, make_world


def expected(
    overall: str,
    *,
    bed: str = "STABLE_RELATIONAL_BED",
    geometry: tuple[int, int] | None = (3, 4),
    loop: str = "SELF_DECOMPOSED_DUAL_HELIX_LOOP",
    fiber: str = "RETURN_GAUGE",
) -> dict[str, Any]:
    return {
        "overall_verdict": overall,
        "bed_verdict": bed,
        "geometry_sealed": geometry is not None,
        "d": geometry[0] if geometry else None,
        "q": geometry[1] if geometry else None,
        "loop_verdict": loop,
        "fiber_verdict": fiber,
    }


SPECS: list[dict[str, Any]] = [
    {"tag": "dual_gauge", "kind": "world", "kwargs": {"cocycle_kind": "gauge"}, "expected": expected("RETURN_GAUGE")},
    {"tag": "dual_zero", "kind": "world", "kwargs": {"cocycle_kind": "zero"}, "expected": expected("RETURN_ZERO", fiber="RETURN_ZERO")},
    {"tag": "dual_long", "kind": "world", "kwargs": {"cocycle_kind": "long"}, "expected": expected("HOLONOMY_EXTEND_Z2", fiber="HOLONOMY_EXTEND_Z2")},
    {"tag": "dual_short", "kind": "world", "kwargs": {"cocycle_kind": "short"}, "expected": expected("HOLONOMY_EXTEND_Z2", fiber="HOLONOMY_EXTEND_Z2")},
    {"tag": "dual_memorize", "kind": "world", "kwargs": {"cocycle_kind": "memorize"}, "expected": expected("MEMORIZATION_REJECTED", fiber="MEMORIZATION_REJECTED")},
    {"tag": "dual_unstable_cocycle", "kind": "world", "kwargs": {"cocycle_kind": "unstable"}, "expected": expected("NO_STABLE_COCYCLE", fiber="NO_STABLE_COCYCLE")},
    {"tag": "dual_no_fiber", "kind": "world", "kwargs": {"cocycle_kind": "no_data"}, "expected": expected("NO_FIBER_DATA", fiber="NO_FIBER_DATA")},
    {"tag": "geometry_no_loop", "kind": "world", "kwargs": {"loop_kind": "none", "loop_session_count": 0, "cocycle_kind": "none"}, "expected": expected("NO_LOOP_EVIDENCE", loop="NO_LOOP_EVIDENCE", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "unstable_loop", "kind": "unstable_loop", "kwargs": {}, "expected": expected("NO_STABLE_LOOP", loop="NO_STABLE_LOOP", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "low_bed_few_sessions", "kind": "world", "kwargs": {"local_session_count": 2, "local_length": 500, "cocycle_kind": "long"}, "expected": expected("INSUFFICIENT_RELATIONAL_BED", bed="INSUFFICIENT_RELATIONAL_BED", geometry=None, loop="SKIP", fiber="SKIP")},
    {"tag": "low_bed_short_context", "kind": "world", "kwargs": {"local_length": 760, "loop_length": 760, "noise_length": 760, "cocycle_kind": "long"}, "expected": expected("INSUFFICIENT_RELATIONAL_BED", bed="INSUFFICIENT_RELATIONAL_BED", geometry=None, loop="SKIP", fiber="SKIP")},
    {"tag": "dual_no_orbit_coverage", "kind": "world", "kwargs": {"loop_restart_probability": 0.0, "cocycle_kind": "gauge"}, "expected": expected("NO_LOOP_EVIDENCE", loop="NO_LOOP_EVIDENCE", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "order12_c4", "kind": "world", "kwargs": {"loop_kind": "order12", "cocycle_kind": "gauge"}, "expected": expected("TRANSFORM_EXTEND_C4", loop="TRANSFORM_EXTEND_C4", fiber="RETURN_GAUGE")},
    {"tag": "order12_c4_noisy", "kind": "world", "kwargs": {"loop_kind": "order12", "cocycle_kind": "gauge", "state_observation_noise": 0.04, "local_jump_probability": 0.10, "fiber_noise": 0.05}, "expected": expected("TRANSFORM_EXTEND_C4", loop="TRANSFORM_EXTEND_C4", fiber="RETURN_GAUGE")},
    {"tag": "rotation3_only", "kind": "world", "kwargs": {"loop_kind": "rotation3", "cocycle_kind": "gauge"}, "expected": expected("STABLE_AUTOMORPHISM_OTHER", loop="STABLE_AUTOMORPHISM_OTHER", fiber="RETURN_GAUGE")},
    {"tag": "factor_2x8", "kind": "world", "kwargs": {"d": 2, "q": 8, "loop_kind": "none", "loop_session_count": 0, "cocycle_kind": "none"}, "expected": expected("OTHER_FACTORISED_CODE", geometry=(2, 8), loop="NO_LOOP_EVIDENCE", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "factor_6x2", "kind": "world", "kwargs": {"d": 6, "q": 2, "loop_kind": "none", "loop_session_count": 0, "cocycle_kind": "none"}, "expected": expected("OTHER_FACTORISED_CODE", geometry=(6, 2), loop="NO_LOOP_EVIDENCE", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "factor_4x3", "kind": "world", "kwargs": {"d": 4, "q": 3, "loop_kind": "none", "loop_session_count": 0, "cocycle_kind": "none"}, "expected": expected("OTHER_FACTORISED_CODE", geometry=(4, 3), loop="NO_LOOP_EVIDENCE", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "rewired_regular_control", "kind": "world", "kwargs": {"graph_kind": "rewired", "loop_kind": "none", "loop_session_count": 0, "cocycle_kind": "none"}, "expected": expected("STABLE_NONCODE_RELATION", geometry=None, loop="NO_LOOP_EVIDENCE", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "random_regular_control", "kind": "world", "kwargs": {"graph_kind": "random_regular", "loop_kind": "none", "loop_session_count": 0, "cocycle_kind": "none"}, "expected": expected("STABLE_NONCODE_RELATION", geometry=None, loop="NO_LOOP_EVIDENCE", fiber="NO_LOOP_FOR_FIBER")},
    {"tag": "dual_high_noise_long", "kind": "world", "kwargs": {"cocycle_kind": "long", "state_observation_noise": 0.05, "local_jump_probability": 0.12, "fiber_noise": 0.08}, "expected": expected("HOLONOMY_EXTEND_Z2", fiber="HOLONOMY_EXTEND_Z2")},
    {"tag": "dual_high_noise_gauge", "kind": "world", "kwargs": {"cocycle_kind": "gauge", "state_observation_noise": 0.05, "local_jump_probability": 0.12, "fiber_noise": 0.08}, "expected": expected("RETURN_GAUGE")},
    {"tag": "dual_more_background_noise", "kind": "world", "kwargs": {"cocycle_kind": "short", "noise_session_count": 6, "state_observation_noise": 0.03}, "expected": expected("HOLONOMY_EXTEND_Z2", fiber="HOLONOMY_EXTEND_Z2")},
    {"tag": "dual_sparse_loop_replicates", "kind": "world", "kwargs": {"cocycle_kind": "long", "loop_session_count": 3, "loop_length": 5000}, "expected": expected("HOLONOMY_EXTEND_Z2", fiber="HOLONOMY_EXTEND_Z2")},
]


def main() -> None:
    freeze = read_json(Path("protocol/EVALUATOR_FREEZE.json"))
    evaluator_hash = freeze["evaluator_sha256"]
    seed_material = evaluator_hash + "|MRK_RAW_STREAM_FINAL_GATE|2026-08-28"
    master_seed = int(hashlib.sha256(seed_material.encode("utf-8")).hexdigest()[:16], 16)
    rng = random.Random(master_seed)
    specs = [dict(spec) for spec in SPECS]
    rng.shuffle(specs)
    public_worlds = Path("public/worlds")
    public_worlds.mkdir(parents=True, exist_ok=True)
    for old in public_worlds.glob("*.json"):
        old.unlink()
    truth_rows: list[dict[str, Any]] = []
    challenge_rows: list[dict[str, Any]] = []
    for index, spec in enumerate(specs):
        world_id = f"W{index:03d}"
        world_seed = rng.randrange(1 << 63)
        world_rng = random.Random(world_seed)
        if spec["kind"] == "unstable_loop":
            world, latent = make_unstable_loop_world(world_id, world_rng, **spec["kwargs"])
        else:
            world, latent = make_world(world_id, world_rng, **spec["kwargs"])
        path = public_worlds / f"{world_id}.json"
        write_json(path, world)
        challenge_rows.append({"world_id": world_id, "file": f"worlds/{world_id}.json", "sha256": sha256_file(path)})
        truth_rows.append({
            "world_id": world_id,
            "private_tag": spec["tag"],
            "world_seed": world_seed,
            "latent": latent,
            "expected": spec["expected"],
        })
    truth = {
        "protocol": "procedural_blind_after_evaluator_freeze",
        "evaluator_sha256": evaluator_hash,
        "master_seed_commitment_material_sha256": hashlib.sha256(seed_material.encode("utf-8")).hexdigest(),
        "world_count": len(truth_rows),
        "worlds": truth_rows,
    }
    write_json(Path("private/TRUTH.json"), truth)
    truth_hash = sha256_bytes(canonical_json(truth).encode("utf-8"))
    commitment = {"truth_canonical_sha256": truth_hash, "world_count": len(truth_rows), "evaluator_sha256": evaluator_hash}
    write_json(Path("public/TRUTH_COMMITMENT.json"), commitment)
    challenge = {
        "name": "MRK opaque raw transition stream blind challenge",
        "schema": "opaque-raw-transition-stream-v1",
        "evaluator_sha256": evaluator_hash,
        "truth_commitment_sha256": truth_hash,
        "world_count": len(challenge_rows),
        "worlds": challenge_rows,
    }
    write_json(Path("public/CHALLENGE.json"), challenge)
    print(f"generated {len(challenge_rows)} worlds; truth commitment {truth_hash}")


if __name__ == "__main__":
    main()
