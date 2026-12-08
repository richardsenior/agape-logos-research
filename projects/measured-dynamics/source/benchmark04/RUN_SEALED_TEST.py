from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import hashlib
import json
import sys

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.benchmark_data import (  # noqa: E402
    cascaded_tanks_official,
    sha256,
    silverbox_official,
    source_manifest,
)
from src.bouc_wen_control import development_and_test  # noqa: E402
from src.mrk_v04 import fit_model, nrmse, r2, rmse, simulate  # noqa: E402


def canonical_sha(obj: dict) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def load_and_verify() -> tuple[dict, dict, dict]:
    cfg = json.loads((ROOT / "config" / "frozen_protocol.json").read_text())
    seal = json.loads((ROOT / "config" / "protocol_seal.json").read_text())
    if canonical_sha(cfg) != seal["protocol_sha256"]:
        raise RuntimeError("protocol hash mismatch")
    dev = json.loads((ROOT / "results" / "development_discovery.json").read_text())
    if dev["protocol_sha256"] != seal["protocol_sha256"]:
        raise RuntimeError("development result was not produced under the final sealed protocol")
    actual = source_manifest()
    for key, entry in cfg["official_sources"].items():
        if key == "bouc_wen_control":
            continue
        archive = "SilverboxFiles.zip" if key == "silverbox" else "CascadedTanksFiles.zip"
        if actual[archive]["sha256"] != entry["expected_sha256"]:
            raise RuntimeError(f"source hash mismatch: {archive}")
    return cfg, seal, dev


def fit_from_spec(u: np.ndarray, y: np.ndarray, spec: dict, max_rows: int):
    return fit_model(
        u,
        y,
        tuple(spec["ops"]),
        p_short=spec["p_short"],
        p_long=spec["p_long"],
        delay=spec["delay"],
        ridge_alpha=spec["ridge_alpha"],
        cycle_alpha=spec["cycle_alpha"],
        variants=spec.get("feature_variant", {}),
        seed=spec["seed"],
        max_rows=max_rows,
    )


def evaluate(dataset: str, split: str, model_name: str, model, series, unit_scale: float = 1.0, unit: str = "native"):
    # Only the allowed initialization outputs are passed. No later y value is visible to simulate().
    y_init = series.y[: series.initialization].copy()
    pred, clip_rate = simulate(model, series.u, y_init, n_init=series.initialization)
    start = series.initialization
    metrics = {
        "dataset": dataset,
        "split": split,
        "model": model_name,
        "n": len(series.y) - start,
        "rmse_native": rmse(series.y[start:], pred[start:]),
        "rmse_reported": rmse(series.y[start:], pred[start:]) * unit_scale,
        "reported_unit": unit,
        "nrmse": nrmse(series.y[start:], pred[start:]),
        "r2": r2(series.y[start:], pred[start:]),
        "clip_rate": clip_rate,
    }
    # Causality audit: altering inaccessible test outputs after initialization must not change predictions.
    altered = np.concatenate([y_init, np.full(max(0, len(series.y) - len(y_init)), 1e9)])
    pred2, _ = simulate(model, series.u, altered, n_init=series.initialization)
    metrics["causal_tail_invariance_max_abs"] = float(np.max(np.abs(pred - pred2)))
    return metrics, pred


def save_model(name: str, model) -> None:
    (ROOT / "models" / f"{name}.json").write_text(json.dumps(asdict(model), indent=2), encoding="utf-8")


def main() -> None:
    cfg, seal, dev = load_and_verify()
    profiles = cfg["development_splits"]
    pred_dir = ROOT / "results" / "predictions"
    pred_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    prediction_hashes = {}

    # Silverbox: exact official train/test split.
    sb_train, sb_tests = silverbox_official()
    sb_dev = dev["datasets"]["silverbox"]
    sb_models = {
        "mrk_final": fit_from_spec(sb_train.u, sb_train.y, sb_dev["selected_model"], profiles["silverbox"]["max_fit_rows"]),
        "port_only": fit_from_spec(sb_train.u, sb_train.y, sb_dev["port_only_baseline"]["model"], profiles["silverbox"]["max_fit_rows"]),
        "mechanism_ablation": fit_from_spec(sb_train.u, sb_train.y, sb_dev["mechanism_ablation"]["model"], profiles["silverbox"]["max_fit_rows"]),
    }
    for model_name, model in sb_models.items():
        save_model(f"silverbox_{model_name}", model)
        for split, series in sb_tests.items():
            rec, pred = evaluate("silverbox", split, model_name, model, series, 1000.0, "mV")
            rows.append(rec)
            p = pred_dir / f"silverbox__{split}__{model_name}.npz"
            np.savez_compressed(p, u=series.u, y_true=series.y, y_pred=pred, initialization=series.initialization)
            prediction_hashes[p.name] = sha256(p)

    # Cascaded Tanks.
    ct_train, ct_test = cascaded_tanks_official()
    ct_dev = dev["datasets"]["cascaded_tanks"]
    ct_models = {
        "mrk_final": fit_from_spec(ct_train.u, ct_train.y, ct_dev["selected_model"], profiles["cascaded_tanks"]["max_fit_rows"]),
        "port_only": fit_from_spec(ct_train.u, ct_train.y, ct_dev["port_only_baseline"]["model"], profiles["cascaded_tanks"]["max_fit_rows"]),
        "mechanism_ablation": fit_from_spec(ct_train.u, ct_train.y, ct_dev["mechanism_ablation"]["model"], profiles["cascaded_tanks"]["max_fit_rows"]),
    }
    for model_name, model in ct_models.items():
        save_model(f"cascaded_tanks_{model_name}", model)
        rec, pred = evaluate("cascaded_tanks", "cascaded_tanks_test", model_name, model, ct_test, 1.0, "V")
        rows.append(rec)
        p = pred_dir / f"cascaded_tanks__test__{model_name}.npz"
        np.savez_compressed(p, u=ct_test.u, y_true=ct_test.y, y_pred=pred, initialization=ct_test.initialization)
        prediction_hashes[p.name] = sha256(p)

    # Independently seeded Bouc-Wen control test.
    bw_train, bw_val, bw_test = development_and_test()
    bw_full_u = np.concatenate([bw_train.u, bw_val.u])
    bw_full_y = np.concatenate([bw_train.y, bw_val.y])
    bw_dev = dev["datasets"]["bouc_wen_control"]
    bw_models = {
        "mrk_final": fit_from_spec(bw_full_u, bw_full_y, bw_dev["selected_model"], profiles["bouc_wen_control"]["max_fit_rows"]),
        "port_only": fit_from_spec(bw_full_u, bw_full_y, bw_dev["port_only_baseline"]["model"], profiles["bouc_wen_control"]["max_fit_rows"]),
        "mechanism_ablation": fit_from_spec(bw_full_u, bw_full_y, bw_dev["mechanism_ablation"]["model"], profiles["bouc_wen_control"]["max_fit_rows"]),
    }
    for model_name, model in bw_models.items():
        save_model(f"bouc_wen_control_{model_name}", model)
        rec, pred = evaluate("bouc_wen_control", "independent_seed_test", model_name, model, bw_test, 1.0, "normalized displacement")
        rows.append(rec)
        p = pred_dir / f"bouc_wen_control__test__{model_name}.npz"
        np.savez_compressed(p, u=bw_test.u, y_true=bw_test.y, y_pred=pred, initialization=bw_test.initialization)
        prediction_hashes[p.name] = sha256(p)

    df = pd.DataFrame(rows)
    df.to_csv(ROOT / "results" / "sealed_test_metrics.csv", index=False)

    # Deterministic, predeclared comparisons.
    comparisons = []
    for dataset, split_group in [
        ("silverbox", sorted(df[df.dataset == "silverbox"].split.unique())),
        ("cascaded_tanks", ["cascaded_tanks_test"]),
        ("bouc_wen_control", ["independent_seed_test"]),
    ]:
        for split in split_group:
            q = df[(df.dataset == dataset) & (df.split == split)].set_index("model")
            final = float(q.loc["mrk_final", "rmse_native"])
            port = float(q.loc["port_only", "rmse_native"])
            abl = float(q.loc["mechanism_ablation", "rmse_native"])
            comparisons.append(
                {
                    "dataset": dataset,
                    "split": split,
                    "final_rmse_native": final,
                    "port_only_rmse_native": port,
                    "mechanism_ablation_rmse_native": abl,
                    "relative_gain_vs_port": (port - final) / (port + 1e-12),
                    "relative_gain_vs_mechanism_ablation": (abl - final) / (abl + 1e-12),
                }
            )
    comp_df = pd.DataFrame(comparisons)
    comp_df.to_csv(ROOT / "results" / "sealed_test_comparisons.csv", index=False)

    gain_min = cfg["external_pass_rule"]["measured_benchmark_relative_gain_minimum"]
    bw_gain_min = cfg["external_pass_rule"]["bouc_wen_cycle_relative_gain_minimum"]
    silver_rows = comp_df[comp_df.dataset == "silverbox"]
    tanks_row = comp_df[comp_df.dataset == "cascaded_tanks"].iloc[0]
    bw_row = comp_df[comp_df.dataset == "bouc_wen_control"].iloc[0]

    gates = {
        "protocol_hash_verified": True,
        "source_hashes_verified": True,
        "official_test_not_used_for_selection": bool(not dev["official_test_used_for_selection"]),
        "silverbox_chain_hypothesis": (
            "PORT" in sb_dev["selected_chain"] and "REFINE" in sb_dev["selected_chain"] and "CYCLE" not in sb_dev["selected_chain"]
        ),
        "cascaded_tanks_branch_hypothesis": "BRANCH" in ct_dev["selected_chain"],
        "bouc_wen_cycle_hypothesis": "CYCLE" in bw_dev["selected_chain"],
        "silverbox_external_gain_all_reported_splits": bool((silver_rows.relative_gain_vs_port >= gain_min).all()),
        "cascaded_tanks_external_branch_gain": bool(tanks_row.relative_gain_vs_mechanism_ablation >= gain_min),
        "bouc_wen_external_cycle_gain": bool(bw_row.relative_gain_vs_mechanism_ablation >= bw_gain_min),
        "causal_tail_invariance": bool((df.causal_tail_invariance_max_abs == 0).all()),
        "stable_clip_rate": bool((df.loc[df.model == "mrk_final", "clip_rate"] <= cfg["acceptance"]["maximum_guard_clip_rate"]).all()),
    }
    integrity_keys = ["protocol_hash_verified", "source_hashes_verified", "official_test_not_used_for_selection", "causal_tail_invariance"]
    mechanism_keys = ["silverbox_chain_hypothesis", "cascaded_tanks_branch_hypothesis", "bouc_wen_cycle_hypothesis"]
    measured_keys = ["silverbox_external_gain_all_reported_splits", "cascaded_tanks_external_branch_gain"]
    if all(gates[k] for k in integrity_keys) and all(gates[k] for k in mechanism_keys) and all(gates[k] for k in measured_keys) and gates["bouc_wen_external_cycle_gain"] and gates["stable_clip_rate"]:
        verdict = "PASS_MEASURED_EXTERNAL_RESIDUAL_CHAIN_TRANSFER"
    elif all(gates[k] for k in integrity_keys) and sum(gates[k] for k in mechanism_keys) >= 2 and sum(gates[k] for k in measured_keys) >= 1:
        verdict = "PARTIAL_PASS_MECHANISM_TRANSFER_WITH_EXTERNAL_LIMITATIONS"
    else:
        verdict = "FAIL_EXTERNAL_TRANSFER_GATE"

    summary = {
        "version": cfg["version"],
        "protocol_sha256": seal["protocol_sha256"],
        "verdict": verdict,
        "gates": gates,
        "selected_chains": {
            "silverbox": sb_dev["selected_chain"],
            "cascaded_tanks": ct_dev["selected_chain"],
            "bouc_wen_control": bw_dev["selected_chain"],
        },
        "comparisons": comparisons,
        "prediction_hashes": prediction_hashes,
        "claim_boundary": [
            "Silverbox and Cascaded Tanks are public measured datasets; Bouc-Wen is a locally generated positive control.",
            "The protocol is locally sealed but not externally preregistered or independently administered.",
            "Descriptive ranges of the archives were inspected before the final seal; no official test output was used for fitting or operation selection.",
            "The result concerns a finite repair library and an operational loss; it does not establish a unique physical ontology of residuals.",
        ],
    }
    (ROOT / "results" / "sealed_test_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps({"verdict": verdict, "gates": gates, "comparisons": comparisons}, indent=2))


if __name__ == "__main__":
    main()
