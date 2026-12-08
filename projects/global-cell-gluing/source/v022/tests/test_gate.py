import numpy as np


def test_all_criteria(summary):
    assert summary["criteria_passed"] == summary["criteria_total"] == 21


def test_local_cells_predict_holdout(summary):
    assert all(c["recurrence_order"] == 2 for c in summary["local_cells"])
    assert max(c["holdout_max_relative_error"] for c in summary["local_cells"]) == 0


def test_positive_local_polarizations(summary):
    assert min(c["polarization_min_eigenvalue"] for c in summary["local_cells"]) > 0
    assert max(c["polarization_invariance_error"] for c in summary["local_cells"]) < 1e-10


def test_binary_rule_frozen(summary):
    g=summary["global_glue"]
    assert g["learned_rule_coefficients"] == [0,0,0,1]
    assert g["holdout_rule_error"] == 0


def test_relational_layers_are_needed(summary):
    g=summary["global_glue"]
    assert g["local_only_nrmse"] > g["pair_layer_nrmse"] > g["full_layer_nrmse"]
    assert g["full_layer_nrmse"] == 0


def test_recursive_layer_dimensions(summary):
    assert summary["global_glue"]["expected_binomial_dimensions"] == [1,6,15,20,15,6,1]
    assert [summary["global_glue"]["layer_dimensions"][str(k)] for k in range(7)] == [1,6,15,20,15,6,1]


def test_pair_and_triple_cells(summary):
    rel=summary["global_glue"]["primitive_relation_cells"]
    assert sum(r["weight"]==2 for r in rel)==3
    assert sum(r["weight"]==3 for r in rel)==1
    assert max(r["holdout_trace_max_relative_error"] for r in rel)==0


def test_relation_weight_circles(summary):
    rel=summary["global_glue"]["primitive_relation_cells"]
    assert max(r["root_modulus_max_relative_error"] for r in rel) < 1e-10


def test_global_polarization(summary):
    g=summary["global_glue"]
    assert g["global_polarization_min_eigenvalue"] > 0
    assert g["global_polarization_max_invariance_error"] < 1e-8


def test_negative_controls(summary):
    c=summary["controls"]
    assert c["disjoint_union_rule"] == "DIRECT_SUM"
    assert not c["disjoint_union_relation_birth"]
    assert c["shuffled_rejected"]
    assert c["off_circle_rejected"]
    assert c["all_controls_pass"]


def test_chart_covariance(summary):
    c=summary["controls"]
    assert c["chart_passed"] == c["chart_trials"] == 32


def test_archimedean_completion(summary):
    b=summary["riemann_boundary"]
    assert b["archimedean_cell_required"]
    assert b["xi_functional_equation_max_relative_error"] < 1e-35


def test_explicit_formula_memory(summary):
    rows=summary["riemann_boundary"]["explicit_formula_rows"]
    assert all(rows[i+1]["psi_rmse"] < rows[i]["psi_rmse"] for i in range(len(rows)-1))
    assert rows[-1]["fluctuation_r2"] > 0.9


def test_classical_rh_not_claimed(summary):
    b=summary["riemann_boundary"]
    assert b["classical_rh_status"] == "NO_GLOBAL_POLARIZATION_CERTIFICATE"
    assert b["finite_tests_can_prove_rh"] is False


def test_direct_generator_is_separated_from_compiler():
    import ast
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    tree = ast.parse((root / "mrk_global_zeta/experiment.py").read_text(encoding="utf-8"))
    node = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "generate_direct_count_streams")
    calls = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Call):
            if isinstance(child.func, ast.Name):
                calls.add(child.func.id)
            elif isinstance(child.func, ast.Attribute):
                calls.add(child.func.attr)
    assert not ({"infer_field_size", "compile_local_cell", "compile_global_glue", "lstsq", "eig", "roots"} & calls)
