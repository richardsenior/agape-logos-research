from __future__ import annotations


def _main(sheaf_result):
    return sheaf_result["main_sheaf_campaign"]


def test_forward_sheaf_has_three_local_sections(sheaf_result):
    sheaf = _main(sheaf_result)["forward_negotiation"]["sheaf"]
    assert sheaf["section_count"] == 3
    assert sheaf["modifier_layer_count"] == 2


def test_reverse_sheaf_has_three_local_sections(sheaf_result):
    sheaf = _main(sheaf_result)["reverse_negotiation"]["sheaf"]
    assert sheaf["section_count"] == 3
    assert sheaf["modifier_layer_count"] == 2


def test_forward_stack_is_affine_x_shear_y_shear(sheaf_result):
    assert _main(sheaf_result)["forward_deepest_operation_signature"] == [
        "AFFINE", "SHEAR_X", "SHEAR_Y"
    ]


def test_reverse_stack_wraps_prefix_in_inverse_order(sheaf_result):
    assert _main(sheaf_result)["reverse_deepest_operation_signature"] == [
        "SHEAR_Y", "SHEAR_X", "AFFINE"
    ]


def test_forward_modifiers_are_recovered_exactly(sheaf_result):
    assert _main(sheaf_result)["forward_discovered_shear_coefficients"] == ["1/2", "-1/3"]


def test_reverse_modifiers_are_exact_inverses(sheaf_result):
    assert _main(sheaf_result)["reverse_discovered_shear_coefficients"] == ["1/3", "-1/2"]


def test_every_local_section_fits_training_and_holdout(sheaf_result):
    for direction in ("forward_negotiation", "reverse_negotiation"):
        for section in _main(sheaf_result)[direction]["sheaf"]["sections"]:
            assert section["training_exact"]
            assert section["holdout_exact"]


def test_adjacent_sections_agree_on_overlaps(sheaf_result):
    for direction in ("forward_negotiation", "reverse_negotiation"):
        sheaf = _main(sheaf_result)[direction]["sheaf"]
        assert sheaf["overlap_compatible"]
        assert [len(row["overlap_with_previous"]) for row in sheaf["sections"][1:]] == [2, 2]
        assert all(row["overlap_exact"] for row in sheaf["sections"])


def test_each_added_layer_preserves_the_previous_prefix_digest(sheaf_result):
    for direction in ("forward_negotiation", "reverse_negotiation"):
        sections = _main(sheaf_result)[direction]["sheaf"]["sections"]
        layers = sections[-1]["compiler"]["layers"]
        for index, layer in enumerate(layers):
            assert layer["prefix_digest_before"] == sections[index]["compiler"]["compiler_digest"]
            assert layer["prefix_digest_after"] == sections[index + 1]["compiler"]["compiler_digest"]


def test_all_events_are_covered(sheaf_result):
    for direction in ("forward_negotiation", "reverse_negotiation"):
        sheaf = _main(sheaf_result)[direction]["sheaf"]
        assert len(sheaf["covered_event_ids"]) == 20


def test_layer_order_is_noncommutative(sheaf_result):
    assert _main(sheaf_result)["ordered_layers_are_noncommutative"]


def test_unknown_event_goes_to_relational_escrow(sheaf_result):
    assert _main(sheaf_result)["out_of_cover_event_decision"] == "UNTRANSLATED_RELATIONAL_ESCROW"


def test_relation_sheaf_center_opens(sheaf_result):
    assert _main(sheaf_result)["relation_sheaf_center_state"] == "OPEN"
