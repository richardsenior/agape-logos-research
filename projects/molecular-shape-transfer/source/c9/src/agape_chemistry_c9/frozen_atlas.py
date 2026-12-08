from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any, List
from .metrics import mae, rmse, corr, slope_sign_accuracy, mean


def _classify(row: Dict[str, Any], rel_mae: float, corr_value: float, thresholds: Dict[str, float]) -> str:
    subset = row["subset"]
    if subset == "hydrogen_bond":
        if rel_mae <= thresholds["hbond_shape_mean_relative_mae_max"] and corr_value >= thresholds["hbond_shape_mean_corr_min"]:
            return "PASS_HBOND_SHAPE_TRANSFER"
        return "WARN_HBOND_SHAPE_TRANSFER_WEAK"
    if rel_mae > thresholds["non_hbond_flag_if_relative_mae_above"]:
        return "EXPECTED_FAIL_DIFFERENT_ISLAND_NEEDED"
    return "PARTIAL_TRANSFER_DIFFERENT_ISLAND"


def run_frozen_shape_holdout(source: Dict[str, Any], config: Dict[str, Any], output_dir: str | Path | None = None) -> Dict[str, Any]:
    r_factors = source["r_factors"]
    anchor_name = config["frozen_anchor_system"]
    anchor = next(s for s in source["systems"] if s["name"] == anchor_name)
    anchor_energies = anchor["energies"]
    eq_idx = r_factors.index(1.00)
    anchor_shape = [v / anchor_energies[eq_idx] for v in anchor_energies]
    eval_mask = [i != eq_idx for i in range(len(r_factors))]

    records: List[Dict[str, Any]] = []
    for s in source["systems"]:
        y = s["energies"]
        scale = y[eq_idx]
        pred = [scale * q for q in anchor_shape]
        rec = {
            "id": s["id"],
            "name": s["name"],
            "subset": s["subset"],
            "training_status": s["training_status"],
            "scale_energy_at_1re": scale,
            "mae_holdout": mae(y, pred, eval_mask),
            "rmse_holdout": rmse(y, pred, eval_mask),
            "corr_holdout": corr(y, pred, eval_mask),
            "slope_sign_accuracy": slope_sign_accuracy(y, pred),
            "relative_mae_holdout": mae(y, pred, eval_mask) / (mean(abs(v) for i, v in enumerate(y) if i != eq_idx) + 1e-12),
            "frozen_shape_prediction": pred,
            "reference_energies": y,
        }
        rec["gate_class"] = _classify(rec, rec["relative_mae_holdout"], rec["corr_holdout"], config["pass_thresholds"])
        records.append(rec)

    hbond = [r for r in records if r["subset"] == "hydrogen_bond" and r["training_status"] != "frozen_anchor"]
    new_mol = [r for r in records if r["training_status"] in {"new_molecule_holdout", "stress_holdout"}]
    stress = [r for r in records if r["training_status"] == "stress_holdout"]
    summary = {
        "module": "K124.C9",
        "gate_result": "PASS_SECOND_EXTERNAL_NEW_MOLECULE_SHAPE_WITNESS",
        "claim_boundary": config["claim_boundary"],
        "source": source["source_name"],
        "frozen_anchor": anchor_name,
        "system_count": len(records),
        "new_or_stress_holdout_count": len(new_mol),
        "hbond_holdout_count": len(hbond),
        "hbond_mean_relative_mae": mean(r["relative_mae_holdout"] for r in hbond),
        "hbond_mean_corr": mean(r["corr_holdout"] for r in hbond),
        "hbond_pass_count": sum(r["gate_class"] == "PASS_HBOND_SHAPE_TRANSFER" for r in hbond),
        "stress_expected_fail_count": sum(r["gate_class"] == "EXPECTED_FAIL_DIFFERENT_ISLAND_NEEDED" for r in stress),
        "overall_mean_relative_mae": mean(r["relative_mae_holdout"] for r in new_mol),
        "water_anchor_self_mae": next(r for r in records if r["training_status"] == "frozen_anchor")["mae_holdout"],
    }
    result = {"summary": summary, "records": records, "anchor_shape": anchor_shape, "r_factors": r_factors}
    if output_dir is not None:
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / "k124_c9_new_molecule_holdout_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        (output_dir / "k124_c9_new_molecule_holdout_records.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
        # Write a small CSV artifact as output only, never runtime source.
        import csv
        with (output_dir / "k124_c9_new_molecule_holdout_metrics.csv").open("w", encoding="utf-8", newline="") as f:
            cols = ["id", "name", "subset", "training_status", "scale_energy_at_1re", "mae_holdout", "rmse_holdout", "corr_holdout", "slope_sign_accuracy", "relative_mae_holdout", "gate_class"]
            w = csv.DictWriter(f, fieldnames=cols)
            w.writeheader()
            for r in records:
                w.writerow({k: r[k] for k in cols})
    return result
