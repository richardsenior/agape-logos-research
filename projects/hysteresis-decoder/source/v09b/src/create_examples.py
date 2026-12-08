#!/usr/bin/env python3
"""Create GUI examples with trajectory-only DNA and explicit state."""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from .continuous_dna_model import ContinuousTrajectoryDNAModel, extract_cycle_geometries, extract_loop_records
from .explicit_state import model_state_payload, trajectory_state_payload, write_json
from .hysteretic_world import WorldProgram, parameters_for_variant, simulate_world


def create(root: Path) -> None:
    world = simulate_world(
        WorldProgram(duration=100.0, dt=0.01, seed=1701, variant=1),
        parameters_for_variant(1),
    )
    records, _ = extract_loop_records(world.time, world.input_displacement, world.output_force)
    geometries, _ = extract_cycle_geometries(world.time, world.input_displacement)
    training_count = min(len(records) - 5, max(24, int(len(records) * 0.58)))
    model = ContinuousTrajectoryDNAModel()
    model.fit(records, training_count)
    loop_index = training_count + 3
    geometry = geometries[loop_index]
    sample = geometry.start + int(0.35 * (geometry.stop - geometry.start))
    observed = world.output_force.copy()
    observed[sample + 1 :] = np.nan
    forecast = model.forecast(
        time=world.time,
        input_signal=world.input_displacement,
        observed_output=observed,
        cycle_geometries=geometries,
        completed_context=records[training_count:loop_index],
        sample_index=sample,
        horizon_seconds=3.0,
    )
    example_dir = root / "examples"
    genome_dir = root / "genomes"
    example_dir.mkdir(parents=True, exist_ok=True)
    genome_dir.mkdir(parents=True, exist_ok=True)
    with (example_dir / "demo_bouc_wen.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time", "input", "output"])
        writer.writerows(zip(world.time, world.input_displacement, world.output_force))
    with (example_dir / "demo_prediction.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["time", "input", "true_output", "predicted_output", "sigma"])
        for index, prediction, sigma in zip(forecast.sample_indices, forecast.prediction, forecast.uncertainty_1sigma):
            writer.writerow([world.time[index], world.input_displacement[index], world.output_force[index], prediction, sigma])
    current = forecast.prediction_loops[0]
    (genome_dir / "EXAMPLE_TRAJECTORY.dna").write_text(current.short_dna + "\n", encoding="ascii")
    write_json(genome_dir / "EXAMPLE_TRAJECTORY_STATE.json", trajectory_state_payload(current))
    write_json(genome_dir / "EXAMPLE_MODEL_STATE.json", model_state_payload(model))
    write_json(
        example_dir / "demo_session.json",
        {
            "schema": "rnql-hysteretic-demo-session/v0.9B",
            "training_loop_count": training_count,
            "checkpoint_loop": loop_index,
            "checkpoint_sample": sample,
            "trajectory_count_in_horizon": forecast.trajectory_count,
            "current_trajectory_dna_sha256": current.dna_sha256,
            "model_contract": model.model_contract(),
            "representation_contract": {
                "dna": "face-change trajectory only",
                "continuous_state": "explicit JSON",
            },
        },
    )


if __name__ == "__main__":
    create(Path(__file__).resolve().parents[1])
