from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

import pytest

from mrk_core.peer_atlas import LocalChartSpec, PeerAtlas
from mrk_core.peer_witness import DirectReturn, PeerWitness, mature_witness_against_return, public_witness_has_no_private_memory


def _setup(config: dict[str, object]):
    p2p = config["peer_to_peer"]
    specs = {raw["center_id"]: LocalChartSpec.from_config(raw) for raw in p2p["local_charts"]}
    atlas = PeerAtlas.from_config(p2p["peer_links"])
    return specs, atlas


def _root(config: dict[str, object]) -> tuple[PeerWitness, dict[str, LocalChartSpec], PeerAtlas]:
    specs, atlas = _setup(config)
    direct = DirectReturn.create("CENTER_A", 0, (Fraction(0), Fraction(0)), specs["CENTER_A"].sensor_radius)
    root = PeerWitness.issue(
        source_spec=specs["CENTER_A"],
        source_return=direct,
        port_name="q",
        target_epoch=1,
        physical_probe_id="probe-unit-q",
        model_version=1,
        relation_version=1,
    )
    return root, specs, atlas


def test_issue_requires_future_target(config: dict[str, object]) -> None:
    specs, _ = _setup(config)
    direct = DirectReturn.create("CENTER_A", 0, (Fraction(0), Fraction(0)), specs["CENTER_A"].sensor_radius)
    with pytest.raises(ValueError, match="later"):
        PeerWitness.issue(
            source_spec=specs["CENTER_A"], source_return=direct, port_name="q",
            target_epoch=0, physical_probe_id="bad", model_version=1, relation_version=1,
        )


def test_relay_preserves_root_and_extends_provenance(config: dict[str, object]) -> None:
    root, _, atlas = _root(config)
    b = root.relay(atlas, "CENTER_B")
    c = b.relay(atlas, "CENTER_C")
    assert c.root_witness_id == root.root_witness_id
    assert c.current_witness_id != root.current_witness_id
    assert c.relay_chain == ("CENTER_A", "CENTER_B", "CENTER_C")
    assert len(c.decoder_link_ids) == 2
    assert len(c.hop_digests) == 3


def test_multihop_witness_verifies_exactly(config: dict[str, object]) -> None:
    root, _, atlas = _root(config)
    witness = root.relay(atlas, "CENTER_B").relay(atlas, "CENTER_C")
    assert witness.verify(atlas, "CENTER_C", set()) == (True, "VERIFIED_PEER_WITNESS")


def test_duplicate_root_is_refused(config: dict[str, object]) -> None:
    root, _, atlas = _root(config)
    witness = root.relay(atlas, "CENTER_B").relay(atlas, "CENTER_C")
    accepted, status = witness.verify(atlas, "CENTER_C", {witness.root_witness_id})
    assert not accepted
    assert status == "DUPLICATE_ROOT_WITNESS"


def test_tampered_public_interval_is_detected(config: dict[str, object]) -> None:
    root, _, atlas = _root(config)
    witness = root.relay(atlas, "CENTER_B").relay(atlas, "CENTER_C")
    tampered_constraint = replace(
        witness.current_constraint,
        lower=witness.current_constraint.lower + Fraction(1, 9),
    )
    tampered = replace(witness, current_constraint=tampered_constraint)
    accepted, status = tampered.verify(atlas, "CENTER_C", set())
    assert not accepted
    assert status == "WITNESS_DIGEST_MISMATCH"


def test_public_witness_contains_no_private_memory(config: dict[str, object]) -> None:
    root, _, atlas = _root(config)
    witness = root.relay(atlas, "CENTER_B").relay(atlas, "CENTER_C")
    assert public_witness_has_no_private_memory(witness)
    forbidden = {"private_prior", "private_posterior", "private_residual", "trust_ledger", "global_catalog"}
    assert forbidden.isdisjoint(witness.public_dict())


def test_prediction_matures_against_later_direct_return(config: dict[str, object]) -> None:
    root, specs, atlas = _root(config)
    witness = root.relay(atlas, "CENTER_B").relay(atlas, "CENTER_C")
    point = config["peer_to_peer"]["audit_world"]["local_initials"]["CENTER_C"]
    c0 = (Fraction(str(point[0])), Fraction(str(point[1])))
    velocity = specs["CENTER_C"].local_velocity
    c1 = (c0[0] + velocity[0], c0[1] + velocity[1])
    later = DirectReturn.create("CENTER_C", 1, c1, specs["CENTER_C"].sensor_radius)
    overlap, detail = mature_witness_against_return(witness, later)
    assert overlap
    assert detail["gap"] == "0"
