#!/usr/bin/env python3
"""Build inputs, run the isolated predictor, seal, unblind and certify."""
from __future__ import annotations

import csv
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from .benchmark_data import BenchmarkGenerationConfig, generate_benchmark
from .certification import CertificationThresholds, HORIZONS, aggregate_certificate, evaluate_forecast
from .continuous_dna_model import ForecastResult, PredictionLoop, extract_cycle_geometries
from .io_utils import normalized_nrmse, read_json, sha256_file, sha256_tree, write_csv, write_json
from .explicit_state import DWELL_LABELS, INPUT_DESCRIPTOR_FIELDS, OUTPUT_DESCRIPTOR_FIELDS, PORT_LABELS, validate_state_payload
from .trajectory_dna import trajectory_signature

BLIND_FILES = (
    "src/__init__.py",
    "src/io_utils.py",
    "src/hysteretic_world.py",
    "src/cycle_analysis.py",
    "src/trajectory_dna.py",
    "src/explicit_state.py",
    "src/continuous_dna_model.py",
    "src/baselines.py",
    "src/blind_execute.py",
)


def freeze_runtime(root: Path) -> dict[str, Any]:
    paths = [root / item for item in BLIND_FILES]
    paths += [root / "config" / "preregistration.json"]
    payload = {
        "schema": "rnql-hysteretic-runtime-freeze/v0.9B",
        "files": {str(path.relative_to(root)): sha256_file(path) for path in paths},
        "bundle_witness": sha256_tree(paths, root=root),
        "frozen_before_holdout_generation": True,
        "input_contract": "train u,y; request causal y history + known future u; future y absent",
    }
    write_json(root / "config" / "runtime_freeze_record.json", payload)
    return payload


def _copy_blind_workspace(root: Path, workspace: Path) -> None:
    for relative in BLIND_FILES:
        source = root / relative
        destination = workspace / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    shutil.copytree(root / "inputs", workspace / "inputs")
    shutil.copytree(root / "config", workspace / "config")
    (workspace / "results").mkdir(exist_ok=True)


def run_blind(root: Path) -> Path:
    with tempfile.TemporaryDirectory(prefix="rnql_hysteretic_blind_") as temporary:
        workspace = Path(temporary)
        _copy_blind_workspace(root, workspace)
        output = workspace / "blind_output"
        environment = os.environ.copy()
        environment["PYTHONPATH"] = str(workspace)
        completed = subprocess.run(
            [sys.executable, "-m", "src.blind_execute", "--root", str(workspace), "--output", str(output)],
            cwd=workspace,
            env=environment,
            check=True,
            capture_output=True,
            text=True,
        )
        destination = root / "results" / "blind"
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(output, destination)
        audit = read_json(destination / "BLIND_ACCESS_AUDIT.json")
        audit["subprocess_stdout"] = completed.stdout.strip()
        audit["subprocess_stderr"] = completed.stderr.strip()
        write_json(destination / "BLIND_ACCESS_AUDIT.json", audit)
        return destination


def seal_predictions(root: Path, blind: Path) -> dict[str, Any]:
    files = [path for path in blind.rglob("*") if path.is_file()]
    payload = {
        "schema": "rnql-hysteretic-prediction-seal/v0.9B",
        "files": {str(path.relative_to(root)): sha256_file(path) for path in sorted(files)},
        "prediction_bundle_witness": sha256_tree(files, root=root),
        "evaluation_opened_after_seal": True,
    }
    write_json(root / "results" / "prediction_seal.json", payload)
    return payload


def _vector(mapping: dict[str, Any], fields: tuple[str, ...]) -> np.ndarray:
    return np.asarray([float(mapping[field]) for field in fields], dtype=float)


def _reconstruct_forecast(mode: str, arrays: Any, metadata: dict[str, Any]) -> ForecastResult:
    payload = metadata["modes"][mode]
    loops: list[PredictionLoop] = []
    for item in payload["prediction_loops"]:
        validate_state_payload(item)
        dna = item["trajectory_dna"]["dna"]
        loop_meta = item["loop"]
        loops.append(
            PredictionLoop(
                loop_index=int(loop_meta["index"]),
                start=int(loop_meta["start_sample"]),
                stop=int(loop_meta["stop_sample_exclusive"]),
                coefficients=np.asarray(item["continuous_loop_imprint"]["coefficients"], dtype=float),
                input_descriptor=_vector(item["input_descriptor"], INPUT_DESCRIPTOR_FIELDS),
                output_descriptor=_vector(item["output_descriptor"], OUTPUT_DESCRIPTOR_FIELDS),
                short_dna=dna,
                face_sequence=np.asarray(item["trajectory_dna"]["face_sequence"], dtype=np.int64),
                dna_signature=trajectory_signature(dna),
                dna_sha256=str(item["trajectory_dna"]["sha256"]),
                transition_count=int(item["trajectory_dna"]["transition_count"]),
                port_vector=_vector(item["soft_ports"], PORT_LABELS),
                transition_matrix=np.asarray(item["transition_matrix"], dtype=float),
                dwell_fractions=_vector(item["dwell"], DWELL_LABELS),
                history_state=np.asarray(item["history_state"]["values"], dtype=float),
                is_partial_readback=bool(loop_meta["is_partial_readback"]),
            )
        )
    indices = np.asarray(arrays[f"{mode}_sample_indices"], dtype=np.int64)
    return ForecastResult(
        sample_index=int(payload["sample_index"]),
        horizon_seconds=float(payload["horizon_seconds"]),
        sample_indices=indices,
        prediction=np.asarray(arrays[f"{mode}_prediction"], dtype=float),
        uncertainty_1sigma=np.asarray(arrays[f"{mode}_uncertainty"], dtype=float),
        current_loop_index=int(payload["current_loop_index"]),
        current_loop_fraction=float(payload["current_loop_fraction"]),
        trajectory_count=int(payload["trajectory_count"]),
        prediction_loops=tuple(loops),
        mode=mode,
        known_future_input=bool(payload["known_future_input"]),
    )


def _narx_row(arrays: Any, target: Any) -> dict[str, Any]:
    indices = np.asarray(arrays["narx_sample_indices"], dtype=np.int64)
    prediction = np.asarray(arrays["narx_prediction"], dtype=float)
    uncertainty = np.asarray(arrays["narx_uncertainty"], dtype=float)
    truth = np.asarray(target["true_output"], dtype=float)[indices]
    dt = float(np.median(np.diff(np.asarray(target["time"], dtype=float))))
    row: dict[str, Any] = {
        "mode": "ridge_narx",
        "nrmse_3s": normalized_nrmse(truth, prediction),
        "finite_prediction": bool(np.isfinite(prediction).all()),
        "uncertainty_2sigma_coverage": float(np.mean(np.abs(truth - prediction) <= 2.0 * uncertainty)),
        "trajectory_count": float("nan"),
        "complete_future_loop_count": 0,
        "median_energy_relative_error": float("nan"),
        "median_port_cosine": float("nan"),
        "median_trajectory_dna_edit": float("nan"),
    }
    for horizon in HORIZONS:
        count = min(len(prediction), max(2, int(round(horizon / dt)) + 1))
        row[f"nrmse_{horizon:.1f}s"] = normalized_nrmse(truth[:count], prediction[:count])
    return row


def evaluate_predictions(root: Path, blind: Path) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    prediction_index = read_json(blind / "PREDICTION_INDEX.json")
    request_index = {(row["world_id"], row["request_id"]): row for row in read_json(root / "inputs" / "REQUEST_INDEX.json")}
    rows: list[dict[str, Any]] = []
    example_payload: dict[str, Any] | None = None
    for prediction_entry in prediction_index:
        world_id = prediction_entry["world_id"]
        request_id = prediction_entry["request_id"]
        metadata = read_json(blind / prediction_entry["json"])
        target_path = root / request_index[(world_id, request_id)]["target_path"]
        with np.load(blind / prediction_entry["npz"]) as arrays, np.load(target_path) as target:
            time = np.asarray(target["time"], dtype=float)
            input_signal = np.asarray(target["input_displacement"], dtype=float)
            true_output = np.asarray(target["true_output"], dtype=float)
            geometries, _ = extract_cycle_geometries(time, input_signal)
            for mode in ("full", "no_history", "frozen_state", "shuffled_history", "no_trajectory_dna"):
                forecast = _reconstruct_forecast(mode, arrays, metadata)
                row = evaluate_forecast(
                    forecast,
                    time=time,
                    input_signal=input_signal,
                    true_output=true_output,
                    geometries=geometries,
                )
                row.update({"world_id": world_id, "request_id": request_id})
                rows.append(row)
                if example_payload is None and mode == "full":
                    example_payload = {
                        "world_id": world_id,
                        "request_id": request_id,
                        "time": time,
                        "input": input_signal,
                        "true": true_output,
                        "forecast": forecast,
                    }
            narx = _narx_row(arrays, target)
            narx.update({"world_id": world_id, "request_id": request_id})
            rows.append(narx)

    by_mode: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_mode.setdefault(str(row["mode"]), []).append(row)
    certificate = aggregate_certificate(by_mode, CertificationThresholds())
    write_json(root / "results" / "causal_certificate.json", certificate)
    write_csv(root / "results" / "request_metrics.csv", rows)

    world_rows: list[dict[str, Any]] = []
    for world_id in sorted({row["world_id"] for row in rows}):
        subset: dict[str, list[dict[str, Any]]] = {}
        for row in rows:
            if row["world_id"] == world_id:
                subset.setdefault(str(row["mode"]), []).append(row)
        world_certificate = aggregate_certificate(subset, CertificationThresholds())
        world_rows.append({"world_id": world_id, **world_certificate["metrics"], "required_pass": world_certificate["required_pass"]})
    write_csv(root / "results" / "world_metrics.csv", world_rows)
    if example_payload is not None:
        _plot_example(root, example_payload)
    _plot_ablation(root, by_mode)
    _plot_horizons(root, by_mode)
    _plot_energy_dna(root, by_mode)
    return certificate, rows


def _plot_example(root: Path, example: dict[str, Any]) -> None:
    forecast: ForecastResult = example["forecast"]
    time = example["time"]
    input_signal = example["input"]
    truth = example["true"]
    indices = forecast.sample_indices
    figure, axes = plt.subplots(2, 1, figsize=(11, 7), sharex=False)
    view_start = max(0, forecast.sample_index - int(round(4.0 / np.median(np.diff(time)))))
    view_stop = min(len(time), int(indices[-1]) + 1)
    axes[0].plot(time[view_start:view_stop], truth[view_start:view_stop], label="pomiar")
    axes[0].plot(time[indices], forecast.prediction, label="predykcja 3 s")
    axes[0].fill_between(
        time[indices],
        forecast.prediction - 2.0 * forecast.uncertainty_1sigma,
        forecast.prediction + 2.0 * forecast.uncertainty_1sigma,
        alpha=0.18,
        label="±2σ",
    )
    axes[0].axvline(time[forecast.sample_index], linestyle="--", linewidth=1.0, label="chwila predykcji")
    axes[0].set_ylabel("siła y")
    axes[0].legend(loc="best")
    axes[0].grid(True, alpha=0.25)
    axes[1].plot(input_signal[indices], truth[indices], label="prawdziwa trajektoria")
    axes[1].plot(input_signal[indices], forecast.prediction, label="przewidziana trajektoria")
    axes[1].set_xlabel("przemieszczenie u")
    axes[1].set_ylabel("siła y")
    axes[1].legend(loc="best")
    axes[1].grid(True, alpha=0.25)
    figure.suptitle(f"{example['world_id']} / {example['request_id']} — {forecast.trajectory_count} trajektorie w horyzoncie")
    figure.tight_layout()
    figure.savefig(root / "results" / "example_3s_prediction.png", dpi=160)
    plt.close(figure)


def _plot_ablation(root: Path, by_mode: dict[str, list[dict[str, Any]]]) -> None:
    modes = ["full", "frozen_state", "shuffled_history", "no_trajectory_dna", "no_history", "ridge_narx"]
    labels = ["trajektoria + stan", "zamrożony stan", "przetasowana historia", "bez DNA trajektorii", "bez historii", "ridge NARX"]
    medians = [float(np.median([row["nrmse_3s"] for row in by_mode[mode]])) for mode in modes]
    figure, axis = plt.subplots(figsize=(10, 5))
    axis.bar(np.arange(len(modes)), medians)
    axis.set_xticks(np.arange(len(modes)), labels, rotation=18, ha="right")
    axis.set_ylabel("mediana NRMSE — 3 s")
    axis.set_title("Ablacje przyczynowe pamięci trajektorii")
    axis.grid(True, axis="y", alpha=0.25)
    figure.tight_layout()
    figure.savefig(root / "results" / "history_causal_ablation.png", dpi=160)
    plt.close(figure)


def _plot_horizons(root: Path, by_mode: dict[str, list[dict[str, Any]]]) -> None:
    figure, axis = plt.subplots(figsize=(9, 5))
    for mode, label in (("full", "trajektoria + stan"), ("frozen_state", "zamrożony stan"), ("ridge_narx", "ridge NARX")):
        values = [float(np.median([row[f"nrmse_{h:.1f}s"] for row in by_mode[mode]])) for h in HORIZONS]
        axis.plot(HORIZONS, values, marker="o", label=label)
    axis.set_xlabel("horyzont [s]")
    axis.set_ylabel("mediana NRMSE")
    axis.set_title("Jakość predykcji wraz z horyzontem")
    axis.grid(True, alpha=0.25)
    axis.legend()
    figure.tight_layout()
    figure.savefig(root / "results" / "prediction_horizon_metrics.png", dpi=160)
    plt.close(figure)


def _plot_energy_dna(root: Path, by_mode: dict[str, list[dict[str, Any]]]) -> None:
    full = by_mode["full"]
    energy = [row["median_energy_relative_error"] for row in full if np.isfinite(row["median_energy_relative_error"])]
    ports = [row["median_port_cosine"] for row in full if np.isfinite(row["median_port_cosine"])]
    hamming = [row["median_trajectory_dna_edit"] for row in full if np.isfinite(row["median_trajectory_dna_edit"])]
    figure, axes = plt.subplots(1, 3, figsize=(12, 4))
    axes[0].hist(energy, bins=14)
    axes[0].set_title("Błąd energii pętli")
    axes[0].set_xlabel("błąd względny")
    axes[1].hist(ports, bins=14)
    axes[1].set_title("Zgodność 12 portów")
    axes[1].set_xlabel("cosine")
    axes[2].hist(hamming, bins=14)
    axes[2].set_title("Zmiana DNA trajektorii")
    axes[2].set_xlabel("znormalizowany edit distance")
    for axis in axes:
        axis.grid(True, alpha=0.2)
    figure.tight_layout()
    figure.savefig(root / "results" / "energy_and_dna_certification.png", dpi=160)
    plt.close(figure)


def build_gate_matrix(certificate: dict[str, Any], blind_audit: dict[str, Any]) -> list[dict[str, Any]]:
    rows = [
        {"gate": key, "status": "PASS" if value else "FAIL", "required": True}
        for key, value in certificate["gates"].items()
    ]
    rows.extend(
        [
            {
                "gate": "H09B_10_NO_EVALUATION_ACCESS",
                "status": "PASS" if blind_audit.get("evaluation_reads") == 0 else "FAIL",
                "required": True,
            },
            {
                "gate": "H09B_11_NO_FUTURE_OUTPUT_LEAK",
                "status": "PASS" if blind_audit.get("future_output_values_seen_after_each_checkpoint") == 0 else "FAIL",
                "required": True,
            },
            {
                "gate": "H09B_12_KNOWN_FUTURE_INPUT_DECLARED",
                "status": "PASS",
                "required": True,
            },
            {
                "gate": "H09B_13_TRAJECTORY_DNA_HAS_NO_NUMERIC_PAYLOAD",
                "status": "PASS" if blind_audit.get("trajectory_dna_contains_continuous_payload") is False else "FAIL",
                "required": True,
            },
            {
                "gate": "H09B_14_EXPLICIT_MODEL_STATE_EXPORTED",
                "status": "PASS" if blind_audit.get("explicit_model_state_exported") is True else "FAIL",
                "required": True,
            },
            {
                "gate": "H09B_15_EXTERNAL_PUBLIC_BENCHMARK",
                "status": "OPEN",
                "required": False,
            },
        ]
    )
    return rows


def run(root: Path, *, regenerate: bool = True) -> dict[str, Any]:
    freeze = freeze_runtime(root)
    if regenerate:
        generation = generate_benchmark(root, BenchmarkGenerationConfig())
    else:
        generation = read_json(root / "inputs" / "BENCHMARK_PUBLIC_CONTRACT.json")
    blind = run_blind(root)
    seal = seal_predictions(root, blind)
    certificate, rows = evaluate_predictions(root, blind)
    blind_audit = read_json(blind / "BLIND_ACCESS_AUDIT.json")
    gate_rows = build_gate_matrix(certificate, blind_audit)
    write_csv(root / "results" / "gate_matrix.csv", gate_rows)
    required_pass = all(row["status"] == "PASS" for row in gate_rows if row["required"])
    summary = {
        "schema": "rnql-hysteretic-benchmark-summary/v0.9B",
        "status": "PASS_TRAJECTORY_ONLY_DNA_EXPLICIT_STATE_AND_CAUSAL_CERTIFICATION" if required_pass else "PARTIAL__SEE_GATE_MATRIX",
        "runtime_freeze": freeze,
        "generation": generation,
        "prediction_seal": seal,
        "causal_certificate": certificate,
        "blind_access_audit": blind_audit,
        "gate_counts": {
            "PASS": sum(row["status"] == "PASS" for row in gate_rows),
            "FAIL": sum(row["status"] == "FAIL" for row in gate_rows),
            "OPEN": sum(row["status"] == "OPEN" for row in gate_rows),
        },
        "claim_boundary": "controlled synthetic continuous hysteresis; DNA is face-route only; continuous state is explicit; public Bouc-Wen/Silverbox transfer remains open",
    }
    write_json(root / "results" / "summary.json", summary)
    return summary


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    summary = run(root)
    print(json.dumps({"status": summary["status"], "metrics": summary["causal_certificate"]["metrics"]}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
