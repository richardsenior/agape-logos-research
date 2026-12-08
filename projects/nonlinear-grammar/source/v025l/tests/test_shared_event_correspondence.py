from __future__ import annotations

from mrk_core.layered_sheaf import enumerate_structural_correspondences, maximal_local_patch_chain
from mrk_core.sheaf_experiment import build_streams


def test_local_event_ids_are_disjoint(sheaf_result):
    main = sheaf_result["main_sheaf_campaign"]
    assert main["source_target_local_id_intersection"] == []
    assert main["runtime_shared_event_id_count"] == 0


def test_structural_graph_has_two_candidate_correspondences(sheaf_config):
    source, target, _, _ = build_streams(sheaf_config["shared_event_sheaf"])
    candidates = enumerate_structural_correspondences(source, target)
    assert len(candidates) == 2


def test_local_patch_cover_is_discovered_from_graph(sheaf_config):
    source, _, _, _ = build_streams(sheaf_config["shared_event_sheaf"])
    patches = maximal_local_patch_chain(source, minimum_patch_size=6)
    assert len(patches) == 3
    assert [len(row) for row in patches] == [8, 8, 8]
    assert [len(set(a) & set(b)) for a, b in zip(patches, patches[1:])] == [2, 2]


def test_forward_compiler_selects_one_correspondence(sheaf_result):
    forward = sheaf_result["main_sheaf_campaign"]["forward_negotiation"]
    assert forward["structural_candidate_count"] == 2
    assert forward["compiler_valid_candidate_count"] == 1
    assert forward["status"] == "CERTIFIED"


def test_reverse_compiler_independently_selects_one_correspondence(sheaf_result):
    reverse = sheaf_result["main_sheaf_campaign"]["reverse_negotiation"]
    assert reverse["structural_candidate_count"] == 2
    assert reverse["compiler_valid_candidate_count"] == 1
    assert reverse["status"] == "CERTIFIED"


def test_forward_and_reverse_correspondences_are_inverses(sheaf_result):
    main = sheaf_result["main_sheaf_campaign"]
    assert main["reciprocal_correspondence_exact"]


def test_external_auditor_confirms_hidden_matching(sheaf_result):
    main = sheaf_result["main_sheaf_campaign"]
    assert main["audit_only_forward_truth_match"]
    assert main["audit_only_reverse_truth_match"]


def test_eventwise_roundtrip_is_exact(sheaf_result):
    assert sheaf_result["main_sheaf_campaign"]["eventwise_sheaf_roundtrip_exact"]


def test_symmetric_event_grammar_does_not_invent_identity(sheaf_result):
    control = sheaf_result["sheaf_controls"]["ambiguous_structural_correspondence"]
    assert control["structural_candidate_count"] == 2
    assert control["compiler_valid_candidate_count"] == 2
    assert control["refusal_reason"] == "AMBIGUOUS_CORRESPONDENCE"


def test_missing_event_refuses_total_correspondence(sheaf_result):
    control = sheaf_result["sheaf_controls"]["missing_event_total_correspondence"]
    assert control["structural_candidate_count"] == 0
    assert control["refusal_reason"] == "NO_TOTAL_CORRESPONDENCE"


def test_no_predeclared_correspondence_or_patch_labels(sheaf_result):
    main = sheaf_result["main_sheaf_campaign"]
    assert main["runtime_predeclared_correspondence_count"] == 0
    assert main["runtime_predeclared_patch_label_count"] == 0
