from __future__ import annotations

from fractions import Fraction

from mrk_core.endogenous_trust import DriftCertificate, DriftReport, EvidenceEvent, TrustLedger


def _event(direction: str, probe: str, outcome: str = "CONFIRMED", novelty: Fraction = Fraction(1, 8)) -> EvidenceEvent:
    return EvidenceEvent(
        receiver_center="R",
        origin_center="S",
        root_witness_id=f"root-{direction}-{probe}",
        physical_probe_id=probe,
        direction=direction,
        target_epoch=1,
        outcome=outcome,
        novel_area_drop=novelty,
        relay_chain=("S", "M", "R"),
        detail="unit",
    )


def test_new_origin_starts_unknown() -> None:
    assert TrustLedger("R", "S").tier == "UNKNOWN"


def test_one_confirmed_direction_is_only_provisional() -> None:
    ledger = TrustLedger("R", "S")
    ledger.record(_event("q", "probe-q"))
    assert ledger.tier == "PROVISIONAL"


def test_q_and_p_independent_returns_certify() -> None:
    ledger = TrustLedger("R", "S")
    ledger.record(_event("q", "probe-q"))
    ledger.record(_event("p", "probe-p"))
    assert ledger.tier == "CERTIFIED"


def test_message_repetition_in_one_direction_does_not_certify() -> None:
    ledger = TrustLedger("R", "S")
    for index in range(12):
        ledger.record(_event("q", f"probe-{index}"))
    assert ledger.tier == "PROVISIONAL"


def test_source_contradiction_suspends_even_previously_certified_origin() -> None:
    ledger = TrustLedger("R", "S")
    ledger.record(_event("q", "probe-q"))
    ledger.record(_event("p", "probe-p"))
    assert ledger.tier == "CERTIFIED"
    ledger.record(_event("q", "probe-bad", outcome="SOURCE_CONTRADICTION"))
    assert ledger.tier == "SUSPENDED"


def test_integrity_breach_quarantines_origin() -> None:
    ledger = TrustLedger("R", "S")
    ledger.record_integrity_breach("FORGED")
    assert ledger.tier == "QUARANTINED"


def test_trust_is_receiver_origin_scoped() -> None:
    first = TrustLedger("R1", "S")
    second = TrustLedger("R2", "S")
    first.record(_event("q", "probe-q"))
    first.record(_event("p", "probe-p"))
    assert first.tier == "CERTIFIED"
    assert second.tier == "UNKNOWN"


def test_drift_certificate_requires_independent_q_and_p() -> None:
    q_report = DriftReport.create("Q_CENTER", 5, "q", Fraction(1, 2), Fraction(1, 8))
    p_report = DriftReport.create("P_CENTER", 5, "p", Fraction(3, 8), Fraction(1, 8))
    accepted = DriftCertificate.build(5, (q_report, p_report))
    refused = DriftCertificate.build(5, (q_report,))
    assert accepted.accepted
    assert accepted.orientation_complete
    assert accepted.independent_centers
    assert not refused.accepted
