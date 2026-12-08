from __future__ import annotations

from fractions import Fraction

from mrk_core.operad_experiment import build_operad_world, learn_grammar_direction, run_main_campaign
from mrk_core.operadic_grammar import CompilerND, ExactAffineND, GrammarRegistry, PairSample, infer_modifier


def test_runtime_has_no_named_modifier_catalog(operad_result):
    main = operad_result["main_operad_campaign"]
    assert main["runtime_predeclared_modifier_catalog_count"] == 0
    assert main["runtime_predeclared_operation_name_count"] == 0


def test_forward_and_reverse_grammars_are_independently_certified(operad_result):
    main = operad_result["main_operad_campaign"]
    assert main["forward_learning"]["status"] == "CERTIFIED"
    assert main["reverse_learning"]["status"] == "CERTIFIED"


def test_layer_target_support_arity_degree_and_slot_are_recovered(operad_result):
    layers = operad_result["main_operad_campaign"]["layer_summary"]
    assert [row["target_axis"] for row in layers] == [0, 2, 1]
    assert [row["support_axes"] for row in layers] == [[1], [0, 1], [0, 2]]
    assert [row["arity"] for row in layers] == [1, 2, 2]
    assert [row["degree"] for row in layers] == [2, 2, 3]
    assert [row["insertion_slot"] for row in layers] == [1, 1, 3]


def test_grammar_birth_is_conservative_reuse_before_new_symbol(operad_result):
    main = operad_result["main_operad_campaign"]
    assert main["grammar_origins"] == ["PRIMITIVE_BORN", "PRIMITIVE_BORN", "OPERAD_COMPOSED"]
    registry = main["forward_learning"]["registry"]
    assert registry["primitive_count"] == 2
    assert registry["derived_count"] == 1


def test_reverse_grammar_recovers_composed_inverse(operad_result):
    registry = operad_result["main_operad_campaign"]["reverse_learning"]["registry"]
    assert registry["primitive_count"] == 2
    assert registry["derived_count"] == 1
    assert registry["derived"][0]["expression"]["kind"] == "OPERAD_COMPOSED_INVERSE"


def test_prefix_digest_chain_is_exact(operad_result):
    sections = operad_result["main_operad_campaign"]["forward_learning"]["sections"]
    for index in range(1, len(sections)):
        layer = sections[index]["compiler"]["layers"][-1]
        assert layer["prefix_digest_before"] == sections[index - 1]["compiler"]["compiler_digest"]
        assert layer["prefix_digest_after"] == sections[index]["compiler"]["compiler_digest"]


def test_every_local_section_fits_all_events_in_its_patch(operad_result):
    main = operad_result["main_operad_campaign"]
    assert all(row["exact_patch_fit"] for row in main["forward_learning"]["sections"])
    assert all(row["exact_patch_fit"] for row in main["reverse_learning"]["sections"])


def test_no_single_deepest_compiler_is_used_as_a_global_fallback(operad_result):
    main = operad_result["main_operad_campaign"]
    assert main["runtime_global_compiler_present"] is False
    assert main["global_patch_intersection_size"] == 0
    assert main["forward_reverse_eventwise_roundtrip_exact"] is True


def test_generic_inference_refuses_two_coordinate_residual():
    affine = ExactAffineND.create("A", "B", [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0])
    compiler = CompilerND.from_affine(affine)
    registry = GrammarRegistry()
    rows = [
        PairSample("e0", (Fraction(1), Fraction(2), Fraction(3)), (Fraction(2), Fraction(3), Fraction(3))),
        PairSample("e1", (Fraction(2), Fraction(3), Fraction(4)), (Fraction(4), Fraction(5), Fraction(4))),
    ]
    result = infer_modifier(
        compiler,
        registry,
        training_pairs=rows,
        holdout_pairs=[],
        overlap_pairs=[],
        layer_index=1,
        scope_event_ids=["e0", "e1"],
        maximum_arity=2,
        maximum_degree=3,
        maximum_terms=2,
    )
    assert result["status"] == "NO_VALID_MODIFIER"


def test_world_patch_cover_is_discovered_not_passed_to_learner(operad_config):
    section = operad_config["layer_grammar_operad"]
    world = build_operad_world(section)
    assert [len(row) for row in world["discovered_patches"]] == [9, 9, 9, 9]
    assert world["discovered_patches"] == world["audit_patches"]


def test_directional_learner_can_run_on_reordered_delivery(operad_config):
    section = operad_config["layer_grammar_operad"]
    world = build_operad_world(section, schedule_variant="reordered")
    result = learn_grammar_direction(world, section, direction="FORWARD")
    assert result["status"] == "CERTIFIED"
    assert result["registry"]["primitive_count"] == 2
    assert result["registry"]["derived_count"] == 1


def test_main_campaign_opens_relation_compiler_sheaf(operad_config):
    main = run_main_campaign(operad_config)
    assert main["relation_compiler_sheaf_state"] == "OPEN"
