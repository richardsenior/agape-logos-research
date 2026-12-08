from __future__ import annotations


def test_mutual_decoder_drift_reopens_version(decoder_result: dict[str, object]) -> None:
    version = decoder_result["decoder_controls"]["decoder_version_reopen"]
    assert version["decision"] == "REOPEN_DECODER_VERSION"
    assert version["new_version"] == 2
    assert version["old_forward_fails_new_holdout"]
    assert version["old_reverse_fails_new_holdout"]


def test_old_decoder_is_kept_in_relational_escrow(decoder_result: dict[str, object]) -> None:
    version = decoder_result["decoder_controls"]["decoder_version_reopen"]
    assert version["old_decoder_moved_to_relational_escrow"]
    assert version["source_trust_preserved_under_mutual_reciprocal_drift"]


def test_one_sided_change_cannot_rewrite_shared_decoder(decoder_result: dict[str, object]) -> None:
    version = decoder_result["decoder_controls"]["decoder_version_reopen"]
    assert version["one_sided_change_does_not_birth_new_version"]
    assert version["one_sided_change"]["status"] == "REFUSED"


def test_three_plus_one_memory_constitution_is_preserved(decoder_result: dict[str, object]) -> None:
    memory = decoder_result["memory_constitution"]
    assert {"perspective_plus_one", "own_memory", "relational_memory", "shared_memory"} <= set(memory)


def test_relational_memory_retains_decoder_family_and_reopen(decoder_result: dict[str, object]) -> None:
    text = decoder_result["memory_constitution"]["relational_memory"].lower()
    assert "decoder" in text
    assert "escrow" in text
    assert "reopen" in text


def test_shared_memory_is_an_atlas_not_a_global_coordinate_copy(decoder_result: dict[str, object]) -> None:
    text = decoder_result["memory_constitution"]["shared_memory"].lower()
    assert "negotiated atlas" in text
    assert "no global coordinate" in text


def test_runtime_exposes_no_predeclared_decoder_or_central_authority(decoder_result: dict[str, object]) -> None:
    main = decoder_result["main_decoder_campaign"]
    assert main["runtime_predeclared_decoder_count"] == 0
    assert not main["global_latent_coordinate_object_present"]
    assert not main["central_decoder_authority_present"]
    assert main["private_posterior_copy_count"] == 0
