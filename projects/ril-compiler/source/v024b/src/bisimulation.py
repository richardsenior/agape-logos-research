from __future__ import annotations

from itertools import permutations
from math import log2
from typing import Any, Iterable

import numpy as np

from .io_utils import stable_hash
from .minimization import moore_minimize


def machine_arrays(compiled: dict[str, Any], action_order: list[str] | None = None) -> tuple[list[str], list[str], list[list[int]], list[Any], int]:
    machine = compiled["machine"] if compiled.get("kind") == "finite_machine" else compiled
    states = list(machine["states"])
    actions = list(action_order or machine["actions"])
    index = {state: i for i, state in enumerate(states)}
    transitions = [[index[machine["transitions"][action][state]] for action in actions] for state in states]
    outputs = [machine["outputs"][state] for state in states]
    initial = index[machine["initial_state"]]
    return states, actions, transitions, outputs, initial


def minimize_machine(compiled: dict[str, Any]) -> dict[str, Any]:
    states, actions, transitions, outputs, initial = machine_arrays(compiled)
    result = moore_minimize(transitions, outputs)
    result.update({
        "actions": actions,
        "initial_class": result["partition"][initial],
        "original_state_count": len(states),
    })
    return result


def _try_rooted_isomorphism(source: dict[str, Any], target: dict[str, Any], action_map: dict[str, str]) -> dict[str, Any] | None:
    sm = source["machine"] if source.get("kind") == "finite_machine" else source
    tm = target["machine"] if target.get("kind") == "finite_machine" else target
    source_to_target: dict[str, str] = {sm["initial_state"]: tm["initial_state"]}
    target_to_source: dict[str, str] = {tm["initial_state"]: sm["initial_state"]}
    queue = [sm["initial_state"]]

    while queue:
        s = queue.pop(0)
        t = source_to_target[s]
        if sm["outputs"][s] != tm["outputs"][t]:
            return None
        for sa in sm["actions"]:
            ta = action_map[sa]
            sn = sm["transitions"][sa][s]
            tn = tm["transitions"][ta][t]
            if sn in source_to_target and source_to_target[sn] != tn:
                return None
            if tn in target_to_source and target_to_source[tn] != sn:
                return None
            if sn not in source_to_target:
                source_to_target[sn] = tn
                target_to_source[tn] = sn
                queue.append(sn)

    if len(source_to_target) != len(sm["states"]) or len(target_to_source) != len(tm["states"]):
        return None
    if len(sm["states"]) != len(tm["states"]):
        return None
    return {"state_map": source_to_target, "action_map": action_map}


def exact_blind_bisimulation(source: dict[str, Any], target: dict[str, Any], allow_action_permutation: bool = True, disclose_mapping: bool = False) -> dict[str, Any]:
    sm = source["machine"] if source.get("kind") == "finite_machine" else source
    tm = target["machine"] if target.get("kind") == "finite_machine" else target
    if len(sm["actions"]) != len(tm["actions"]):
        return {"pass": False, "classification": "ALPHABET_CARDINALITY_MISMATCH", "attempts": 0}
    if len(sm["states"]) != len(tm["states"]):
        return {"pass": False, "classification": "STATE_CARDINALITY_MISMATCH", "attempts": 0}

    target_orders = permutations(tm["actions"]) if allow_action_permutation else [tuple(tm["actions"])]
    attempts = 0
    for target_order in target_orders:
        attempts += 1
        action_map = dict(zip(sm["actions"], target_order))
        witness = _try_rooted_isomorphism(source, target, action_map)
        if witness is not None:
            relation = sorted(witness["state_map"].items())
            result = {
                "pass": True,
                "classification": "EXACT_ROOTED_BLIND_BISIMULATION",
                "attempts": attempts,
                "relation_size": len(relation),
                "relation_sha256": stable_hash(relation),
                "action_map_sha256": stable_hash(witness["action_map"]),
                "source_minimal_classes": minimize_machine(source)["minimal_class_count"],
                "target_minimal_classes": minimize_machine(target)["minimal_class_count"],
            }
            if disclose_mapping:
                result["state_map"] = witness["state_map"]
                result["action_map"] = witness["action_map"]
            return result
    return {
        "pass": False,
        "classification": "NO_ROOTED_BISIMULATION",
        "attempts": attempts,
        "source_minimal_classes": minimize_machine(source)["minimal_class_count"],
        "target_minimal_classes": minimize_machine(target)["minimal_class_count"],
    }


def transition_counts(sequences: list[dict[str, Any]] | list[list[int]], state_count: int = 4) -> np.ndarray:
    counts = np.zeros((state_count, state_count), dtype=np.int64)
    for item in sequences:
        states = item["states"] if isinstance(item, dict) else item
        for left, right in zip(states[:-1], states[1:]):
            counts[int(left), int(right)] += 1
    return counts


def smoothed_kernel(counts: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    values = np.asarray(counts, dtype=float) + float(alpha)
    return values / values.sum(axis=1, keepdims=True)


def persistence_kernel(counts: np.ndarray, alpha: float = 0.5) -> np.ndarray:
    counts = np.asarray(counts, dtype=float)
    total = float(counts.sum())
    states = counts.shape[0]
    p_self = (float(np.trace(counts)) + alpha) / (total + 2.0 * alpha)
    result = np.full((states, states), (1.0 - p_self) / (states - 1), dtype=float)
    np.fill_diagonal(result, p_self)
    return result


def js_divergence(left: np.ndarray, right: np.ndarray) -> float:
    p = np.asarray(left, dtype=float)
    q = np.asarray(right, dtype=float)
    p = p / p.sum()
    q = q / q.sum()
    middle = (p + q) / 2.0
    p_mask = p > 0
    q_mask = q > 0
    return float(0.5 * np.sum(p[p_mask] * np.log2(p[p_mask] / middle[p_mask])) + 0.5 * np.sum(q[q_mask] * np.log2(q[q_mask] / middle[q_mask])))


def kernel_distance(source: np.ndarray, target: np.ndarray) -> dict[str, Any]:
    per_state = [js_divergence(source[index], target[index]) for index in range(source.shape[0])]
    return {
        "mean_row_js": float(np.mean(per_state)),
        "max_row_js": float(np.max(per_state)),
        "per_state_js": [float(value) for value in per_state],
    }


def sequence_logloss(kernel: np.ndarray, sequences: list[dict[str, Any]] | list[list[int]]) -> dict[str, Any]:
    values: list[float] = []
    by_sequence: list[list[float]] = []
    for item in sequences:
        states = item["states"] if isinstance(item, dict) else item
        local = [-log2(float(kernel[int(left), int(right)])) for left, right in zip(states[:-1], states[1:])]
        if local:
            by_sequence.append(local)
            values.extend(local)
    array = np.asarray(values, dtype=float)
    return {
        "mean_bits": float(np.mean(array)) if len(array) else float("nan"),
        "standard_error_bits": float(np.std(array, ddof=1) / np.sqrt(len(array))) if len(array) > 1 else 0.0,
        "transition_count": int(len(array)),
        "per_transition": values,
        "by_sequence": by_sequence,
    }


def _blocks(values_by_sequence: list[list[float]], block_length: int) -> list[np.ndarray]:
    blocks: list[np.ndarray] = []
    for values in values_by_sequence:
        array = np.asarray(values, dtype=float)
        if len(array) == 0:
            continue
        if len(array) <= block_length:
            blocks.append(array)
        else:
            for start in range(0, len(array), block_length):
                block = array[start:start + block_length]
                if len(block):
                    blocks.append(block)
    return blocks


def block_bootstrap_mean_ci(values_by_sequence: list[list[float]], seed: int, replicates: int = 2000, block_length: int = 64, confidence: float = 0.95) -> dict[str, Any]:
    blocks = _blocks(values_by_sequence, block_length)
    if not blocks:
        raise ValueError("no bootstrap blocks")
    rng = np.random.default_rng(seed)
    total_length = sum(len(block) for block in blocks)
    means = np.empty(replicates, dtype=float)
    for index in range(replicates):
        sampled: list[np.ndarray] = []
        length = 0
        while length < total_length:
            block = blocks[int(rng.integers(0, len(blocks)))]
            sampled.append(block)
            length += len(block)
        values = np.concatenate(sampled)[:total_length]
        means[index] = float(np.mean(values))
    tail = (1.0 - confidence) / 2.0
    return {
        "mean": float(np.mean(np.concatenate(blocks))),
        "lower": float(np.quantile(means, tail)),
        "upper": float(np.quantile(means, 1.0 - tail)),
        "confidence": confidence,
        "replicates": replicates,
        "block_length": block_length,
        "block_count": len(blocks),
        "seed": seed,
    }


def paired_gain_sequences(source_kernel: np.ndarray, null_kernel: np.ndarray, sequences: list[dict[str, Any]]) -> list[list[float]]:
    result: list[list[float]] = []
    for item in sequences:
        states = item["states"]
        local: list[float] = []
        for left, right in zip(states[:-1], states[1:]):
            source_loss = -log2(float(source_kernel[int(left), int(right)]))
            null_loss = -log2(float(null_kernel[int(left), int(right)]))
            local.append(null_loss - source_loss)
        if local:
            result.append(local)
    return result


def operator_fingerprint(kernel: np.ndarray) -> dict[str, Any]:
    kernel = np.asarray(kernel, dtype=float)
    return {
        "argmax_next_state": np.argmax(kernel, axis=1).astype(int).tolist(),
        "ranked_next_states": np.argsort(-kernel, axis=1).astype(int).tolist(),
        "self_transition": np.diag(kernel).astype(float).tolist(),
        "off_diagonal_orientation": np.sign(kernel - kernel.T).astype(int).tolist(),
        "sha256": stable_hash(np.round(kernel, 12).tolist()),
    }


def evaluate_operator_transfer(
    source_calibration: list[dict[str, Any]],
    source_development: list[dict[str, Any]],
    target_calibration: list[dict[str, Any]],
    target_development: list[dict[str, Any]],
    target_holdout: list[dict[str, Any]],
    *,
    seed: int,
    js_margin: float = 0.01,
    smoothing: float = 0.5,
    bootstrap_replicates: int = 2000,
    block_length: int = 64,
) -> dict[str, Any]:
    source_counts = transition_counts(source_calibration)
    source_dev_counts = transition_counts(source_development)
    target_cal_counts = transition_counts(target_calibration)
    target_dev_counts = transition_counts(target_development)
    target_hold_counts = transition_counts(target_holdout)

    source_kernel = smoothed_kernel(source_counts, smoothing)
    source_dev_kernel = smoothed_kernel(source_dev_counts, smoothing)
    target_cal_kernel = smoothed_kernel(target_cal_counts, smoothing)
    target_dev_kernel = smoothed_kernel(target_dev_counts, smoothing)
    target_hold_kernel = smoothed_kernel(target_hold_counts, smoothing)
    source_persistence = persistence_kernel(source_counts, smoothing)

    source_dev_distance = kernel_distance(source_kernel, source_dev_kernel)
    js_threshold = source_dev_distance["mean_row_js"] + js_margin
    target_distance = kernel_distance(source_kernel, target_hold_kernel)
    target_internal_dev = kernel_distance(target_cal_kernel, target_dev_kernel)
    target_internal_hold = kernel_distance(target_cal_kernel, target_hold_kernel)

    source_loss = sequence_logloss(source_kernel, target_holdout)
    null_loss = sequence_logloss(source_persistence, target_holdout)
    target_oracle_loss = sequence_logloss(target_cal_kernel, target_holdout)
    gain_sequences = paired_gain_sequences(source_kernel, source_persistence, target_holdout)
    gain_ci = block_bootstrap_mean_ci(
        gain_sequences,
        seed=seed,
        replicates=bootstrap_replicates,
        block_length=block_length,
    )

    js_pass = target_distance["mean_row_js"] <= js_threshold
    specificity_pass = gain_ci["lower"] > 0.0
    near_oracle = source_loss["mean_bits"] <= target_oracle_loss["mean_bits"] + 0.05
    mechanism_pass = bool(js_pass and specificity_pass and near_oracle)
    if mechanism_pass:
        classification = "BLIND_OPERATOR_BISIMULATION_CERTIFIED"
    elif js_pass and not specificity_pass:
        classification = "PERSISTENCE_DEGENERACY_REJECTED"
    elif not js_pass and target_internal_hold["mean_row_js"] <= target_internal_dev["mean_row_js"] + 0.02:
        classification = "STABLE_TARGET_OPERATOR_MISMATCH"
    elif not near_oracle:
        classification = "FROZEN_OPERATOR_OUTPERFORMED_BY_TARGET_CALIBRATION"
    else:
        classification = "BLIND_OPERATOR_TRANSFER_NOT_CERTIFIED"

    return {
        "classification": classification,
        "mechanism_transfer_pass": mechanism_pass,
        "acceptance_rule": {
            "js_pass": "target mean row JSD <= source development JSD + 0.01",
            "specificity_pass": "95% block-bootstrap lower CI of source gain over frozen persistence null > 0",
            "near_oracle": "frozen source loss <= target-calibrated loss + 0.05 bits/transition",
            "all_required": True,
        },
        "thresholds": {
            "source_development_mean_row_js": source_dev_distance["mean_row_js"],
            "js_margin": js_margin,
            "frozen_js_threshold": js_threshold,
            "near_oracle_margin_bits": 0.05,
        },
        "checks": {
            "js_pass": js_pass,
            "specificity_pass": specificity_pass,
            "near_oracle": near_oracle,
        },
        "source": {
            "counts": source_counts.astype(int).tolist(),
            "kernel": source_kernel.tolist(),
            "persistence_kernel": source_persistence.tolist(),
            "development_distance": source_dev_distance,
            "fingerprint": operator_fingerprint(source_kernel),
        },
        "target": {
            "calibration_counts": target_cal_counts.astype(int).tolist(),
            "development_counts": target_dev_counts.astype(int).tolist(),
            "holdout_counts": target_hold_counts.astype(int).tolist(),
            "calibration_kernel": target_cal_kernel.tolist(),
            "holdout_kernel": target_hold_kernel.tolist(),
            "source_to_holdout_distance": target_distance,
            "internal_calibration_to_development_distance": target_internal_dev,
            "internal_calibration_to_holdout_distance": target_internal_hold,
            "fingerprint": operator_fingerprint(target_hold_kernel),
        },
        "losses": {
            "frozen_source": {key: value for key, value in source_loss.items() if key not in {"per_transition", "by_sequence"}},
            "frozen_persistence_null": {key: value for key, value in null_loss.items() if key not in {"per_transition", "by_sequence"}},
            "target_calibration_oracle": {key: value for key, value in target_oracle_loss.items() if key not in {"per_transition", "by_sequence"}},
            "source_gain_over_persistence_bits": null_loss["mean_bits"] - source_loss["mean_bits"],
            "source_minus_target_oracle_bits": source_loss["mean_bits"] - target_oracle_loss["mean_bits"],
            "gain_bootstrap_ci": gain_ci,
        },
        "sample_sizes": {
            "source_calibration_transitions": int(source_counts.sum()),
            "source_development_transitions": int(source_dev_counts.sum()),
            "target_calibration_transitions": int(target_cal_counts.sum()),
            "target_development_transitions": int(target_dev_counts.sum()),
            "target_holdout_transitions": int(target_hold_counts.sum()),
        },
    }
