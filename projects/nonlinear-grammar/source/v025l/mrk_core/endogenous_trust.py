from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from typing import Iterable, Mapping, Sequence

from .exact_geometry import ConvexPolygon, StripConstraint, digest, fraction_text
from .peer_witness import PeerWitness


TRUST_ORDER = {
    "QUARANTINED": -2,
    "SUSPENDED": -1,
    "UNKNOWN": 0,
    "PROVISIONAL": 1,
    "CERTIFIED": 2,
}


@dataclass(frozen=True)
class EvidenceEvent:
    receiver_center: str
    origin_center: str
    root_witness_id: str
    physical_probe_id: str
    direction: str
    target_epoch: int
    outcome: str
    novel_area_drop: Fraction
    relay_chain: tuple[str, ...]
    detail: str

    def to_dict(self) -> dict[str, object]:
        return {
            "receiver_center": self.receiver_center,
            "origin_center": self.origin_center,
            "root_witness_id": self.root_witness_id,
            "physical_probe_id": self.physical_probe_id,
            "direction": self.direction,
            "target_epoch": self.target_epoch,
            "outcome": self.outcome,
            "novel_area_drop": fraction_text(self.novel_area_drop),
            "relay_chain": list(self.relay_chain),
            "detail": self.detail,
        }


@dataclass
class TrustLedger:
    receiver_center: str
    origin_center: str
    events: list[EvidenceEvent] = field(default_factory=list)
    integrity_breaches: int = 0
    hard_quarantine_reason: str | None = None

    def record(self, event: EvidenceEvent) -> None:
        self.events.append(event)

    def record_integrity_breach(self, reason: str) -> None:
        self.integrity_breaches += 1
        self.hard_quarantine_reason = reason

    @property
    def confirmations(self) -> list[EvidenceEvent]:
        return [event for event in self.events if event.outcome == "CONFIRMED"]

    @property
    def contradictions(self) -> list[EvidenceEvent]:
        return [event for event in self.events if event.outcome == "SOURCE_CONTRADICTION"]

    @property
    def drift_excused(self) -> list[EvidenceEvent]:
        return [event for event in self.events if event.outcome == "RELATION_DRIFT_EXCUSED"]

    @property
    def directions_confirmed(self) -> set[str]:
        return {event.direction for event in self.confirmations}

    @property
    def independent_probe_ids(self) -> set[str]:
        return {event.physical_probe_id for event in self.confirmations}

    @property
    def novel_confirmation_count(self) -> int:
        return sum(1 for event in self.confirmations if event.novel_area_drop > 0)

    @property
    def tier(self) -> str:
        if self.hard_quarantine_reason is not None or self.integrity_breaches > 0:
            return "QUARANTINED"
        if self.contradictions:
            return "SUSPENDED"
        if (
            {"q", "p"}.issubset(self.directions_confirmed)
            and len(self.independent_probe_ids) >= 2
            and self.novel_confirmation_count >= 1
        ):
            return "CERTIFIED"
        if self.confirmations:
            return "PROVISIONAL"
        return "UNKNOWN"

    def accepted_for_active_memory(self) -> bool:
        return self.tier == "CERTIFIED"

    def accepted_for_soft_seal(self) -> bool:
        return self.tier in {"PROVISIONAL", "CERTIFIED"}

    def to_dict(self) -> dict[str, object]:
        return {
            "receiver_center": self.receiver_center,
            "origin_center": self.origin_center,
            "tier": self.tier,
            "integrity_breaches": self.integrity_breaches,
            "hard_quarantine_reason": self.hard_quarantine_reason,
            "confirmation_count": len(self.confirmations),
            "contradiction_count": len(self.contradictions),
            "drift_excused_count": len(self.drift_excused),
            "directions_confirmed": sorted(self.directions_confirmed),
            "independent_probe_count": len(self.independent_probe_ids),
            "novel_confirmation_count": self.novel_confirmation_count,
            "events": [event.to_dict() for event in self.events],
        }


@dataclass(frozen=True)
class DriftReport:
    center_id: str
    epoch: int
    direction: str
    innovation_lower_bound: Fraction
    model_envelope: Fraction
    report_id: str

    @staticmethod
    def create(
        center_id: str,
        epoch: int,
        direction: str,
        innovation_lower_bound: Fraction,
        model_envelope: Fraction,
    ) -> "DriftReport":
        payload = {
            "center_id": center_id,
            "epoch": epoch,
            "direction": direction,
            "innovation_lower_bound": fraction_text(innovation_lower_bound),
            "model_envelope": fraction_text(model_envelope),
        }
        return DriftReport(
            center_id,
            epoch,
            direction,
            innovation_lower_bound,
            model_envelope,
            f"drift-{digest(payload)[:18]}",
        )

    @property
    def exceeds_envelope(self) -> bool:
        return self.innovation_lower_bound > self.model_envelope

    def to_dict(self) -> dict[str, object]:
        return {
            "center_id": self.center_id,
            "epoch": self.epoch,
            "direction": self.direction,
            "innovation_lower_bound": fraction_text(self.innovation_lower_bound),
            "model_envelope": fraction_text(self.model_envelope),
            "exceeds_envelope": self.exceeds_envelope,
            "report_id": self.report_id,
        }


@dataclass(frozen=True)
class DriftCertificate:
    epoch: int
    reports: tuple[DriftReport, ...]
    orientation_complete: bool
    independent_centers: bool
    accepted: bool
    certificate_id: str

    @staticmethod
    def build(epoch: int, reports: Sequence[DriftReport]) -> "DriftCertificate":
        relevant = tuple(report for report in reports if report.epoch == epoch and report.exceeds_envelope)
        directions = {report.direction for report in relevant}
        centers = {report.center_id for report in relevant}
        orientation_complete = {"q", "p"}.issubset(directions)
        independent = len(centers) >= 2
        accepted = orientation_complete and independent
        payload = {
            "epoch": epoch,
            "report_ids": sorted(report.report_id for report in relevant),
            "orientation_complete": orientation_complete,
            "independent_centers": independent,
            "accepted": accepted,
        }
        return DriftCertificate(
            epoch,
            relevant,
            orientation_complete,
            independent,
            accepted,
            f"drift-cert-{digest(payload)[:18]}",
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "epoch": self.epoch,
            "reports": [report.to_dict() for report in self.reports],
            "orientation_complete": self.orientation_complete,
            "independent_centers": self.independent_centers,
            "accepted": self.accepted,
            "certificate_id": self.certificate_id,
        }


@dataclass
class ConstraintMemory:
    """Reversible local memory: active/soft constraints are never destructive."""

    chart: str
    base_polygon: ConvexPolygon
    active_constraints: dict[str, StripConstraint] = field(default_factory=dict)
    soft_constraints: dict[str, StripConstraint] = field(default_factory=dict)
    escrow_constraints: dict[str, StripConstraint] = field(default_factory=dict)
    quarantined_constraints: dict[str, StripConstraint] = field(default_factory=dict)

    def rebuild(self, include_soft: bool = True) -> ConvexPolygon:
        polygon = self.base_polygon
        for constraint_id in sorted(self.active_constraints):
            polygon = self.active_constraints[constraint_id].apply(polygon)
        if include_soft:
            for constraint_id in sorted(self.soft_constraints):
                polygon = self.soft_constraints[constraint_id].apply(polygon)
        return polygon

    @property
    def current_polygon(self) -> ConvexPolygon:
        return self.rebuild(include_soft=True)

    @property
    def certified_polygon(self) -> ConvexPolygon:
        return self.rebuild(include_soft=False)

    def potential_area_drop(self, constraint: StripConstraint) -> Fraction:
        before = self.current_polygon.area
        after = constraint.apply(self.current_polygon).area
        return before - after

    def receive(self, witness: PeerWitness, ledger: TrustLedger) -> dict[str, object]:
        constraint = witness.current_constraint
        if constraint.chart != self.chart:
            raise ValueError("memory chart mismatch")
        area_before = self.current_polygon.area
        potential = self.potential_area_drop(constraint)
        if ledger.tier == "CERTIFIED":
            self.active_constraints[witness.root_witness_id] = constraint
            status = "ACTIVE_CERTIFIED_CONSTRAINT"
        elif ledger.tier == "PROVISIONAL":
            self.soft_constraints[witness.root_witness_id] = constraint
            status = "SOFT_SEAL_PROVISIONAL_CONSTRAINT"
        else:
            self.escrow_constraints[witness.root_witness_id] = constraint
            status = "ESCROW_UNTRUSTED_CONSTRAINT"
        area_after = self.current_polygon.area
        return {
            "status": status,
            "area_before": fraction_text(area_before),
            "area_after": fraction_text(area_after),
            "potential_area_drop": fraction_text(potential),
        }

    def promote_origin(self, origin: str, witnesses: Mapping[str, PeerWitness], ledger: TrustLedger) -> list[str]:
        if ledger.tier != "CERTIFIED":
            return []
        promoted: list[str] = []
        for store in (self.escrow_constraints, self.soft_constraints):
            for root_id in list(store):
                witness = witnesses.get(root_id)
                if witness is not None and witness.origin_center == origin:
                    self.active_constraints[root_id] = store.pop(root_id)
                    promoted.append(root_id)
        return promoted

    def reopen_origin(self, origin: str, witnesses: Mapping[str, PeerWitness], quarantine: bool = True) -> dict[str, object]:
        area_before = self.current_polygon.area
        removed: list[str] = []
        for store in (self.active_constraints, self.soft_constraints, self.escrow_constraints):
            for root_id in list(store):
                witness = witnesses.get(root_id)
                if witness is not None and witness.origin_center == origin:
                    constraint = store.pop(root_id)
                    if quarantine:
                        self.quarantined_constraints[root_id] = constraint
                    removed.append(root_id)
        area_after = self.current_polygon.area
        return {
            "status": "REOPEN_SOURCE_CONTRADICTION" if quarantine else "REOPEN_RELATION_DRIFT",
            "removed_root_ids": removed,
            "area_before": fraction_text(area_before),
            "area_after": fraction_text(area_after),
            "exact_rebuild": self.current_polygon == self.rebuild(include_soft=True),
        }

    def relation_drift_reopen(self) -> dict[str, object]:
        area_before = self.current_polygon.area
        # Model version changed: all non-base constraints become relational history,
        # not evidence against their sources.
        moved = list(self.active_constraints) + list(self.soft_constraints) + list(self.escrow_constraints)
        self.active_constraints.clear()
        self.soft_constraints.clear()
        self.escrow_constraints.clear()
        area_after = self.current_polygon.area
        return {
            "status": "REOPEN_RELATION_MODEL_VERSION",
            "moved_to_historical_escrow": moved,
            "area_before": fraction_text(area_before),
            "area_after": fraction_text(area_after),
        }

    def to_dict(self) -> dict[str, object]:
        return {
            "chart": self.chart,
            "base_area": fraction_text(self.base_polygon.area),
            "current_area": fraction_text(self.current_polygon.area),
            "certified_area": fraction_text(self.certified_polygon.area),
            "active_root_ids": sorted(self.active_constraints),
            "soft_root_ids": sorted(self.soft_constraints),
            "escrow_root_ids": sorted(self.escrow_constraints),
            "quarantined_root_ids": sorted(self.quarantined_constraints),
            "current_polygon": self.current_polygon.to_dict(),
        }


def classify_matured_witness(
    *,
    receiver_center: str,
    witness: PeerWitness,
    overlap: bool,
    novelty_area_drop: Fraction,
    drift_certificate: DriftCertificate | None,
    detail: str,
) -> EvidenceEvent:
    if overlap:
        outcome = "CONFIRMED"
    elif drift_certificate is not None and drift_certificate.accepted and drift_certificate.epoch == witness.target_epoch:
        outcome = "RELATION_DRIFT_EXCUSED"
    else:
        outcome = "SOURCE_CONTRADICTION"
    return EvidenceEvent(
        receiver_center=receiver_center,
        origin_center=witness.origin_center,
        root_witness_id=witness.root_witness_id,
        physical_probe_id=witness.physical_probe_id,
        direction=witness.direction,
        target_epoch=witness.target_epoch,
        outcome=outcome,
        novel_area_drop=novelty_area_drop,
        relay_chain=witness.relay_chain,
        detail=detail,
    )


def trust_matrix(ledgers: Iterable[TrustLedger]) -> dict[str, dict[str, str]]:
    result: dict[str, dict[str, str]] = {}
    for ledger in ledgers:
        result.setdefault(ledger.receiver_center, {})[ledger.origin_center] = ledger.tier
    return result
