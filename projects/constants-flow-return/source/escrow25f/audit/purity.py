from __future__ import annotations

from pathlib import Path


FORBIDDEN_FRAGMENTS = (
    "math.pi",
    "numpy.pi",
    "np.pi",
    "golden",
    "fibonacci",
    "lucas",
    "bbp",
    "sin(",
    "cos(",
    "exp(",
)


def audit_core_purity(root: Path) -> dict[str, object]:
    violations: list[dict[str, object]] = []
    for path in sorted(root.rglob("*.py")):
        text = path.read_text(encoding="utf-8").lower()
        for fragment in FORBIDDEN_FRAGMENTS:
            if fragment in text:
                violations.append(
                    {
                        "file": str(path.relative_to(root.parent)),
                        "fragment": fragment,
                    }
                )
    return {
        "pass": not violations,
        "violations": violations,
        "violation_count": len(violations),
        "scanned_files": len(list(root.rglob("*.py"))),
    }
