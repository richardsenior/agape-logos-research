from __future__ import annotations

import json
from pathlib import Path

from mrk_global_zeta.experiment import run_gate
from mrk_global_zeta.reporting import write_outputs

ROOT = Path(__file__).resolve().parent
summary = run_gate(ROOT / "configs/default.json", ROOT / "outputs/default_run")
write_outputs(summary, ROOT)
# Documentation is generated from the frozen numeric summary.
exec((ROOT / "tools/generate_package_docs.py").read_text(encoding="utf-8"), {"__file__": str(ROOT / "tools/generate_package_docs.py")})

controls = summary["controls"]
report = f"""# Raport kontroli v0.22

- rozłączna suma: `{controls['disjoint_union_rule']}`;
- fałszywa komórka relacyjna dla sumy: `{controls['disjoint_union_relation_birth']}`;
- błąd przetasowanej relacji: `{controls['shuffled_holdout_relative_error']:.6g}`;
- dualność bez dodatniej polaryzacji: min eigenvalue `{controls['off_circle_polarization_min_eigenvalue']:.6g}`;
- zmiany chartu: `{controls['chart_passed']}/{controls['chart_trials']}`;
- wszystkie kontrole: `{controls['all_controls_pass']}`.
"""
(ROOT / "outputs/controls/CONTROLS_REPORT_PL.md").write_text(report, encoding="utf-8")
(ROOT / "outputs/controls/controls.json").write_text(json.dumps(controls, indent=2, ensure_ascii=False), encoding="utf-8")
print(summary["verdict"])
print(f"{summary['criteria_passed']} / {summary['criteria_total']} criteria")
