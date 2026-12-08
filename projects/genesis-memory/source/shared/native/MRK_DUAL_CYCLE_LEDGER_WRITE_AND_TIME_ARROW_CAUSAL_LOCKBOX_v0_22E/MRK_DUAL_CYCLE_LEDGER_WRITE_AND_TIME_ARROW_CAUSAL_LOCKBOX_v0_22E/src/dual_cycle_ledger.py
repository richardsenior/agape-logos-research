from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Sequence

import numpy as np
import pandas as pd


def wrap_angle(x: np.ndarray | float) -> np.ndarray | float:
    return (np.asarray(x) + np.pi) % (2 * np.pi) - np.pi


def angle_diff(a: float, b: float) -> float:
    return float(wrap_angle(a - b))


@dataclass(frozen=True)
class DualCycleTrace:
    phi1: np.ndarray
    phi2: np.ndarray
    relative_unwrapped: np.ndarray
    relative_wrapped: np.ndarray
    observed_theta: np.ndarray
    visibility: np.ndarray
    true_winding: np.ndarray
    directions: np.ndarray


def simulate_dual_cycle(
    n_steps: int,
    affinity: float = 1.8,
    relative_step: float = 0.34,
    common_step: float = 0.11,
    process_noise: float = 0.018,
    observation_noise: float = 0.04,
    dropout_probability: float = 0.05,
    low_visibility_probability: float = 0.08,
    seed: int = 2205,
) -> DualCycleTrace:
    rng = np.random.default_rng(seed)
    p_plus = 1.0 / (1.0 + np.exp(-affinity))
    directions = np.where(rng.random(n_steps - 1) < p_plus, 1, -1).astype(int)
    phi1 = np.zeros(n_steps, dtype=float)
    phi2 = np.zeros(n_steps, dtype=float)
    rel = np.zeros(n_steps, dtype=float)
    for t in range(1, n_steps):
        common = common_step + rng.normal(scale=process_noise)
        rel_inc = directions[t - 1] * relative_step + rng.normal(scale=process_noise)
        phi1[t] = phi1[t - 1] + common
        phi2[t] = phi2[t - 1] + common + rel_inc
        rel[t] = rel[t - 1] + rel_inc
    visibility = np.ones(n_steps, dtype=float)
    low = rng.random(n_steps) < low_visibility_probability
    visibility[low] = rng.uniform(0.03, 0.18, size=int(low.sum()))
    drop = rng.random(n_steps) < dropout_probability
    visibility[drop] = 0.0
    a = np.exp(1j * phi1)
    b = visibility * np.exp(1j * phi2)
    noise_a = observation_noise * (rng.normal(size=n_steps) + 1j * rng.normal(size=n_steps))
    noise_b = observation_noise * (rng.normal(size=n_steps) + 1j * rng.normal(size=n_steps))
    cross = np.conj(a + noise_a) * (b + noise_b)
    observed = np.angle(cross)
    observed[visibility == 0] = np.nan
    true_winding = np.floor((rel + np.pi) / (2 * np.pi)).astype(int)
    return DualCycleTrace(
        phi1=phi1,
        phi2=phi2,
        relative_unwrapped=rel,
        relative_wrapped=np.asarray(wrap_angle(rel), dtype=float),
        observed_theta=observed,
        visibility=visibility,
        true_winding=true_winding,
        directions=directions,
    )


def directed_phase_edge_ledger(
    theta: np.ndarray,
    visibility: np.ndarray,
    visibility_threshold: float = 0.2,
    force_low_visibility: bool = False,
    deadband: float = 0.0,
) -> dict[str, np.ndarray | int]:
    """Causal ledger written from consecutive directed phase edges.

    The routine never receives a sample/time index and never sees the target
    winding.  Its state is only the last accepted phase, the accumulated
    directed phase and the append-only list of floor-crossing writes.  A floor
    may be revisited in the *net* winding, while ``append_only_writes`` retains
    the fact that a crossing occurred.
    """
    theta = np.asarray(theta, dtype=float)
    visibility = np.asarray(visibility, dtype=float)
    n = len(theta)
    acc = 0.0
    unwrapped = np.zeros(n, dtype=float)
    winding = np.zeros(n, dtype=int)
    floor_write_event = np.zeros(n, dtype=int)
    append_only_writes = np.zeros(n, dtype=int)
    last: float | None = None
    previous_winding = 0
    write_count = 0
    abstentions = 0
    accepted_edges = 0
    low_visibility_updates = 0

    for i in range(n):
        finite = np.isfinite(theta[i])
        visible = visibility[i] >= visibility_threshold
        valid = finite and (force_low_visibility or visible)
        if not valid:
            unwrapped[i] = acc
            winding[i] = previous_winding
            append_only_writes[i] = write_count
            abstentions += 1
            continue

        if force_low_visibility and not visible:
            low_visibility_updates += 1

        if last is not None:
            delta = angle_diff(float(theta[i]), last)
            if abs(delta) >= deadband:
                acc += delta
            accepted_edges += 1
        last = float(theta[i])

        current_winding = int(np.floor((acc + np.pi) / (2 * np.pi)))
        delta_floor = current_winding - previous_winding
        if delta_floor != 0:
            floor_write_event[i] = int(delta_floor)
            write_count += abs(int(delta_floor))
        previous_winding = current_winding
        unwrapped[i] = acc
        winding[i] = current_winding
        append_only_writes[i] = write_count

    return {
        "unwrapped": unwrapped,
        "winding": winding,
        "floor_write_event": floor_write_event,
        "append_only_writes": append_only_writes,
        "abstentions": abstentions,
        "accepted_edges": accepted_edges,
        "low_visibility_updates": low_visibility_updates,
    }


def online_unwrap_ledger(
    theta: np.ndarray, visibility: np.ndarray, visibility_threshold: float = 0.2
) -> dict[str, np.ndarray | int]:
    """Backward-compatible name for the directed phase-edge ledger."""
    return directed_phase_edge_ledger(theta, visibility, visibility_threshold)


def _true_append_only_writes(winding: np.ndarray) -> np.ndarray:
    winding = np.asarray(winding, dtype=int)
    out = np.zeros(len(winding), dtype=int)
    if len(winding) > 1:
        out[1:] = np.cumsum(np.abs(np.diff(winding))).astype(int)
    return out

def _sector(theta: float, sectors: int) -> int:
    u = (float(wrap_angle(theta)) + np.pi) / (2 * np.pi)
    return int(np.floor(u * sectors)) % sectors


def hysteretic_sector_ledger(
    theta: np.ndarray,
    visibility: np.ndarray,
    sectors: int = 8,
    visibility_threshold: float = 0.2,
    confirm: int = 2,
    force_low_visibility: bool = False,
    transition_map: dict[tuple[int, int], int] | None = None,
) -> dict[str, np.ndarray | int]:
    theta = np.asarray(theta, dtype=float)
    visibility = np.asarray(visibility, dtype=float)
    n = len(theta)
    winding = np.zeros(n, dtype=int)
    accepted_sector = np.full(n, -1, dtype=int)
    current: int | None = None
    candidate: int | None = None
    candidate_count = 0
    wraps = 0
    abstentions = 0
    invalid_jumps = 0
    for i in range(n):
        valid = np.isfinite(theta[i]) and (force_low_visibility or visibility[i] >= visibility_threshold)
        if not valid:
            winding[i] = wraps
            accepted_sector[i] = -1 if current is None else current
            abstentions += 1
            continue
        s = _sector(theta[i], sectors)
        if current is None:
            current = s
            candidate = None
            candidate_count = 0
        elif s != current:
            if candidate == s:
                candidate_count += 1
            else:
                candidate = s
                candidate_count = 1
            if candidate_count >= confirm:
                delta = (s - current) % sectors
                signed = 1 if delta == 1 else (-1 if delta == sectors - 1 else 0)
                if transition_map is not None:
                    signed = int(transition_map.get((current, s), 0))
                if signed == 0:
                    invalid_jumps += 1
                    current = s
                else:
                    if current == sectors - 1 and s == 0 and signed > 0:
                        wraps += 1
                    elif current == 0 and s == sectors - 1 and signed < 0:
                        wraps -= 1
                    current = s
                candidate = None
                candidate_count = 0
        else:
            candidate = None
            candidate_count = 0
        winding[i] = wraps
        accepted_sector[i] = current
    return {
        "winding": winding,
        "sector": accepted_sector,
        "abstentions": abstentions,
        "invalid_jumps": invalid_jumps,
    }


def node_only_visit_counter(theta: np.ndarray, visibility: np.ndarray, sectors: int = 8, visibility_threshold: float = 0.2) -> np.ndarray:
    count = 0
    out = np.zeros(len(theta), dtype=int)
    was_zero = False
    for i, x in enumerate(theta):
        if not np.isfinite(x) or visibility[i] < visibility_threshold:
            out[i] = count
            continue
        is_zero = _sector(float(x), sectors) == 0
        if is_zero and not was_zero:
            count += 1
        was_zero = is_zero
        out[i] = count
    return out


def make_random_transition_map(sectors: int, seed: int) -> dict[tuple[int, int], int]:
    rng = np.random.default_rng(seed)
    pairs = []
    for s in range(sectors):
        pairs.append((s, (s + 1) % sectors))
        pairs.append((s, (s - 1) % sectors))
    values = np.array([1] * sectors + [-1] * sectors, dtype=int)
    rng.shuffle(values)
    return {pair: int(val) for pair, val in zip(pairs, values)}



def matched_random_edge_ledger(
    theta: np.ndarray,
    visibility: np.ndarray,
    visibility_threshold: float,
    sectors: int,
    seed: int,
) -> dict[str, np.ndarray | int]:
    """Matched-memory control that preserves observations and edge magnitudes.

    It has the same one-step memory and visibility gate as the directed ledger,
    but a frozen random sign is assigned to every ordered sector pair.  Thus it
    retains memory capacity while destroying the actual orientation grammar.
    """
    rng = np.random.default_rng(seed)
    sign_map = {
        (a, b): int(rng.choice((-1, 1)))
        for a in range(sectors)
        for b in range(sectors)
        if a != b
    }
    theta = np.asarray(theta, dtype=float)
    visibility = np.asarray(visibility, dtype=float)
    acc = 0.0
    winding = np.zeros(len(theta), dtype=int)
    last: float | None = None
    last_sector: int | None = None
    abstentions = 0
    for i, x in enumerate(theta):
        if not np.isfinite(x) or visibility[i] < visibility_threshold:
            winding[i] = int(np.floor((acc + np.pi) / (2 * np.pi)))
            abstentions += 1
            continue
        sec = _sector(float(x), sectors)
        if last is not None and last_sector is not None:
            delta = angle_diff(float(x), last)
            if sec == last_sector:
                signed_delta = delta
            else:
                signed_delta = abs(delta) * sign_map[(last_sector, sec)]
            acc += signed_delta
        last = float(x)
        last_sector = sec
        winding[i] = int(np.floor((acc + np.pi) / (2 * np.pi)))
    return {"winding": winding, "abstentions": abstentions}


def tune_directed_phase_ledger(
    traces: Sequence[DualCycleTrace], thresholds: Sequence[float] = (0.12, 0.18, 0.24, 0.30)
) -> dict[str, float]:
    candidates: list[tuple[float, float]] = []
    for threshold in thresholds:
        errors = []
        final_errors = []
        for tr in traces:
            pred = np.asarray(
                directed_phase_edge_ledger(
                    tr.observed_theta, tr.visibility, visibility_threshold=float(threshold)
                )["winding"],
                dtype=int,
            )
            errors.append(float(np.mean(np.abs(pred - tr.true_winding))))
            final_errors.append(abs(int(pred[-1]) - int(tr.true_winding[-1])))
        score = float(np.mean(errors) + 0.5 * np.mean(final_errors))
        candidates.append((score, float(threshold)))
    candidates.sort(key=lambda x: x[0])
    score, threshold = candidates[0]
    return {
        "directed_visibility_threshold": threshold,
        "directed_development_score": score,
    }

def tune_hysteretic_detector(traces: Sequence[DualCycleTrace]) -> dict[str, int | float]:
    candidates = []
    for sectors in (6, 8, 10, 12):
        for threshold in (0.12, 0.18, 0.24, 0.30):
            for confirm in (1, 2, 3):
                errors = []
                final_errors = []
                for tr in traces:
                    pred = hysteretic_sector_ledger(
                        tr.observed_theta,
                        tr.visibility,
                        sectors=sectors,
                        visibility_threshold=threshold,
                        confirm=confirm,
                    )["winding"]
                    pred = np.asarray(pred, dtype=int)
                    errors.append(np.mean(np.abs(pred - tr.true_winding)))
                    final_errors.append(abs(int(pred[-1]) - int(tr.true_winding[-1])))
                score = float(np.mean(errors) + 0.5 * np.mean(final_errors))
                candidates.append((score, sectors, threshold, confirm))
    candidates.sort(key=lambda x: x[0])
    score, sectors, threshold, confirm = candidates[0]
    return {
        "sectors": int(sectors),
        "visibility_threshold": float(threshold),
        "confirm": int(confirm),
        "development_score": float(score),
    }


def evaluate_ledger_trace(
    trace: DualCycleTrace, params: dict[str, int | float], random_seed: int = 7
) -> dict[str, float | int | np.ndarray]:
    hyst = hysteretic_sector_ledger(
        trace.observed_theta,
        trace.visibility,
        sectors=int(params["sectors"]),
        visibility_threshold=float(params["visibility_threshold"]),
        confirm=int(params["confirm"]),
    )
    forced_hyst = hysteretic_sector_ledger(
        trace.observed_theta,
        trace.visibility,
        sectors=int(params["sectors"]),
        visibility_threshold=float(params["visibility_threshold"]),
        confirm=int(params["confirm"]),
        force_low_visibility=True,
    )
    directed_threshold = float(params.get("directed_visibility_threshold", params["visibility_threshold"]))
    directed = directed_phase_edge_ledger(
        trace.observed_theta,
        trace.visibility,
        visibility_threshold=directed_threshold,
    )
    forced_directed = directed_phase_edge_ledger(
        trace.observed_theta,
        trace.visibility,
        visibility_threshold=directed_threshold,
        force_low_visibility=True,
    )
    node = node_only_visit_counter(
        trace.observed_theta,
        trace.visibility,
        sectors=int(params["sectors"]),
        visibility_threshold=directed_threshold,
    )
    random_map = make_random_transition_map(int(params["sectors"]), random_seed)
    random_sector_control = hysteretic_sector_ledger(
        trace.observed_theta,
        trace.visibility,
        sectors=int(params["sectors"]),
        visibility_threshold=float(params["visibility_threshold"]),
        confirm=int(params["confirm"]),
        transition_map=random_map,
    )["winding"]
    random_edge_control = matched_random_edge_ledger(
        trace.observed_theta,
        trace.visibility,
        visibility_threshold=directed_threshold,
        sectors=int(params["sectors"]),
        seed=random_seed + 991,
    )["winding"]

    true = np.asarray(trace.true_winding, dtype=int)
    true_writes = _true_append_only_writes(true)
    pred_h = np.asarray(hyst["winding"], dtype=int)
    pred_fh = np.asarray(forced_hyst["winding"], dtype=int)
    pred_d = np.asarray(directed["winding"], dtype=int)
    pred_fd = np.asarray(forced_directed["winding"], dtype=int)
    pred_n = np.asarray(node, dtype=int)
    pred_rs = np.asarray(random_sector_control, dtype=int)
    pred_re = np.asarray(random_edge_control, dtype=int)
    pred_writes = np.asarray(directed["append_only_writes"], dtype=int)

    return {
        "directed_edge_mae": float(np.mean(np.abs(pred_d - true))),
        "forced_directed_edge_mae": float(np.mean(np.abs(pred_fd - true))),
        "directed_edge_final_error": int(abs(int(pred_d[-1]) - int(true[-1]))),
        "directed_write_count_error": int(abs(int(pred_writes[-1]) - int(true_writes[-1]))),
        "directed_write_count": int(pred_writes[-1]),
        "true_write_count": int(true_writes[-1]),
        "directed_abstentions": int(directed["abstentions"]),
        "directed_accepted_edges": int(directed["accepted_edges"]),
        "hysteretic_mae": float(np.mean(np.abs(pred_h - true))),
        "forced_low_visibility_mae": float(np.mean(np.abs(pred_fh - true))),
        "online_unwrap_mae": float(np.mean(np.abs(pred_d - true))),
        "node_only_mae": float(np.mean(np.abs(pred_n - true))),
        "matched_random_mae": float(np.mean(np.abs(pred_re - true))),
        "matched_random_sector_mae": float(np.mean(np.abs(pred_rs - true))),
        "hysteretic_final_error": int(abs(int(pred_h[-1]) - int(true[-1]))),
        "online_unwrap_final_error": int(abs(int(pred_d[-1]) - int(true[-1]))),
        "abstentions": int(hyst["abstentions"]),
        "true_winding": true,
        "true_append_only_writes": true_writes,
        "hysteretic_winding": pred_h,
        "directed_edge_winding": pred_d,
        "directed_append_only_writes": pred_writes,
        "online_unwrap_winding": pred_d,
        "node_winding": pred_n,
        "matched_random_winding": pred_re,
    }

def ledger_benchmark(seed: int = 2205) -> tuple[dict[str, int | float], pd.DataFrame, DualCycleTrace, dict[str, object]]:
    dev = [
        simulate_dual_cycle(4500, affinity=1.8, observation_noise=0.035, dropout_probability=0.04, low_visibility_probability=0.06, seed=seed + i)
        for i in range(4)
    ]
    params = tune_hysteretic_detector(dev)
    params.update(tune_directed_phase_ledger(dev))
    environments = [
        ("DEV_LIKE", dict(observation_noise=0.04, dropout_probability=0.05, low_visibility_probability=0.08, affinity=1.8)),
        ("NOISY", dict(observation_noise=0.08, dropout_probability=0.08, low_visibility_probability=0.12, affinity=1.8)),
        ("DROPOUT", dict(observation_noise=0.04, dropout_probability=0.15, low_visibility_probability=0.18, affinity=1.8)),
        ("WEAK_ARROW", dict(observation_noise=0.04, dropout_probability=0.05, low_visibility_probability=0.08, affinity=0.6)),
        ("REVERSIBLE", dict(observation_noise=0.04, dropout_probability=0.05, low_visibility_probability=0.08, affinity=0.0)),
    ]
    rows = []
    example_trace = None
    example_eval = None
    for j, (name, kwargs) in enumerate(environments):
        tr = simulate_dual_cycle(12000, seed=seed + 100 + j, **kwargs)
        ev = evaluate_ledger_trace(tr, params, random_seed=seed + 500 + j)
        rows.append(
            {
                "environment": name,
                "steps": len(tr.observed_theta),
                "true_final_winding": int(tr.true_winding[-1]),
                **{k: v for k, v in ev.items() if np.isscalar(v)},
            }
        )
        if name == "NOISY":
            example_trace = tr
            example_eval = ev
    assert example_trace is not None and example_eval is not None
    return params, pd.DataFrame(rows), example_trace, example_eval
