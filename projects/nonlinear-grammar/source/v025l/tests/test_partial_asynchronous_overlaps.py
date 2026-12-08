from __future__ import annotations

from mrk_core.operad_experiment import build_operad_world, simulate_async_seal_trace


def test_no_shared_local_epoch_is_required(operad_result):
    main = operad_result["main_operad_campaign"]
    assert main["equal_local_epoch_pair_count"] == 0
    assert main["relation_compiler_sheaf_state"] == "OPEN"


def test_pairwise_overlaps_exist_without_global_intersection(operad_result):
    main = operad_result["main_operad_campaign"]
    assert main["pairwise_overlap_sizes"] == [2, 2, 2]
    assert main["global_patch_intersection_size"] == 0


def test_trace_contains_provisional_then_delayed_overlap_seal(operad_result):
    trace = operad_result["main_operad_campaign"]["asynchronous_seal_trace"]
    statuses = [row["status"] for row in trace["transitions"]]
    assert "PROVISIONAL_GRAMMAR_BORN" in statuses
    assert "WAIT_ASYNCHRONOUS_OVERLAP_WITNESS" in statuses
    assert statuses.count("RECIPROCAL_LOCAL_SECTION_SEALED") == 4


def test_missing_last_overlap_does_not_force_global_extrapolation(operad_config):
    section = operad_config["layer_grammar_operad"]
    world = build_operad_world(section, schedule_variant="missing_last_overlap")
    trace = simulate_async_seal_trace(world)
    assert trace["status"] == "PROVISIONAL"
    assert trace["sealed_patch_count"] == 3
    assert trace["transitions"][-1]["status"] == "PROVISIONAL_UNSEALED_MISSING_OVERLAP"


def test_arrival_reordering_changes_only_birth_history(operad_result):
    control = operad_result["operad_controls"]["reordered_arrival"]
    assert control["same_final_grammar"]
    assert control["different_birth_tick"]


def test_synchronous_only_control_has_zero_pairs(operad_result):
    control = operad_result["operad_controls"]["synchronous_only"]
    assert control["equal_local_epoch_pair_count"] == 0
    assert control["decision"] == "REFUSED_NO_SYNCHRONOUS_EVENT_PAIRS"


def test_corrupted_overlap_is_refused(operad_result):
    control = operad_result["operad_controls"]["overlap_corruption"]
    assert control["status"] == "REFUSED"


def test_corrupted_holdout_is_refused(operad_result):
    control = operad_result["operad_controls"]["holdout_corruption"]
    assert control["status"] == "REFUSED"


def test_stale_prefix_proposal_is_reopened_not_silently_sealed(operad_result):
    control = operad_result["operad_controls"]["stale_prefix"]
    assert control["proposal_prefix_digest"] != control["current_prefix_digest_after_drift"]
    assert control["decision"] == "REOPEN_STALE_PREFIX_VERSION"


def test_async_trace_finishes_after_delayed_overlap(operad_result):
    trace = operad_result["main_operad_campaign"]["asynchronous_seal_trace"]
    assert trace["status"] == "CERTIFIED"
    assert trace["final_tick"] == 82
