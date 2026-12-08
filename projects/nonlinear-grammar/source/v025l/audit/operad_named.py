from __future__ import annotations


def audit_named_invariants(protocol: dict[str, object], config: dict[str, object]) -> dict[str, object]:
    main = protocol["main_operad_campaign"]  # type: ignore[assignment]
    layers = main["layer_summary"]
    forward_registry = main["forward_learning"]["registry"]
    reverse_registry = main["reverse_learning"]["registry"]

    primitive_terms = [
        row["terms"] for row in forward_registry["primitives"]
    ]
    derived_terms = [
        row["terms"] for row in forward_registry["derived"]
    ]
    reverse_derived_kinds = [
        row["expression"]["kind"] for row in reverse_registry["derived"]
    ]
    checks = {
        "external_auditor_recognizes_unary_quadratic_first_law": any(
            row == [{"exponents": [2], "coefficient": "1/2"}] for row in primitive_terms
        ),
        "external_auditor_recognizes_binary_product_second_law": any(
            row == [{"exponents": [1, 1], "coefficient": "1/3"}] for row in primitive_terms
        ),
        "external_auditor_recognizes_composed_third_law": derived_terms
        == [[{"exponents": [1, 2], "coefficient": "1/6"}]],
        "third_law_is_named_only_after_runtime_birth": layers[2]["origin"] == "OPERAD_COMPOSED",
        "reverse_third_law_is_derived_as_inverse_composition": reverse_derived_kinds
        == ["OPERAD_COMPOSED_INVERSE"],
        "external_auditor_recognizes_middle_stack_insertion": layers[1]["insertion_slot"] == 1,
        "external_auditor_recognizes_zero_global_overlap": main["global_patch_intersection_size"] == 0,
        "relation_center_is_open": main["relation_compiler_sheaf_state"] == "OPEN",
    }
    failed = [name for name, passed in checks.items() if not passed]
    return {"checks": checks, "pass": not failed, "failed_checks": failed}
