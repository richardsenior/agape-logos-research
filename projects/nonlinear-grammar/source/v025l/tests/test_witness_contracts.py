from __future__ import annotations


def test_shared_contract_contains_no_private_posterior_copy(multi_result: dict[str, object]) -> None:
    main = multi_result["main_campaign"]
    assert main["private_state_copy_count"] == 0
    assert main["centralized_raw_pool_counterfactual_copy_count"] > 0
    assert main["public_contract_contains_no_private_memory_fields"]


def test_all_public_witness_rows_use_privacy_safe_schema(multi_result: dict[str, object]) -> None:
    for row in multi_result["main_campaign"]["rows"]:
        for witness in row["witnesses"]:
            assert witness["public_schema_private_memory_free"]


def test_duplicate_witness_is_not_counted_twice(multi_result: dict[str, object]) -> None:
    control = multi_result["trust_and_integrity_controls"]["duplicate"]
    assert not control["accepted"]
    assert control["status"] == "DUPLICATE_WITNESS_ID"


def test_forged_digest_is_refused(multi_result: dict[str, object]) -> None:
    control = multi_result["trust_and_integrity_controls"]["forged_digest"]
    assert not control["accepted"]
    assert control["status"] == "WITNESS_DIGEST_MISMATCH"


def test_unauthorized_port_is_refused(multi_result: dict[str, object]) -> None:
    control = multi_result["trust_and_integrity_controls"]["unauthorized_port"]
    assert not control["accepted"]
    assert control["status"] == "UNAUTHORIZED_PORT_PROVENANCE"


def test_unpaid_source_is_refused(multi_result: dict[str, object]) -> None:
    control = multi_result["trust_and_integrity_controls"]["unpaid"]
    assert not control["accepted"]
    assert control["status"] == "UNPAID_PARTICIPATION"


def test_poisoned_empty_intersection_is_quarantined(multi_result: dict[str, object]) -> None:
    control = multi_result["trust_and_integrity_controls"]["poison_empty_intersection"]
    assert not control["accepted"]
    assert control["status"] == "QUARANTINED_EMPTY_INTERSECTION"
    assert control["posterior_size"] == 9


def test_witness_and_probe_ids_are_unique(multi_result: dict[str, object]) -> None:
    contract = multi_result["main_campaign"]["public_shared_contract"]
    witness_ids = [row["witness_id"] for row in contract["witnesses"]]
    probe_ids = [row["probe_id"] for row in contract["probe_receipts"]]
    assert len(witness_ids) == len(set(witness_ids))
    assert len(probe_ids) == len(set(probe_ids))
