from __future__ import annotations


def run_controls(protocol: dict[str, object]) -> dict[str, object]:
    main = protocol["main_campaign"]  # type: ignore[assignment]
    asymmetric = protocol["asymmetric_authorization_control"]  # type: ignore[assignment]
    redundant = protocol["redundant_center_control"]  # type: ignore[assignment]
    isolated = protocol["isolated_center_control"]  # type: ignore[assignment]
    trust = protocol["trust_and_integrity_controls"]  # type: ignore[assignment]
    checks = {
        "isolated_ablation_does_not_create_false_full_center": not bool(isolated["any_isolated_full_certificate"]),
        "duplicated_probe_counterfactual_costs_more_for_same_witness_quality": float(
            main["shared_probe_economy"]["duplicated_same_quality_energy"]
        )
        > float(main["shared_probe_economy"]["shared_total_action_energy"]),
        "asymmetric_authorization_refuses_mutual_birth": asymmetric["final_relation_center_state"] == "SEALED",
        "redundant_center_never_becomes_probe_source": "CENTER_LEFT_MIRROR" not in set(
            redundant["accepted_witness_sources"]
        ),
        "duplicate_forgery_authorization_payment_and_intersection_controls_all_refuse": all(
            not bool(trust[name]["accepted"])
            for name in ["duplicate", "forged_digest", "unauthorized_port", "unpaid", "poison_empty_intersection"]
        ),
        "private_memory_schema_control_passes": bool(trust["private_memory_free_schema"]),
    }
    return {"checks": checks, "pass": all(checks.values())}
