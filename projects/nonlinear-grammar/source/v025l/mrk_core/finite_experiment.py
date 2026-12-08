from __future__ import annotations

from fractions import Fraction
from math import isfinite
from typing import Any

import numpy as np

from .experiment import run_protocol as run_exact_birth_protocol
from .finite_resolution import (
    build_escrow_probe_context,
    exact_live_escrow_certificate,
    hidden_response,
    oracle_certificate_energy,
    proper_rechart_gain_certificate,
    resolution_envelope,
    run_energy_bounded_decision,
)


def _fraction(value: object) -> Fraction:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


def _finite_number(value: object) -> object:
    if isinstance(value, float) and not isfinite(value):
        return None
    if isinstance(value, dict):
        return {key: _finite_number(child) for key, child in value.items()}
    if isinstance(value, list):
        return [_finite_number(child) for child in value]
    return value


def _base_raw(config: dict[str, Any]) -> dict[str, object]:
    name = str(config["finite_resolution"]["base_quotient_network"])
    return next(raw for raw in config["linear_networks"] if str(raw["name"]) == name)


def _scenario_rows(config: dict[str, Any], context) -> list[dict[str, object]]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    rows: list[dict[str, object]] = []
    for index, scenario in enumerate(finite["static_scenarios"]):
        epsilon = _fraction(scenario["epsilon"])
        horizon = int(scenario.get("horizon", finite["default_horizon"]))
        refinement = int(scenario.get("refinement", finite["default_refinement"]))
        residual_radius = float(_fraction(scenario.get("residual_radius", finite["hidden_residual_radius"])))
        hidden = hidden_response(base, context, epsilon, horizon, refinement)
        envelope = resolution_envelope(
            finite,
            horizon,
            output_dimension=1,
            probe_dimension=hidden.response.shape[1],
        )
        decision = run_energy_bounded_decision(
            hidden,
            envelope,
            context,
            finite,
            initial_state=str(scenario["initial_state"]),
            probe_budget=float(_fraction(scenario["probe_budget"])),
            memory_budget=float(_fraction(scenario["memory_budget"])),
            residual_radius=residual_radius,
            noise_kind=str(scenario["noise_kind"]),
            noise_seed=index + 11,
        )
        oracle = oracle_certificate_energy(hidden, envelope, residual_radius)
        rows.append(
            {
                "name": str(scenario["name"]),
                "epsilon": str(epsilon),
                "epsilon_float": float(epsilon),
                "hidden_response": hidden.to_dict(),
                "resolution": envelope.to_dict(),
                "decision": _finite_number(decision),
                "oracle": _finite_number(oracle),
            }
        )
    return rows


def _phase_rows(config: dict[str, Any], context) -> list[dict[str, object]]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    horizon = int(finite["default_horizon"])
    refinement = int(finite["default_refinement"])
    memory_budget = float(_fraction(finite["default_memory_budget"]))
    residual_radius = float(_fraction(finite["hidden_residual_radius"]))
    rows: list[dict[str, object]] = []
    for epsilon_raw in finite["epsilon_sweep"]:
        epsilon = _fraction(epsilon_raw)
        hidden = hidden_response(base, context, epsilon, horizon, refinement)
        envelope = resolution_envelope(finite, horizon, 1, hidden.response.shape[1])
        for budget in finite["energy_budget_sweep"]:
            decision = run_energy_bounded_decision(
                hidden,
                envelope,
                context,
                finite,
                initial_state="SEALED",
                probe_budget=float(budget),
                memory_budget=memory_budget,
                residual_radius=residual_radius,
                noise_kind="zero",
                noise_seed=0,
            )
            rows.append(
                {
                    "epsilon": str(epsilon),
                    "epsilon_float": float(epsilon),
                    "probe_budget": float(budget),
                    "event": decision["event"],
                    "state_after": decision["state_after"],
                    "probe_energy_used": decision["probe_energy_used"],
                    "terminal_evidence": decision["terminal_evidence"],
                    "s_min": hidden.s_min,
                    "s_max": hidden.s_max,
                    "future_resolution_radius": envelope.future_trace_radius,
                }
            )
    return rows


def _energy_law_rows(config: dict[str, Any], context) -> list[dict[str, object]]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    horizon = int(finite["default_horizon"])
    refinement = int(finite["default_refinement"])
    residual_radius = float(_fraction(finite["hidden_residual_radius"]))
    rows: list[dict[str, object]] = []
    for epsilon_raw in finite["epsilon_sweep"]:
        epsilon = _fraction(epsilon_raw)
        hidden = hidden_response(base, context, epsilon, horizon, refinement)
        envelope = resolution_envelope(finite, horizon, 1, hidden.response.shape[1])
        oracle = oracle_certificate_energy(hidden, envelope, residual_radius)
        raw_detection_energy = None
        if hidden.s_min > hidden.numerical_tolerance:
            raw_detection_energy = hidden.response.shape[1] * (
                envelope.probe_matrix_radius / hidden.s_min
            ) ** 2
        rows.append(
            {
                "epsilon": str(epsilon),
                "epsilon_float": float(epsilon),
                "s_min": hidden.s_min,
                "s_max": hidden.s_max,
                "raw_nonzero_detection_energy": raw_detection_energy,
                "operational_certificate_kind": oracle["kind"],
                "operational_margin": oracle["margin"],
                "operational_minimum_probe_energy_strict": _finite_number(
                    oracle["minimum_probe_energy"]
                    if "minimum_probe_energy" in oracle
                    else oracle.get("minimum_probe_energy_strict")
                ),
            }
        )
    return rows


def _horizon_rows(config: dict[str, Any], context) -> list[dict[str, object]]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    epsilon = Fraction(1, 512)
    residual_radius = float(_fraction(finite["hidden_residual_radius"]))
    rows: list[dict[str, object]] = []
    for horizon in finite["horizon_sweep"]:
        hidden = hidden_response(base, context, epsilon, int(horizon), int(finite["default_refinement"]))
        envelope = resolution_envelope(finite, int(horizon), 1, hidden.response.shape[1])
        decision = run_energy_bounded_decision(
            hidden,
            envelope,
            context,
            finite,
            initial_state="SEALED",
            probe_budget=170.0,
            memory_budget=float(_fraction(finite["default_memory_budget"])),
            residual_radius=residual_radius,
            noise_kind="zero",
        )
        rows.append(
            {
                "horizon": int(horizon),
                "scalar_rank": hidden.scalar_rank,
                "orientation_complete": hidden.orientation_complete,
                "s_min": hidden.s_min,
                "s_max": hidden.s_max,
                "future_resolution_radius": envelope.future_trace_radius,
                "event": decision["event"],
            }
        )
    return rows


def _trajectory_rows(config: dict[str, Any], context) -> list[dict[str, object]]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    horizon = int(finite["default_horizon"])
    refinement = int(finite["default_refinement"])
    amplitude = float(finite["hysteresis_probe_amplitude"])
    budget = context.escrow_scalar_rank * amplitude * amplitude
    state = "SEALED"
    rows: list[dict[str, object]] = []
    for epoch, epsilon_raw in enumerate(finite["hysteresis_trajectory_epsilons"]):
        epsilon = _fraction(epsilon_raw)
        hidden = hidden_response(base, context, epsilon, horizon, refinement)
        envelope = resolution_envelope(finite, horizon, 1, hidden.response.shape[1])
        decision = run_energy_bounded_decision(
            hidden,
            envelope,
            context,
            finite,
            initial_state=state,
            probe_budget=budget,
            memory_budget=float(_fraction(finite["default_memory_budget"])),
            residual_radius=float(_fraction(finite["hidden_residual_radius"])),
            noise_kind="zero",
            amplitudes=[amplitude],
        )
        last = decision["last_interval"] or {}
        rows.append(
            {
                "epoch": epoch,
                "epsilon": str(epsilon),
                "epsilon_float": float(epsilon),
                "state_before": state,
                "event": decision["event"],
                "state_after": decision["state_after"],
                "future_loss_lower": last.get("future_loss_lower"),
                "future_loss_upper": last.get("future_loss_upper"),
                "resolution_radius": envelope.future_trace_radius,
            }
        )
        state = str(decision["state_after"])
    return rows


def _flicker_rows(config: dict[str, Any], context) -> dict[str, object]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    epsilon = _fraction(finite["flicker_epsilon"])
    horizon = int(finite["default_horizon"])
    amplitude = float(finite["flicker_probe_amplitude"])
    hidden = hidden_response(base, context, epsilon, horizon, int(finite["default_refinement"]))
    envelope = resolution_envelope(finite, horizon, 1, hidden.response.shape[1])
    budget = context.escrow_scalar_rank * amplitude * amplitude
    state = "SEALED"
    naive_state = "SEALED"
    hysteresis_switches = 0
    naive_switches = 0
    rows: list[dict[str, object]] = []
    for epoch, noise_kind in enumerate(finite["flicker_noise_sequence"]):
        decision = run_energy_bounded_decision(
            hidden,
            envelope,
            context,
            finite,
            initial_state=state,
            probe_budget=budget,
            memory_budget=float(_fraction(finite["default_memory_budget"])),
            residual_radius=float(_fraction(finite["hidden_residual_radius"])),
            noise_kind=str(noise_kind),
            amplitudes=[amplitude],
            noise_seed=epoch,
        )
        if decision["state_after"] != state:
            hysteresis_switches += 1
        state = str(decision["state_after"])
        estimate_min = float(decision["steps"][-1]["estimate_singular_values"][-1])
        new_naive = "OPEN" if estimate_min > envelope.future_trace_radius else "SEALED"
        if new_naive != naive_state:
            naive_switches += 1
        naive_state = new_naive
        rows.append(
            {
                "epoch": epoch,
                "noise_kind": str(noise_kind),
                "estimate_s_min": estimate_min,
                "resolution_radius": envelope.future_trace_radius,
                "interval_event": decision["event"],
                "hysteresis_state": state,
                "naive_state": naive_state,
            }
        )
    return {
        "epsilon": str(epsilon),
        "probe_amplitude": amplitude,
        "rows": rows,
        "hysteresis_switches": hysteresis_switches,
        "naive_point_estimate_switches": naive_switches,
    }


def _noise_robustness_rows(config: dict[str, Any], context) -> list[dict[str, object]]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    horizon = int(finite["default_horizon"])
    amplitude = 8.0
    budget = context.escrow_scalar_rank * amplitude * amplitude
    rows: list[dict[str, object]] = []
    for epsilon in (Fraction(0), Fraction(1, 8192), Fraction(1, 512)):
        hidden = hidden_response(base, context, epsilon, horizon, int(finite["default_refinement"]))
        envelope = resolution_envelope(finite, horizon, 1, hidden.response.shape[1])
        for seed, kind in enumerate(("zero", "adversarial_low", "adversarial_high", "checkerboard", "random")):
            decision = run_energy_bounded_decision(
                hidden,
                envelope,
                context,
                finite,
                initial_state="SEALED",
                probe_budget=budget,
                memory_budget=float(_fraction(finite["default_memory_budget"])),
                residual_radius=float(_fraction(finite["hidden_residual_radius"])),
                noise_kind=kind,
                amplitudes=[amplitude],
                noise_seed=seed + 100,
            )
            rows.append(
                {
                    "epsilon": str(epsilon),
                    "noise_kind": kind,
                    "event": decision["event"],
                    "measurement_bound_valid": decision["measurement_bound_valid"],
                    "terminal_evidence": decision["terminal_evidence"],
                }
            )
    return rows


def _invariance_rows(config: dict[str, Any], context) -> dict[str, object]:
    finite = config["finite_resolution"]
    base = _base_raw(config)
    epsilon = Fraction(1, 512)
    horizon = int(finite["default_horizon"])
    hidden = hidden_response(base, context, epsilon, horizon, int(finite["default_refinement"]))
    rechart = proper_rechart_gain_certificate(hidden, context.probe_bank)

    scale_rows: list[dict[str, object]] = []
    for scale in (0.25, 1.0, 4.0):
        scaled = hidden_response(base, context, epsilon, horizon, int(finite["default_refinement"]), output_scale=scale)
        envelope = resolution_envelope(finite, horizon, 1, scaled.response.shape[1], output_scale=scale)
        decision = run_energy_bounded_decision(
            scaled,
            envelope,
            context,
            finite,
            initial_state="SEALED",
            probe_budget=170.0,
            memory_budget=float(_fraction(finite["default_memory_budget"])),
            residual_radius=float(_fraction(finite["hidden_residual_radius"])),
            noise_kind="zero",
        )
        scale_rows.append(
            {
                "output_scale": scale,
                "event": decision["event"],
                "normalized_s_min": scaled.s_min / envelope.future_trace_radius,
                "normalized_s_max": scaled.s_max / envelope.future_trace_radius,
            }
        )

    orthogonal = np.asarray([[0.0, 1.0], [-1.0, 0.0]])
    rotated = hidden.response @ orthogonal
    orientation_rotation = {
        "base_singular_values": list(hidden.singular_values),
        "rotated_singular_values": [float(value) for value in np.linalg.svd(rotated, compute_uv=False)],
        "difference": float(
            np.linalg.norm(
                np.asarray(hidden.singular_values) - np.linalg.svd(rotated, compute_uv=False)
            )
        ),
    }

    refinement_rows: list[dict[str, object]] = []
    for refinement in finite["refinement_sweep"]:
        refined = hidden_response(base, context, epsilon, horizon, int(refinement))
        envelope = resolution_envelope(finite, horizon, 1, refined.response.shape[1])
        decision = run_energy_bounded_decision(
            refined,
            envelope,
            context,
            finite,
            initial_state="SEALED",
            probe_budget=170.0,
            memory_budget=float(_fraction(finite["default_memory_budget"])),
            residual_radius=float(_fraction(finite["hidden_residual_radius"])),
            noise_kind="zero",
        )
        refinement_rows.append(
            {
                "refinement": int(refinement),
                "s_min": refined.s_min,
                "s_max": refined.s_max,
                "event": decision["event"],
            }
        )
    return {
        "proper_state_rechart": rechart,
        "output_unit_scale_rows": scale_rows,
        "escrow_orientation_rotation": orientation_rotation,
        "refinement_rows": refinement_rows,
    }


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    exact_layer = run_exact_birth_protocol(config)
    context = build_escrow_probe_context(config)
    finite = config["finite_resolution"]
    base = _base_raw(config)
    live_escrow = exact_live_escrow_certificate(
        base,
        context,
        _fraction(finite["live_escrow_epsilon"]),
        int(finite["default_refinement"]),
        int(finite["default_horizon"]),
        int(finite["live_escrow_steps"]),
    )
    return {
        "gate_name": config["gate_name"],
        "exact_birth_layer": exact_layer,
        "escrow_probe_context": context.to_dict(),
        "static_scenarios": _scenario_rows(config, context),
        "finite_resolution_phase_rows": _phase_rows(config, context),
        "energy_law_rows": _energy_law_rows(config, context),
        "horizon_rows": _horizon_rows(config, context),
        "hysteresis_trajectory_rows": _trajectory_rows(config, context),
        "flicker_control": _flicker_rows(config, context),
        "noise_robustness_rows": _noise_robustness_rows(config, context),
        "invariance": _invariance_rows(config, context),
        "live_escrow": live_escrow,
        "memory_constitution": {
            "perspective_plus_one": "port, finite resolution, current uncertainty set and available probe/memory energy",
            "shared_memory": "sealed resolution, noise, energy and provenance contract",
            "own_memory": "currently active autonomous oriented predictive modules",
            "relational_memory": "live exact escrow including subresolution and undecidable oriented modules",
            "reopen_rule": "promote only when the lower certified future-loss bound lies outside the derived resolution ball and energy constraints are feasible",
            "reseal_rule": "return to escrow only when the upper certified future-loss bound lies inside the derived resolution ball",
            "hysteresis_rule": "inside the undecidable interval retain the previous allocation; no separate hand-set open and close thresholds",
        },
    }
