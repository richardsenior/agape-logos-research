from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.benchmark_data import (  # noqa: E402
    cascaded_tanks_development,
    silverbox_development,
    write_manifests,
)
from src.bouc_wen_control import development_and_test  # noqa: E402
from src.mrk_v04 import discover_chain, make_windows, tune_current  # noqa: E402


def load_config() -> dict:
    return json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))


def protocol_for(cfg: dict, profile: dict) -> dict:
    m, a = cfg["model"], cfg["acceptance"]
    return {
        "seed": cfg["seed"],
        "p_short": m["short_lags"],
        "p_long": m["extended_lags"],
        "delay_grid": m["input_delay_grid"],
        "ridge_grid": m["ridge_grid"],
        "cycle_alpha_grid": m["cycle_alpha_grid"],
        "n_init": m["state_initialization"],
        "max_operations": m["max_operations"],
        "min_relative_gain": a["minimum_relative_validation_nrmse_gain"],
        "min_control_gain": a["minimum_relative_gain_over_matched_control"],
        "min_window_win_rate": a["minimum_validation_window_win_rate"],
        "min_control_win_rate": a["minimum_control_window_win_rate"],
        "max_clip_rate": a["maximum_guard_clip_rate"],
        "max_rows": profile["max_fit_rows"],
    }


def model_spec(model) -> dict:
    return {
        "ops": list(model.ops),
        "delay": model.delay,
        "ridge_alpha": model.ridge_alpha,
        "cycle_alpha": model.cycle_alpha,
        "p_short": model.p_short,
        "p_long": model.p_long,
        "feature_variant": model.feature_variant,
        "seed": model.seed,
    }


def summarize_discovery(name: str, result: dict) -> tuple[dict, list[dict]]:
    candidate_rows: list[dict] = []
    trace_summary = []
    for step in result["trace"]:
        step_out = {
            "step": step["step"],
            "current_ops": list(step["current_ops"]),
            "current_score": step["current_score"],
            "candidates": [],
        }
        for c in step["candidates"]:
            rec = {
                "dataset": name,
                "step": step["step"],
                "current_ops": "+".join(step["current_ops"]) or "RETURN",
                "operation": c["operation"],
                "proper_score": c["proper"]["score"],
                "control_score": c["control"]["score"] if c["control"] else None,
                "relative_gain": c["relative_gain"],
                "control_gain": c["control_gain"],
                "window_win_rate": c["window_win_rate"],
                "control_win_rate": c["control_win_rate"],
                "max_clip_rate": c["proper"]["clip"],
                "passes": c["passes"],
                "delay": c["proper"]["delay"],
                "ridge_alpha": c["proper"]["alpha"],
                "cycle_alpha": c["proper"]["cycle_alpha"],
            }
            candidate_rows.append(rec)
            step_out["candidates"].append(rec)
        trace_summary.append(step_out)
    summary = {
        "dataset": name,
        "selected_chain": list(result["ops"]),
        "validation_median_nrmse": result["best"]["score"],
        "selected_model": model_spec(result["best"]["model"]),
        "validation_windows": result["best"]["rows"],
        "trace": trace_summary,
    }
    return summary, candidate_rows


def main() -> None:
    cfg = load_config()
    write_manifests()
    profiles = cfg["development_splits"]

    sb_train, sb_val = silverbox_development(profiles["silverbox"]["train_fraction_of_official_train_val"])
    ct_train, ct_val = cascaded_tanks_development(profiles["cascaded_tanks"]["train_fraction_of_official_train_val"])
    bw_train, bw_val, _ = development_and_test()  # test object is generated but not read or evaluated here

    datasets = {
        "silverbox": (sb_train, sb_val, profiles["silverbox"]),
        "cascaded_tanks": (ct_train, ct_val, profiles["cascaded_tanks"]),
        "bouc_wen_control": (bw_train, bw_val, profiles["bouc_wen_control"]),
    }

    all_summary = {
        "version": cfg["version"],
        "protocol_sha256": json.loads((ROOT / "config" / "protocol_seal.json").read_text())["protocol_sha256"],
        "official_test_used_for_selection": False,
        "datasets": {},
    }
    table_rows: list[dict] = []

    for name, (train, val, profile) in datasets.items():
        protocol = protocol_for(cfg, profile)
        windows = make_windows(
            len(val.u), profile["validation_window_length"], profile["validation_window_count"], protocol["n_init"]
        )
        result = discover_chain(train.u, train.y, val.u, val.y, protocol, windows)
        summary, rows = summarize_discovery(name, result)

        # Frozen baselines/ablations selected on exactly the same development data.
        port_only = tune_current(train.u, train.y, val.u, val.y, ("PORT",), protocol, windows)
        if name == "silverbox":
            ablated_ops = ("PORT",)
        elif name == "cascaded_tanks":
            ablated_ops = tuple(op for op in result["ops"] if op != "BRANCH")
        else:
            ablated_ops = tuple(op for op in result["ops"] if op != "CYCLE")
        ablated = tune_current(train.u, train.y, val.u, val.y, ablated_ops, protocol, windows)
        summary["port_only_baseline"] = {
            "validation_median_nrmse": port_only["score"],
            "model": model_spec(port_only["model"]),
        }
        summary["mechanism_ablation"] = {
            "ops": list(ablated_ops),
            "validation_median_nrmse": ablated["score"],
            "model": model_spec(ablated["model"]),
        }
        summary["windows"] = windows
        all_summary["datasets"][name] = summary
        table_rows.extend(rows)
        print(name, "->", summary["selected_chain"], "validation NRMSE", summary["validation_median_nrmse"])

    (ROOT / "results" / "development_discovery.json").write_text(json.dumps(all_summary, indent=2), encoding="utf-8")
    pd.DataFrame(table_rows).to_csv(ROOT / "results" / "development_candidate_table.csv", index=False)


if __name__ == "__main__":
    main()
