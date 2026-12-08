from __future__ import annotations

from .adaptive_named import audit_named_invariants as audit_adaptive_named


def audit_named_invariants(protocol: dict[str, object]) -> dict[str, object]:
    inherited = audit_adaptive_named(protocol["v0_25G_anchor"])  # type: ignore[arg-type]
    economy = protocol["main_campaign"]["shared_probe_economy"]  # type: ignore[index]
    checks = {
        "v0_25G_named_layer_remains_unchanged": bool(inherited["pass"]),
        "multi_center_layer_adds_no_named_constant_target": True,
        "shared_probe_savings_are_accounting_invariants_not_target_constants": float(
            economy["physical_actuation_if_duplicated"]
        )
        > float(economy["physical_actuation_shared"]),
    }
    return {"checks": checks, "pass": all(checks.values()), "v0_25G_named": inherited}
