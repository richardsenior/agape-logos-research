#!/usr/bin/env python3
"""Frozen synthetic witness for RelationalDimensionBirthAtlas v0.4.5-dev.

Each heavy world is evaluated in a fresh Python process.  This is intentional:
it makes the witness reproducible on Windows and prevents one large synthetic
sweep from depending on allocator or interpreter state accumulated by earlier
worlds.
"""
from __future__ import annotations

import argparse
import dataclasses
import json
import math
import subprocess
import sys
from pathlib import Path
from typing import Any

import relational_dimension_birth_atlas as model
import synthetic_worlds as worlds


WORLD_FACTORIES = {
    "sine": worlds.single_phase_sine,
    "harmonics": worlds.same_phase_harmonics,
    "quasi": worlds.quasiperiodic_pair,
    "three_scalar": worlds.three_phase_scalar,
    "amplitude": worlds.irrational_amplitude_modulation,
    "two_same": worlds.two_variables_same_phase,
    "two_independent": worlds.two_variables_independent_phases,
    "three_independent": worlds.three_variables_independent_phases,
    "locked": worlds.phase_locked_pair,
    "chirp": worlds.phase_warped_single_phase,
    "noise": worlds.smooth_observation_noise,
    "flat": worlds.flat_world,
}


def _summary_from_report(report: model.MultiCordonAtlasReport) -> dict[str, Any]:
    return {
        "source_alias": report.source_alias,
        "status": report.status,
        "base_family_status": report.base_family_status,
        "base_family_route_reasons": list(report.base_family_route_reasons),
        "observable_count": report.observable_count,
        "zero_port_count": report.zero_port_count,
        "cell_count": report.cell_count,
        "discovery_cell_count": report.discovery_cell_count,
        "holdout_cell_count": report.holdout_cell_count,
        "selected_phase_fraction": report.selected_phase_fraction,
        "family_residual_fraction": report.family_residual_fraction,
        "independent_birth_count": report.independent_birth_count,
        "generated_child_count": report.generated_child_count,
        "intrinsic_atlas_dimension": report.intrinsic_atlas_dimension,
        "unresolved_residual_fraction": report.unresolved_residual_fraction,
        "route_reasons": list(report.route_reasons),
        "integrity_address_sha256": report.integrity_address_sha256,
        "integrity_verified": model.verify_report_integrity(report),
        "vertical_cordons": [
            {
                "role": item.intrinsic_role,
                "frequency": item.frequency_cycles_per_cell,
                "lattice_coefficients": list(item.lattice_coefficients),
                "lattice_residual": item.lattice_residual,
                "rank_increment": item.relation_rank_increment,
                "train_explained": item.fit.train_explained_fraction,
                "holdout_explained": item.fit.holdout_explained_fraction,
                "order_excess": item.fit.order_excess_over_max_null,
                "component_fraction": item.fit.component_initial_energy_fraction,
                "direct_balance": item.fit.direct_mode_balance,
                "stereo_balance": item.fit.stereo_balance,
                "transition_residual": item.fit.transition_residual,
                "cocycle_residual": item.fit.cocycle_residual,
                "completion_mode": item.fit.completion_mode,
                "integrity_address_sha256": item.integrity_address_sha256,
            }
            for item in report.vertical_cordons
        ],
    }


def run_one_world(key: str) -> dict[str, Any]:
    if key not in WORLD_FACTORIES:
        raise KeyError(key)
    world = WORLD_FACTORIES[key]()
    analysis = model.analyze_dimension_birth_atlas(
        world.alias,
        world.observables,
        world.start,
        world.end,
        model.frozen_config(),
    )
    return _summary_from_report(analysis.report)


def _run_world_subprocess(key: str) -> dict[str, Any]:
    completed = subprocess.run(
        [sys.executable, str(Path(__file__).resolve()), "--world", key],
        cwd=str(Path(__file__).resolve().parent),
        check=False,
        capture_output=True,
        text=True,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"world {key} failed with code {completed.returncode}:\n"
            f"STDOUT:\n{completed.stdout}\nSTDERR:\n{completed.stderr}"
        )
    return json.loads(completed.stdout)


def _frequency_set(summary: dict[str, Any]) -> list[float]:
    return sorted(
        item["frequency"]
        for item in summary["vertical_cordons"]
        if item["rank_increment"] == 1
    )


def _contains_frequency(values: list[float], expected: float, tolerance: float = 0.004) -> bool:
    return any(abs(value - expected) <= tolerance for value in values)


def _canonical_frequency(value: float) -> float:
    wrapped = (value + 0.5) % 1.0 - 0.5
    return abs(wrapped)


def run_witness(*, frozen_world_dir: Path | None = None) -> dict[str, Any]:
    cfg = model.frozen_config()
    analyses: dict[str, dict[str, Any]] = {}
    for key in WORLD_FACTORIES:
        print(f"[witness] {key}", file=sys.stderr, flush=True)
        if frozen_world_dir is None:
            analyses[key] = _run_world_subprocess(key)
        else:
            analyses[key] = json.loads((frozen_world_dir / f"{key}.json").read_text(encoding="utf-8"))

    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, **evidence: Any) -> None:
        checks.append({"name": name, "pass": bool(passed), **evidence})

    sine = analyses["sine"]
    harmonics = analyses["harmonics"]
    quasi = analyses["quasi"]
    three_scalar = analyses["three_scalar"]
    amplitude = analyses["amplitude"]
    two_same = analyses["two_same"]
    two_independent = analyses["two_independent"]
    three_independent = analyses["three_independent"]
    locked = analyses["locked"]
    chirp = analyses["chirp"]
    noise = analyses["noise"]
    flat = analyses["flat"]

    add(
        "single_phase_needs_no_birth",
        sine["status"] == "PASS_ONE_CORDON_ATLAS_NO_DIMENSION_BIRTH_REQUIRED"
        and sine["intrinsic_atlas_dimension"] == 1,
        report=sine,
    )
    add(
        "harmonic_complexity_is_not_a_new_dimension",
        harmonics["status"] == "PASS_ONE_CORDON_ATLAS_NO_DIMENSION_BIRTH_REQUIRED"
        and harmonics["independent_birth_count"] == 0,
        report=harmonics,
    )

    expected_sqrt2 = math.sqrt(2.0) - 1.0
    quasi_frequencies = _frequency_set(quasi)
    add(
        "one_hidden_incommensurate_phase_births_once",
        quasi["status"] == "PASS_MULTI_CORDON_ATLAS_WITH_CANONICAL_DIMENSION_BIRTH"
        and quasi["intrinsic_atlas_dimension"] == 2
        and quasi["independent_birth_count"] == 1,
        report=quasi,
    )
    add(
        "sqrt2_rotation_recovered",
        _contains_frequency(quasi_frequencies, expected_sqrt2),
        expected=expected_sqrt2,
        observed=quasi_frequencies,
    )
    add(
        "second_harmonic_attaches_without_dimension_birth",
        quasi["generated_child_count"] >= 1
        and any(item["lattice_coefficients"] for item in quasi["vertical_cordons"] if item["rank_increment"] == 0),
        report=quasi,
    )
    first_quasi = next(item for item in quasi["vertical_cordons"] if item["rank_increment"] == 1)
    add(
        "dimension_birth_transfers_to_holdout",
        first_quasi["holdout_explained"] >= cfg.minimum_holdout_explained,
        holdout_explained=first_quasi["holdout_explained"],
    )
    add(
        "ordered_cells_beat_permutation_null",
        first_quasi["order_excess"] >= cfg.minimum_order_excess,
        order_excess=first_quasi["order_excess"],
    )

    expected_sqrt3_alias = 2.0 - math.sqrt(3.0)
    three_frequencies = _frequency_set(three_scalar)
    add(
        "three_scalar_phases_create_two_births",
        three_scalar["status"] == "PASS_MULTI_CORDON_ATLAS_WITH_CANONICAL_DIMENSION_BIRTH"
        and three_scalar["intrinsic_atlas_dimension"] == 3
        and three_scalar["independent_birth_count"] == 2,
        report=three_scalar,
    )
    add(
        "two_independent_rotation_modules_recovered",
        _contains_frequency(three_frequencies, expected_sqrt2)
        and _contains_frequency(three_frequencies, expected_sqrt3_alias),
        expected=[expected_sqrt2, expected_sqrt3_alias],
        observed=three_frequencies,
    )
    add(
        "mixed_frequency_is_a_child_not_dimension",
        three_scalar["generated_child_count"] >= 1
        and any(
            sum(abs(value) for value in item["lattice_coefficients"]) >= 2
            for item in three_scalar["vertical_cordons"]
            if item["rank_increment"] == 0
        ),
        report=three_scalar,
    )

    add(
        "absolute_amplitude_expression_can_carry_a_hidden_phase",
        amplitude["status"] == "PASS_MULTI_CORDON_ATLAS_WITH_CANONICAL_DIMENSION_BIRTH"
        and amplitude["intrinsic_atlas_dimension"] == 2,
        report=amplitude,
    )
    add(
        "two_observables_same_phase_do_not_inflate_dimension",
        two_same["status"] == "PASS_ONE_CORDON_ATLAS_NO_DIMENSION_BIRTH_REQUIRED"
        and two_same["intrinsic_atlas_dimension"] == 1,
        report=two_same,
    )
    add(
        "two_observables_independent_phase_births_once",
        two_independent["status"] == "PASS_MULTI_CORDON_ATLAS_WITH_CANONICAL_DIMENSION_BIRTH"
        and two_independent["intrinsic_atlas_dimension"] == 2,
        report=two_independent,
    )
    add(
        "three_observables_independent_phases_birth_twice",
        three_independent["status"] == "PASS_MULTI_CORDON_ATLAS_WITH_CANONICAL_DIMENSION_BIRTH"
        and three_independent["intrinsic_atlas_dimension"] == 3,
        report=three_independent,
    )
    add(
        "phase_locked_pair_remains_one_dimensional",
        locked["status"] == "PASS_ONE_CORDON_ATLAS_NO_DIMENSION_BIRTH_REQUIRED"
        and locked["intrinsic_atlas_dimension"] == 1,
        report=locked,
    )

    add(
        "tempo_drift_routes_instead_of_forcing_dimension",
        chirp["status"].startswith("ROUTE_") and chirp["independent_birth_count"] == 0,
        report=chirp,
    )
    add(
        "orderless_noise_routes_instead_of_forcing_dimension",
        noise["status"].startswith("ROUTE_") and noise["independent_birth_count"] == 0,
        report=noise,
    )
    add(
        "no_zero_world_routes",
        flat["status"] == "ROUTE_INSUFFICIENT_ZERO_BOUND_CELLS",
        report=flat,
    )

    add(
        "all_atlas_integrity_addresses_verify",
        all(summary["integrity_verified"] for summary in analyses.values()),
    )
    add(
        "all_vertical_cordons_have_integrity_addresses",
        all(
            len(item["integrity_address_sha256"]) == 64
            for summary in analyses.values()
            for item in summary["vertical_cordons"]
        ),
    )

    print("[witness] deterministic replay", file=sys.stderr, flush=True)
    if frozen_world_dir is None:
        replay = _run_world_subprocess("quasi")
    else:
        replay = json.loads((frozen_world_dir / "quasi_replay.json").read_text(encoding="utf-8"))
    add(
        "deterministic_replay_byte_identical",
        model.canonical_json_bytes(quasi) == model.canonical_json_bytes(replay),
        first_sha256=quasi["integrity_address_sha256"],
        replay_sha256=replay["integrity_address_sha256"],
    )

    generated, coefficients, distance = model.lattice_relation(
        _canonical_frequency(2.0 * expected_sqrt2),
        [expected_sqrt2],
        cfg,
    )
    add(
        "bounded_integer_lattice_recognizes_harmonic",
        generated and coefficients in {(-2,), (2,)},
        coefficients=list(coefficients),
        distance=distance,
    )
    generated_independent, _, independent_distance = model.lattice_relation(
        expected_sqrt3_alias,
        [expected_sqrt2],
        cfg,
    )
    add(
        "integer_lattice_does_not_collapse_independent_phase",
        not generated_independent,
        distance=independent_distance,
    )

    passed = sum(bool(check["pass"]) for check in checks)
    return {
        "schema": "rnql-relational-dimension-birth-atlas-synthetic-witness/v0.4.5-dev",
        "model_schema": model.SCHEMA,
        "configuration": dataclasses.asdict(cfg),
        "checks": checks,
        "passed": passed,
        "total": len(checks),
        "status": "PASS" if passed == len(checks) else "BLOCK",
        "worlds": analyses,
        "claim_ledger": {
            "synthetic_result": "PASS — SOFTWARE WITNESS ONLY" if passed == len(checks) else "BLOCK",
            "software_validation": "OPEN UNTIL RUN_ALL",
            "real_signal": "NOT RUN",
            "automatic_dimension_birth": "PASS — SYNTHETIC ONLY" if passed == len(checks) else "BLOCK",
            "multi_cordon_atlas": "PASS — SYNTHETIC ONLY" if passed == len(checks) else "BLOCK",
            "dna_biology_claim": "BLOCK",
            "quantum_claim": "BLOCK",
            "rh_claim": "BLOCK",
            "clinical_claim": "BLOCK",
        },
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    parser.add_argument("--world", choices=tuple(WORLD_FACTORIES))
    parser.add_argument("--assemble-frozen", type=Path)
    args = parser.parse_args()

    if args.world:
        print(json.dumps(run_one_world(args.world), ensure_ascii=False, sort_keys=True))
        return 0

    report = run_witness(frozen_world_dir=args.assemble_frozen)
    text = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(text, encoding="utf-8")
    print(f"SYNTHETIC WITNESS: {report['status']} — {report['passed']}/{report['total']} checks")
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
