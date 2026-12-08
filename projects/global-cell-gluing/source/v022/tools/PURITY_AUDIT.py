from __future__ import annotations

import ast
from pathlib import Path

root = Path(__file__).resolve().parents[1]
module_dir = root / "mrk_global_zeta"
violations: list[str] = []
notes: list[str] = []

# 1. The direct finite-field generator must not call the recurrence/compiler layer.
experiment_path = module_dir / "experiment.py"
tree = ast.parse(experiment_path.read_text(encoding="utf-8"), filename=str(experiment_path))
generator_node = next(
    (node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "generate_direct_count_streams"),
    None,
)
if generator_node is None:
    violations.append("missing generate_direct_count_streams")
else:
    called_names: set[str] = set()
    for node in ast.walk(generator_node):
        if isinstance(node, ast.Call):
            func = node.func
            if isinstance(func, ast.Name):
                called_names.add(func.id)
            elif isinstance(func, ast.Attribute):
                called_names.add(func.attr)
    forbidden_generator_calls = {
        "infer_field_size",
        "compile_local_cell",
        "compile_global_glue",
        "fit_recurrence",
        "lstsq",
        "eig",
        "roots",
    }
    bad = sorted(called_names & forbidden_generator_calls)
    if bad:
        violations.append("generator uses forbidden observer calls: " + ", ".join(bad))
    notes.append("generator calls: " + ", ".join(sorted(called_names)))

# 2. Observer/compiler modules must not import the hidden finite-field generator.
for name in ["local_cell.py", "global_glue.py", "recurrence.py", "controls.py"]:
    text = (module_dir / name).read_text(encoding="utf-8", errors="ignore")
    if "finite_field" in text or "PrimeExtensionField" in text:
        violations.append(f"{name} imports hidden finite-field generator")

# 3. No forbidden claim or hidden audit channel in the compiler.
compiler_text = "\n".join(
    p.read_text(encoding="utf-8", errors="ignore")
    for p in module_dir.glob("*.py")
    if p.name not in {"experiment.py", "finite_field.py"}
)
for token in [
    "RH_PROVED",
    "RIEMANN_HYPOTHESIS_PROVED",
    "generator_audit['hidden_curve_audit']",
    'generator_audit["hidden_curve_audit"]',
]:
    if token in compiler_text:
        violations.append(f"forbidden token in compiler: {token}")

# 4. The classical boundary must remain an explicit NO-GO.
boundary_text = (module_dir / "riemann_boundary.py").read_text(encoding="utf-8", errors="ignore")
if "NO_GLOBAL_POLARIZATION_CERTIFICATE" not in boundary_text:
    violations.append("classical RH NO-GO status missing")

report = [
    "PURITY AUDIT v0.22",
    f"violations: {len(violations)}",
    "",
    "Checks:",
    "- direct generator separated from recurrence/compiler",
    "- compiler separated from hidden finite-field equations",
    "- no hidden-curve audit channel in observer",
    "- no RH-proof claim",
    "- explicit classical polarization NO-GO",
    "",
    *notes,
]
if violations:
    report.extend(["", "Violations:", *[f"- {item}" for item in violations]])
(root / "outputs/PURITY_AUDIT.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
if violations:
    raise SystemExit(1)
print("PURITY AUDIT PASS")
