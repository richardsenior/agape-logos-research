from __future__ import annotations

import inspect

from mrk_core import decoder_negotiation


def test_directional_solver_has_no_audit_truth_argument() -> None:
    signature = inspect.signature(decoder_negotiation.fit_directional_decoder)
    assert set(signature.parameters) == {"events", "source_center", "target_center"}


def test_reciprocal_negotiator_has_no_predeclared_map_argument() -> None:
    signature = inspect.signature(decoder_negotiation.negotiate_reciprocal_link)
    assert "affine_map" not in signature.parameters
    assert "true_map" not in signature.parameters
    assert set(signature.parameters) == {
        "left", "right", "forward_training", "reverse_training", "forward_holdout", "reverse_holdout"
    }


def test_training_and_holdout_roots_are_disjoint(decoder_result: dict[str, object]) -> None:
    for bundle in decoder_result["main_decoder_campaign"]["event_bundles"].values():
        training = {
            event["event_id"]
            for key in ("forward_training", "reverse_training")
            for event in bundle[key]
        }
        holdout = {
            event["event_id"]
            for key in ("forward_holdout", "reverse_holdout")
            for event in bundle[key]
        }
        assert training.isdisjoint(holdout)


def test_public_calibration_event_contains_no_private_memory(decoder_result: dict[str, object]) -> None:
    schema = set(decoder_result["main_decoder_campaign"]["event_public_schema"])
    assert "private_posterior" not in schema
    assert "private_residual" not in schema
    assert "global_coordinate" not in schema
