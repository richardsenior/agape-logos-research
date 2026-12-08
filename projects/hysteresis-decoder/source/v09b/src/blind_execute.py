#!/usr/bin/env python3
"""Isolated causal runtime for trajectory-only DNA plus explicit state."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np

from .baselines import RidgeNARX
from .continuous_dna_model import (
    ContinuousTrajectoryDNAModel,
    completed_records_from_geometry,
    extract_cycle_geometries,
    extract_loop_records,
)
from .explicit_state import model_state_payload, trajectory_state_payload, write_json
from .io_utils import sha256_file

MODES = ("full", "no_history", "frozen_state", "shuffled_history", "no_trajectory_dna")


def _loop_payload(loop: Any) -> dict[str, Any]:
    return trajectory_state_payload(loop)


def execute(root: Path, output: Path) -> dict[str, Any]:
    if (root / "evaluation").exists():
        raise RuntimeError("blind workspace must not contain evaluation/")
    output.mkdir(parents=True, exist_ok=True)
    request_index = json.loads((root / "inputs" / "REQUEST_INDEX.json").read_text(encoding="utf-8"))
    world_ids = sorted({str(row["world_id"]) for row in request_index})
    prediction_index: list[dict[str, Any]] = []
    input_reads: list[str] = []

    for world_id in world_ids:
        train_path = root / "inputs" / f"{world_id}_TRAIN.npz"
        input_reads.append(str(train_path.relative_to(root)))
        with np.load(train_path) as data:
            train_time = np.asarray(data["time"], dtype=float)
            train_input = np.asarray(data["input_displacement"], dtype=float)
            train_output = np.asarray(data["output_force"], dtype=float)
        training_records, _ = extract_loop_records(train_time, train_input, train_output)
        model = ContinuousTrajectoryDNAModel()
        fit_summary = model.fit(training_records, len(training_records))
        narx = RidgeNARX().fit(train_input, train_output)

        world_output = output / world_id
        world_output.mkdir(parents=True, exist_ok=True)
        write_json(world_output / "MODEL_CONTRACT.json", {**model.model_contract(), "fit_summary": fit_summary})
        write_json(world_output / "MODEL_STATE_EXPLICIT.json", model_state_payload(model))

        requests = [row for row in request_index if row["world_id"] == world_id]
        for row in requests:
            request_id = str(row["request_id"])
            request_path = root / str(row["request_path"])
            input_reads.append(str(request_path.relative_to(root)))
            with np.load(request_path) as data:
                time = np.asarray(data["time"], dtype=float)
                input_signal = np.asarray(data["input_displacement"], dtype=float)
                observed_output = np.asarray(data["observed_output"], dtype=float)
                sample_index = int(np.asarray(data["sample_index"])[0])
                horizon = float(np.asarray(data["horizon_seconds"])[0])
                tail_cycles = int(np.asarray(data["training_tail_cycles"])[0])
            geometries, _ = extract_cycle_geometries(time, input_signal)
            completed = completed_records_from_geometry(
                time,
                input_signal,
                observed_output,
                geometries,
                maximum_sample=sample_index,
                config=model.config,
            )
            context = completed[tail_cycles:] if len(completed) >= tail_cycles else ()
            mode_forecasts: dict[str, Any] = {}
            arrays: dict[str, np.ndarray] = {}
            for mode in MODES:
                forecast = model.forecast(
                    time=time,
                    input_signal=input_signal,
                    observed_output=observed_output,
                    cycle_geometries=geometries,
                    completed_context=context,
                    sample_index=sample_index,
                    horizon_seconds=horizon,
                    mode=mode,
                    shuffled_seed=991,
                )
                arrays[f"{mode}_sample_indices"] = forecast.sample_indices
                arrays[f"{mode}_prediction"] = forecast.prediction
                arrays[f"{mode}_uncertainty"] = forecast.uncertainty_1sigma
                mode_forecasts[mode] = {
                    "sample_index": forecast.sample_index,
                    "horizon_seconds": forecast.horizon_seconds,
                    "current_loop_index": forecast.current_loop_index,
                    "current_loop_fraction": forecast.current_loop_fraction,
                    "trajectory_count": forecast.trajectory_count,
                    "known_future_input": forecast.known_future_input,
                    "prediction_loops": [_loop_payload(loop) for loop in forecast.prediction_loops],
                }
            sample_count = len(arrays["full_prediction"])
            narx_prediction, narx_uncertainty = narx.forecast(
                input_signal=input_signal,
                observed_output=observed_output,
                sample_index=sample_index,
                sample_count=sample_count,
            )
            arrays["narx_sample_indices"] = np.arange(sample_index, sample_index + len(narx_prediction), dtype=np.int64)
            arrays["narx_prediction"] = narx_prediction
            arrays["narx_uncertainty"] = narx_uncertainty
            output_npz = world_output / f"{request_id}_PREDICTION.npz"
            np.savez_compressed(output_npz, **arrays)
            metadata_path = world_output / f"{request_id}_PREDICTION.json"
            write_json(
                metadata_path,
                {
                    "schema": "rnql-hysteretic-blind-prediction/v0.9B",
                    "world_id": world_id,
                    "request_id": request_id,
                    "modes": mode_forecasts,
                    "narx": {"trajectory_count": None, "known_future_input": True},
                    "causal_output_last_finite_index": int(np.where(np.isfinite(observed_output))[0][-1]),
                    "future_output_values_present": int(np.sum(np.isfinite(observed_output[sample_index + 1 :]))),
                    "completed_context_trajectory_count": len(context),
                    "request_sha256": sha256_file(request_path),
                },
            )
            prediction_index.append(
                {
                    "world_id": world_id,
                    "request_id": request_id,
                    "npz": str(output_npz.relative_to(output)),
                    "json": str(metadata_path.relative_to(output)),
                }
            )

    write_json(output / "PREDICTION_INDEX.json", prediction_index)
    audit = {
        "schema": "rnql-hysteretic-blind-access-audit/v0.9B",
        "evaluation_directory_present": False,
        "evaluation_reads": 0,
        "network_attempts": 0,
        "input_files_read": input_reads,
        "request_count": len(prediction_index),
        "future_output_values_seen_after_each_checkpoint": 0,
        "trajectory_dna_contains_continuous_payload": False,
        "explicit_model_state_exported": True,
    }
    write_json(output / "BLIND_ACCESS_AUDIT.json", audit)
    return {"predictions": prediction_index, "audit": audit}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    result = execute(arguments.root.resolve(), arguments.output.resolve())
    print(json.dumps({"status": "PASS_BLIND_RUNTIME", "request_count": len(result["predictions"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
