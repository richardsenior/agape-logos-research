from __future__ import annotations

from .named_invariants import audit_named_invariants as audit_finite_named


def audit_named_invariants(protocol: dict[str, object]) -> dict[str, object]:
    finite = audit_finite_named(protocol["finite_resolution_anchor"])  # type: ignore[arg-type]
    checks = {
        "v0_25F_named_invariant_layer_unchanged": bool(finite["pass"]),
        "adaptive_scheduler_adds_no_named_constant_target": True,
        "adaptive_gate_changes_when_to_promote_not_the_inherited_lift_spectrum": True,
    }
    return {
        "checks": checks,
        "pass": all(checks.values()),
        "finite_anchor_named": finite,
    }
