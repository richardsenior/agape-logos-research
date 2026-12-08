#!/usr/bin/env python3
"""Generate deterministic train/request/target bundles for the blind benchmark."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

from .continuous_dna_model import ContinuousDNAModelConfig, extract_loop_records
from .hysteretic_world import WorldProgram, metadata, parameters_for_variant, simulate_world
from .io_utils import write_json


@dataclass(frozen=True, slots=True)
class BenchmarkGenerationConfig:
    world_count: int = 5
    duration: float = 160.0
    dt: float = 0.01
    train_fraction: float = 0.58
    requests_per_world: int = 12
    horizon_seconds: float = 3.0
    future_padding_seconds: float = 2.2
    training_tail_cycles: int = 2
    checkpoint_fraction: float = 0.35


def _request_indices(records: tuple[Any, ...], training_loop_count: int, request_count: int) -> np.ndarray:
    lower = training_loop_count + 3
    upper = len(records) - 4
    if upper <= lower:
        raise ValueError("world does not contain enough test trajectories")
    return np.unique(np.linspace(lower, upper, request_count, dtype=int))


def generate_benchmark(root: Path, config: BenchmarkGenerationConfig | None = None) -> dict[str, Any]:
    settings = BenchmarkGenerationConfig() if config is None else config
    inputs = root / "inputs"
    evaluation = root / "evaluation"
    for directory in (inputs, evaluation):
        directory.mkdir(parents=True, exist_ok=True)
    request_root = inputs / "requests"
    request_root.mkdir(parents=True, exist_ok=True)

    index_rows: list[dict[str, Any]] = []
    world_summaries: list[dict[str, Any]] = []
    for world_index in range(settings.world_count):
        program = WorldProgram(
            duration=settings.duration,
            dt=settings.dt,
            seed=700 + world_index,
            variant=world_index,
            train_fraction=settings.train_fraction,
        )
        world = simulate_world(program, parameters_for_variant(world_index))
        records, _boundaries = extract_loop_records(
            world.time,
            world.input_displacement,
            world.output_force,
            ContinuousDNAModelConfig(),
        )
        training_loop_count = int(np.floor(len(records) * settings.train_fraction))
        training_loop_count = max(ContinuousDNAModelConfig().minimum_training_loops, training_loop_count)
        split_sample = int(records[training_loop_count - 1].stop)
        train_stop = min(len(world.time), split_sample + 1)
        world_id = f"BW_{world_index:02d}"
        np.savez_compressed(
            inputs / f"{world_id}_TRAIN.npz",
            time=world.time[:train_stop],
            input_displacement=world.input_displacement[:train_stop],
            output_force=world.output_force[:train_stop],
            dt=np.asarray([settings.dt], dtype=float),
        )
        write_json(inputs / f"{world_id}_PUBLIC_METADATA.json", {
            "world_id": world_id,
            "training_loop_count": training_loop_count,
            "train_stop_sample": train_stop,
            "input_future_known": True,
            "hidden_parameters_withheld": True,
        })
        write_json(evaluation / f"{world_id}_PRIVATE_METADATA.json", metadata(world))

        world_request_dir = request_root / world_id
        world_target_dir = evaluation / world_id
        world_request_dir.mkdir(parents=True, exist_ok=True)
        world_target_dir.mkdir(parents=True, exist_ok=True)
        selected_indices = _request_indices(records, training_loop_count, settings.requests_per_world)
        for request_number, loop_index in enumerate(selected_indices):
            loop = records[int(loop_index)]
            checkpoint = loop.start + int(settings.checkpoint_fraction * (loop.stop - loop.start))
            tail_loop_index = max(0, training_loop_count - settings.training_tail_cycles)
            request_start = max(0, int(records[tail_loop_index].start) - 5)
            requested_stop = checkpoint + int(round((settings.horizon_seconds + settings.future_padding_seconds) / settings.dt)) + 1
            request_stop = min(len(world.time), requested_stop)
            local_time = world.time[request_start:request_stop] - world.time[request_start]
            local_input = world.input_displacement[request_start:request_stop]
            local_truth = world.output_force[request_start:request_stop]
            local_checkpoint = int(checkpoint - request_start)
            observed = np.full_like(local_truth, np.nan)
            observed[: local_checkpoint + 1] = local_truth[: local_checkpoint + 1]
            request_id = f"REQ_{request_number:03d}"
            np.savez_compressed(
                world_request_dir / f"{request_id}.npz",
                time=local_time,
                input_displacement=local_input,
                observed_output=observed,
                sample_index=np.asarray([local_checkpoint], dtype=np.int64),
                horizon_seconds=np.asarray([settings.horizon_seconds], dtype=float),
                training_tail_cycles=np.asarray([settings.training_tail_cycles], dtype=np.int64),
            )
            np.savez_compressed(
                world_target_dir / f"{request_id}_TARGET.npz",
                time=local_time,
                input_displacement=local_input,
                true_output=local_truth,
                hidden_hysteresis=world.hidden_hysteresis[request_start:request_stop],
                cumulative_work=world.cumulative_work[request_start:request_stop],
                global_start=np.asarray([request_start], dtype=np.int64),
                global_checkpoint=np.asarray([checkpoint], dtype=np.int64),
            )
            index_rows.append(
                {
                    "world_id": world_id,
                    "request_id": request_id,
                    "request_path": str((world_request_dir / f"{request_id}.npz").relative_to(root)),
                    "target_path": str((world_target_dir / f"{request_id}_TARGET.npz").relative_to(root)),
                    "checkpoint_loop_index": int(loop_index),
                    "checkpoint_fraction": settings.checkpoint_fraction,
                }
            )
        world_summaries.append(
            {
                "world_id": world_id,
                "loop_count": len(records),
                "training_loop_count": training_loop_count,
                "request_count": len(selected_indices),
                "train_stop_sample": train_stop,
            }
        )

    write_json(inputs / "REQUEST_INDEX.json", index_rows)
    write_json(
        inputs / "BENCHMARK_PUBLIC_CONTRACT.json",
        {
            "schema": "rnql-hysteretic-benchmark-input/v0.9B",
            "generation_config": asdict(settings),
            "worlds": world_summaries,
            "public_fields": ["time", "input_displacement", "observed_output", "sample_index", "future input"],
            "withheld_fields": ["future output", "hidden hysteresis", "cumulative damage", "world parameters"],
        },
    )
    return {"worlds": world_summaries, "requests": index_rows, "config": asdict(settings)}
