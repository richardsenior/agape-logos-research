from __future__ import annotations


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    raw = protocol["operad_controls"]  # type: ignore[assignment]
    checks = dict(raw["checks"])
    failed = [name for name, passed in checks.items() if not passed]
    return {"checks": checks, "pass": not failed, "failed_checks": failed}
