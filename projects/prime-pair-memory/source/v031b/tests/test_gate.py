from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import mpmath as mp
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import run_gate  # noqa: E402


def load_json(name: str) -> dict:
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))


def load_csv(name: str) -> list[dict[str, str]]:
    with (ROOT / "results" / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def test_dilog_series_is_accurate_on_twin_domain() -> None:
    x = np.array([1 / 3, 1 / 5, 1 / 101], dtype=float)
    got = run_gate.dilog_series_vector(x, terms=40)
    expected = np.array([float(mp.polylog(2, xx)) for xx in x])
    assert np.max(np.abs(got - expected)) < 1e-15


def test_brun_log_bed_is_finite_but_derivative_channel_keeps_growing() -> None:
    data = load_json("BRUN_LAYER_SUMMARY.json")
    assert data["partial_brun_endpoint_mass"] < 2.0
    assert data["partial_log_euler_state_l2_sq_at_half"] < 2.1
    assert data["partial_derivative_energy_at_half"] > 30.0
    rows = load_csv("BRUN_LOG_BED_DERIVATIVE_ENERGY.csv")
    d = [float(r["derivative_l2_sq_sigma_0_5"]) for r in rows]
    assert all(b > a for a, b in zip(d, d[1:]))


def test_exact_xi_common_difference_and_cayley_port() -> None:
    data = load_json("XI_TWIN_PORT_IDENTITY.json")
    assert data["max_common_error"] < 1e-50
    assert data["max_difference_error"] < 1e-50
    assert data["max_sharp_error"] < 1e-50
    assert data["max_cayley_error"] < 1e-50
    assert data["max_flux_error"] < 1e-50
    assert "xi'/xi" in data["cayley_bridge"]


def test_xi_reflection_grid_matches_inner_orientation_diagnostically() -> None:
    rows = load_csv("XI_INNER_GRID_SUMMARY.csv")
    boundary = rows[0]
    assert abs(float(boundary["max_theta_modulus"]) - 1.0) < 1e-12
    for row in rows[1:]:
        assert int(row["contractivity_violations"]) == 0
        assert float(row["max_theta_modulus"]) < 1.0
        assert float(row["min_real_xi_log_derivative"]) > 0.0


def test_compact_symmetric_counterworld_can_be_active() -> None:
    data = load_json("HERMITE_BIEHLER_CONTROLS.json")
    good = data["real_rooted_control"]
    bad = data["off_axis_symmetric_control"]
    assert good["contractivity_violations"] == 0
    assert good["max_modulus"] < 1.0
    assert bad["contractivity_violations"] > 0
    assert bad["max_modulus"] > 10.0


def test_intergate_handle_is_exact_discrete_derivative() -> None:
    data = load_json("INTERGATE_HANDLE_SUMMARY.json")
    assert data["handle_identity_max_error"] < 1e-12
    assert abs(data["inverse_centre_derivative_sum"] - data["inverse_centre_exact_telescoping"]) < 1e-14
    assert data["max_mass_to_brun_weight_gain"] > 100.0


def test_brun_sandwich_needs_bounded_interior_operator() -> None:
    data = load_json("TRACE_CLASS_SANDWICH.json")
    assert data["K_trace_norm"] <= data["ideal_bound_HS2_times_Wnorm"] + 1e-12
    assert data["unbounded_control_K_identity_error"] < 1e-12
    assert abs(data["unbounded_control_K_trace_norm"] - data["dimension"]) < 1e-10


def test_naive_intergate_normalization_is_not_passive() -> None:
    data = load_json("NAIVE_INTERGATE_PASSIVITY.json")
    assert data["contractivity_violations"] > 10_000
    assert data["fraction_violating"] > 0.05
    assert data["worst"]["max_modulus"] > 100.0
    assert data["verdict"].startswith("NO_GO")


def test_fixed_gap_compactness_does_not_numerically_select_only_h2() -> None:
    rows = load_csv("FIXED_GAP_RECIPROCAL_LAYERS.csv")
    last = [r for r in rows if int(r["limit"]) == 10_000_000]
    gaps = {int(r["gap_h"]) for r in last}
    assert {2, 4, 6, 8, 10, 12, 18, 30}.issubset(gaps)
    for row in last:
        assert float(row["endpoint_reciprocal_partial_sum"]) < 3.0


def test_honest_final_status_and_next_target() -> None:
    data = load_json("FINAL_STATUS.json")
    assert data["RH_PROVED"] is False
    assert "PASS_EXACT_XI_PLUS_MINUS_DERIVATIVE_TWO_PORT" in data["verdicts"]
    assert "NO_GO_COMPACTNESS_AND_REFLECTION_SYMMETRY_ALONE_IMPLY_RH" in data["verdicts"]
    assert "OPEN_MINIMAL_PASSIVE_COLLIGATION_WITH_NO_DARK_SECTOR" in data["verdicts"]
    assert data["next_target"]["name"].endswith("v0.31C")
