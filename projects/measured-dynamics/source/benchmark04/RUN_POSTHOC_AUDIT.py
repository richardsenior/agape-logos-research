from __future__ import annotations

"""Exploratory post-unsealing audit.

This script MUST NOT alter the sealed v0.4 verdict.  It adds:
- operation-wise ablations and matched controls,
- conventional ARX / polynomial-NARX reference models selected without test tuning,
- paired block-bootstrap uncertainty,
- a distribution-shift diagnosis for Cascaded Tanks.
"""

import json
import math
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
from scipy.stats import ks_2samp

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.benchmark_data import (
    Series,
    cascaded_tanks_development,
    cascaded_tanks_official,
    silverbox_development,
    silverbox_official,
)
from src.bouc_wen_control import development_and_test
from src.mrk_v04 import Model, evaluate_model, fit_model, make_windows, nrmse, rmse, simulate, tune_current

SEED = 20260804


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def protocol_for(cfg: dict, profile: dict) -> dict:
    m = cfg["model"]
    a = cfg["acceptance"]
    return {
        "seed": cfg["seed"],
        "p_short": m["short_lags"],
        "p_long": m["extended_lags"],
        "delay_grid": m["input_delay_grid"],
        "ridge_grid": m["ridge_grid"],
        "cycle_alpha_grid": m["cycle_alpha_grid"],
        "max_operations": m["max_operations"],
        "min_relative_gain": a["minimum_relative_validation_nrmse_gain"],
        "min_control_gain": a["minimum_relative_gain_over_matched_control"],
        "min_window_win_rate": a["minimum_validation_window_win_rate"],
        "min_control_win_rate": a["minimum_control_window_win_rate"],
        "max_clip_rate": a["maximum_guard_clip_rate"],
        "n_init": m["state_initialization"],
        "max_rows": profile["max_fit_rows"],
    }


def fit_fixed(u: np.ndarray, y: np.ndarray, ops: tuple[str, ...], alpha: float, cfg: dict,
              max_rows: int, variants: dict[str, str] | None = None) -> Model:
    m = cfg["model"]
    return fit_model(
        u,
        y,
        ops,
        p_short=m["short_lags"],
        p_long=m["extended_lags"],
        delay=0,
        ridge_alpha=alpha,
        cycle_alpha=m["cycle_alpha_grid"][0],
        variants=variants or {},
        seed=cfg["seed"],
        max_rows=max_rows,
    )


def tune_ops(train: Series, val: Series, ops: tuple[str, ...], cfg: dict, profile: dict) -> tuple[Model, float]:
    protocol = protocol_for(cfg, profile)
    windows = make_windows(len(val.u), profile["validation_window_length"], profile["validation_window_count"], protocol["n_init"])
    rec = tune_current(train.u, train.y, val.u, val.y, ops, protocol, windows)
    return rec["model"], float(rec["score"])


def eval_series(dataset: str, split: str, label: str, model: Model, series: Series) -> tuple[dict, np.ndarray]:
    pred, clip = simulate(model, series.u, series.y[: series.initialization], n_init=series.initialization)
    start = series.initialization
    row = {
        "dataset": dataset,
        "split": split,
        "model": label,
        "ops": "+".join(model.ops) if model.ops else "RETURN",
        "ridge_alpha": model.ridge_alpha,
        "n": len(series.y) - start,
        "rmse": rmse(series.y[start:], pred[start:]),
        "nrmse": nrmse(series.y[start:], pred[start:]),
        "clip_rate": clip,
        "posthoc": True,
    }
    return row, pred


def block_bootstrap_gain(y: np.ndarray, p_final: np.ndarray, p_cmp: np.ndarray, start: int,
                         block: int, reps: int = 5000, seed: int = SEED) -> dict:
    yt = np.asarray(y[start:], float)
    ef = (yt - np.asarray(p_final[start:], float)) ** 2
    ec = (yt - np.asarray(p_cmp[start:], float)) ** 2
    n = len(yt)
    n_blocks = n // block
    if n_blocks < 4:
        block = max(4, n // 4)
        n_blocks = n // block
    usable = n_blocks * block
    efb = ef[:usable].reshape(n_blocks, block).sum(axis=1)
    ecb = ec[:usable].reshape(n_blocks, block).sum(axis=1)
    rng = np.random.default_rng(seed)
    # Bootstrap whole contiguous blocks with replacement; paired between models.
    idx = rng.integers(0, n_blocks, size=(reps, n_blocks))
    sf = efb[idx].sum(axis=1)
    sc = ecb[idx].sum(axis=1)
    rf = np.sqrt(sf / usable)
    rc = np.sqrt(sc / usable)
    gains = (rc - rf) / (rc + 1e-15)
    direct = (math.sqrt(float(ef[:usable].mean())), math.sqrt(float(ec[:usable].mean())))
    return {
        "block_length": int(block),
        "n_blocks": int(n_blocks),
        "bootstrap_replicates": int(reps),
        "gain_point_partitioned": float((direct[1] - direct[0]) / (direct[1] + 1e-15)),
        "gain_ci_2_5": float(np.quantile(gains, 0.025)),
        "gain_ci_97_5": float(np.quantile(gains, 0.975)),
        "probability_gain_positive": float(np.mean(gains > 0)),
        "nonoverlap_block_win_rate": float(np.mean(efb < ecb)),
    }


def canonical_pred(path: Path) -> tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    z = np.load(path)
    return z["u"], z["y_true"], z["y_pred"], int(z["initialization"])


def reference_model_audit(cfg: dict, dev: dict) -> tuple[pd.DataFrame, dict[str, dict[str, np.ndarray]]]:
    profiles = cfg["development_splits"]
    rows: list[dict] = []
    predictions: dict[str, dict[str, np.ndarray]] = {}

    # Development/test definitions. Hyperparameters are selected only on development validation.
    sb_dev_train, sb_dev_val = silverbox_development(profiles["silverbox"]["train_fraction_of_official_train_val"])
    sb_full, sb_tests = silverbox_official()
    ct_dev_train, ct_dev_val = cascaded_tanks_development(profiles["cascaded_tanks"]["train_fraction_of_official_train_val"])
    ct_full, ct_test = cascaded_tanks_official()
    bw_train, bw_val, bw_test = development_and_test()
    bw_full = Series("bouc_wen_full_development", np.concatenate([bw_train.u, bw_val.u]), np.concatenate([bw_train.y, bw_val.y]), bw_train.sampling_time, 50)

    datasets = {
        "silverbox": (sb_dev_train, sb_dev_val, sb_full, sb_tests, profiles["silverbox"]),
        "cascaded_tanks": (ct_dev_train, ct_dev_val, ct_full, {"cascaded_tanks_test": ct_test}, profiles["cascaded_tanks"]),
        "bouc_wen_control": (bw_train, bw_val, bw_full, {"independent_seed_test": bw_test}, profiles["bouc_wen_control"]),
    }
    baseline_ops = {
        "ARX4": ("PORT",),
        "ARX12": ("PORT", "EXTEND"),
        "polyNARX4": ("PORT", "REFINE"),
        "polyNARX12": ("PORT", "REFINE", "EXTEND"),
    }

    for name, (tr, va, full, tests, profile) in datasets.items():
        predictions[name] = {}
        for label, ops in baseline_ops.items():
            tuned, val_score = tune_ops(tr, va, ops, cfg, profile)
            model = fit_fixed(full.u, full.y, ops, tuned.ridge_alpha, cfg, profile["max_fit_rows"])
            for split, series in tests.items():
                row, pred = eval_series(name, split, label, model, series)
                row["development_validation_nrmse"] = val_score
                row["audit_family"] = "conventional_reference"
                rows.append(row)
                predictions[name][f"{split}::{label}"] = pred

        selected = tuple(dev["datasets"][name]["selected_chain"])
        alpha = float(dev["datasets"][name]["selected_model"]["ridge_alpha"])
        max_rows = profile["max_fit_rows"]
        # Operation-specific removals preserve all other selected operations where dependencies allow.
        removal_defs: dict[str, tuple[str, ...]] = {}
        for op in selected:
            rem = tuple(x for x in selected if x != op)
            if "BRANCH" in rem and "PORT" not in rem:
                rem = tuple(x for x in rem if x != "BRANCH")
            if "CYCLE" in rem and "PORT" not in rem:
                rem = tuple(x for x in rem if x != "CYCLE")
            removal_defs[f"remove_{op}"] = rem
        for label, ops in removal_defs.items():
            model = fit_fixed(full.u, full.y, ops, alpha, cfg, max_rows)
            for split, series in tests.items():
                row, pred = eval_series(name, split, label, model, series)
                row["development_validation_nrmse"] = np.nan
                row["audit_family"] = "operation_ablation"
                rows.append(row)
                predictions[name][f"{split}::{label}"] = pred

        # Matched control for the central specialized operation.
        central = {"silverbox": "REFINE", "cascaded_tanks": "BRANCH", "bouc_wen_control": "CYCLE"}[name]
        control = fit_fixed(full.u, full.y, selected, alpha, cfg, max_rows, variants={central: "control"})
        for split, series in tests.items():
            label = f"matched_control_{central}"
            row, pred = eval_series(name, split, label, control, series)
            row["development_validation_nrmse"] = np.nan
            row["audit_family"] = "matched_control"
            rows.append(row)
            predictions[name][f"{split}::{label}"] = pred

    return pd.DataFrame(rows), predictions


def uncertainty_audit() -> pd.DataFrame:
    summary = load_json(ROOT / "results" / "sealed_test_summary.json")
    rows = []
    block_map = {"silverbox": 512, "cascaded_tanks": 32, "bouc_wen_control": 256}
    for comp in summary["comparisons"]:
        d = comp["dataset"]
        split = comp["split"]
        stem = f"{d}__{'test' if d != 'silverbox' else split}"
        if d == "bouc_wen_control":
            stem = "bouc_wen_control__test"
        for comparator in ("port_only", "mechanism_ablation"):
            fp = ROOT / "results" / "predictions" / f"{stem}__mrk_final.npz"
            cp = ROOT / "results" / "predictions" / f"{stem}__{comparator}.npz"
            _, y, pf, init = canonical_pred(fp)
            _, y2, pc, init2 = canonical_pred(cp)
            assert init == init2 and np.array_equal(y, y2)
            rec = block_bootstrap_gain(y, pf, pc, init, block_map[d], seed=SEED + len(rows))
            rec.update({"dataset": d, "split": split, "comparator": comparator, "posthoc": True})
            rows.append(rec)
    return pd.DataFrame(rows)


def tank_diagnosis(cfg: dict) -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    profile = cfg["development_splits"]["cascaded_tanks"]
    tr, va = cascaded_tanks_development(profile["train_fraction_of_official_train_val"])
    full, test = cascaded_tanks_official()
    final_path = ROOT / "results" / "predictions" / "cascaded_tanks__test__mrk_final.npz"
    abl_path = ROOT / "results" / "predictions" / "cascaded_tanks__test__mechanism_ablation.npz"
    _, ytest, pfinal, init = canonical_pred(final_path)
    _, _, pabl, _ = canonical_pred(abl_path)
    model_json = load_json(ROOT / "models" / "cascaded_tanks_mrk_final.json")
    ym, ys = model_json["y_mean"], model_json["y_std"]
    um, us = model_json["u_mean"], model_json["u_std"]
    th = model_json["thresholds"]
    raw_thr = {
        "y_lo": ym + ys * th["y_lo"], "y_hi": ym + ys * th["y_hi"],
        "u_lo": um + us * th["u_lo"], "u_hi": um + us * th["u_hi"],
    }
    series_map = {"development_train": tr, "development_validation": va, "official_train_full": full, "official_test": test}
    qrows = []
    quantiles = [0.01, 0.10, 0.50, 0.90, 0.99]
    for name, s in series_map.items():
        dy = np.diff(s.y, prepend=s.y[0])
        for var, arr in (("u", s.u), ("y", s.y), ("dy", dy)):
            rec = {"segment": name, "variable": var}
            for q in quantiles:
                rec[f"q{int(q*100):02d}"] = float(np.quantile(arr, q))
            rec["mean"] = float(np.mean(arr)); rec["std"] = float(np.std(arr))
            qrows.append(rec)
    activ = []
    for name, s in series_map.items():
        dy = np.diff(s.y, prepend=s.y[0]); du = np.diff(s.u, prepend=s.u[0])
        activ.append({
            "segment": name,
            "y_high_rate": float(np.mean(s.y > raw_thr["y_hi"])),
            "y_low_rate": float(np.mean(s.y < raw_thr["y_lo"])),
            "u_high_rate": float(np.mean(s.u > raw_thr["u_hi"])),
            "u_low_rate": float(np.mean(s.u < raw_thr["u_lo"])),
            "y_high_receding_rate": float(np.mean((s.y > raw_thr["y_hi"]) & (dy < 0))),
            "y_high_rising_rate": float(np.mean((s.y > raw_thr["y_hi"]) & (dy > 0))),
            "u_high_falling_rate": float(np.mean((s.u > raw_thr["u_hi"]) & (du < 0))),
            "u_high_rising_rate": float(np.mean((s.u > raw_thr["u_hi"]) & (du > 0))),
        })
    ks = {}
    for var in ("u", "y", "dy"):
        a = np.diff(va.y, prepend=va.y[0]) if var == "dy" else getattr(va, var)
        b = np.diff(test.y, prepend=test.y[0]) if var == "dy" else getattr(test, var)
        k = ks_2samp(a, b)
        ks[var] = {"statistic": float(k.statistic), "pvalue": float(k.pvalue)}

    # Error by target-output quintile and branch-active regions.
    eval_rows = []
    edges = np.quantile(ytest[init:], np.linspace(0, 1, 6))
    for i in range(5):
        lo, hi = edges[i], edges[i+1]
        mask = (ytest >= lo) & (ytest <= hi if i == 4 else ytest < hi)
        mask[:init] = False
        if mask.sum() == 0:
            continue
        ef = rmse(ytest[mask], pfinal[mask]); ea = rmse(ytest[mask], pabl[mask])
        eval_rows.append({"region": f"y_quintile_{i+1}", "n": int(mask.sum()), "final_rmse": ef, "ablation_rmse": ea, "gain_final_vs_ablation": (ea-ef)/(ea+1e-15)})
    region_masks = {
        "branch_y_high": ytest > raw_thr["y_hi"],
        "branch_y_low": ytest < raw_thr["y_lo"],
        "branch_u_high": test.u > raw_thr["u_hi"],
        "branch_u_low": test.u < raw_thr["u_lo"],
        "branch_inactive": (ytest <= raw_thr["y_hi"]) & (ytest >= raw_thr["y_lo"]) & (test.u <= raw_thr["u_hi"]) & (test.u >= raw_thr["u_lo"]),
    }
    for name, mask in region_masks.items():
        mask = mask.copy(); mask[:init] = False
        if mask.sum() == 0:
            continue
        ef = rmse(ytest[mask], pfinal[mask]); ea = rmse(ytest[mask], pabl[mask])
        eval_rows.append({"region": name, "n": int(mask.sum()), "final_rmse": ef, "ablation_rmse": ea, "gain_final_vs_ablation": (ea-ef)/(ea+1e-15)})

    diag = {
        "status": "post-unsealing exploratory diagnosis; cannot alter sealed verdict",
        "raw_branch_thresholds": raw_thr,
        "ks_development_validation_vs_official_test": ks,
        "interpretation_rule": "Large activation-rate and distribution differences indicate that a branch accepted on one contiguous validation tail may not identify a stable physical mechanism.",
    }
    return pd.DataFrame(qrows), pd.DataFrame(activ), {"summary": diag, "error_regions": eval_rows}


def main() -> None:
    cfg = load_json(ROOT / "config" / "frozen_protocol.json")
    dev = load_json(ROOT / "results" / "development_discovery.json")
    out = ROOT / "results" / "posthoc"
    out.mkdir(parents=True, exist_ok=True)

    ref_df, _ = reference_model_audit(cfg, dev)
    ref_df.to_csv(out / "reference_and_ablation_metrics.csv", index=False)

    unc = uncertainty_audit()
    unc.to_csv(out / "paired_block_bootstrap.csv", index=False)

    qdf, adf, diag = tank_diagnosis(cfg)
    qdf.to_csv(out / "cascaded_tanks_distribution_quantiles.csv", index=False)
    adf.to_csv(out / "cascaded_tanks_branch_activation.csv", index=False)
    (out / "cascaded_tanks_diagnosis.json").write_text(json.dumps(diag, indent=2), encoding="utf-8")

    summary = {
        "status": "POSTHOC_EXPLORATORY_DOES_NOT_CHANGE_SEALED_VERDICT",
        "reference_models": int(len(ref_df)),
        "bootstrap_comparisons": int(len(unc)),
        "tanks_ks": diag["summary"]["ks_development_validation_vs_official_test"],
    }
    (out / "posthoc_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
