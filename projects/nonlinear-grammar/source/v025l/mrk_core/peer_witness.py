from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Mapping, Sequence

from .exact_geometry import Point, Row, StripConstraint, digest, dot, fraction_text, q
from .peer_atlas import LocalChartSpec, PeerAtlas


@dataclass(frozen=True)
class DirectReturn:
    center_id: str
    epoch: int
    local_point: Point
    measurement_radius: Fraction
    return_id: str

    @staticmethod
    def create(center_id: str, epoch: int, local_point: Point, measurement_radius: Fraction) -> "DirectReturn":
        payload = {
            "center_id": center_id,
            "epoch": epoch,
            "local_point": [fraction_text(v) for v in local_point],
            "measurement_radius": fraction_text(measurement_radius),
        }
        return DirectReturn(center_id, epoch, local_point, measurement_radius, f"return-{digest(payload)[:20]}")

    def interval(self, row: Row) -> tuple[Fraction, Fraction]:
        center = dot(row, self.local_point)
        # L1 operator bound is exact for a coordinate-wise bounded box.
        spread = (abs(row[0]) + abs(row[1])) * self.measurement_radius
        return center - spread, center + spread

    def to_dict(self) -> dict[str, object]:
        return {
            "center_id": self.center_id,
            "epoch": self.epoch,
            "local_point": [fraction_text(v) for v in self.local_point],
            "measurement_radius": fraction_text(self.measurement_radius),
            "return_id": self.return_id,
        }


@dataclass(frozen=True)
class PeerWitness:
    root_witness_id: str
    current_witness_id: str
    origin_center: str
    issuer_center: str
    origin_port: str
    direction: str
    source_epoch: int
    target_epoch: int
    model_version: int
    relation_version: int
    current_constraint: StripConstraint
    root_constraint_payload: Mapping[str, object]
    relay_chain: tuple[str, ...]
    decoder_link_ids: tuple[str, ...]
    hop_digests: tuple[str, ...]
    physical_probe_id: str
    paid: bool
    measurement_valid: bool
    witness_digest: str

    @staticmethod
    def issue(
        *,
        source_spec: LocalChartSpec,
        source_return: DirectReturn,
        port_name: str,
        target_epoch: int,
        physical_probe_id: str,
        model_version: int,
        relation_version: int,
        paid: bool = True,
        measurement_valid: bool = True,
        interval_offset: Fraction = Fraction(0),
    ) -> "PeerWitness":
        if port_name not in source_spec.ports:
            raise KeyError(port_name)
        if target_epoch <= source_return.epoch:
            raise ValueError("target epoch must be later than source return")
        row = source_spec.ports[port_name]
        steps = target_epoch - source_return.epoch
        predicted_point = (
            source_return.local_point[0] + steps * source_spec.local_velocity[0],
            source_return.local_point[1] + steps * source_spec.local_velocity[1],
        )
        center = dot(row, predicted_point) + interval_offset
        sensor_spread = (abs(row[0]) + abs(row[1])) * source_spec.sensor_radius
        model_spread = steps * (abs(row[0]) + abs(row[1])) * source_spec.model_radius
        radius = sensor_spread + model_spread
        constraint = StripConstraint.create(
            source_spec.center_id,
            row,
            center - radius,
            center + radius,
            label=f"{source_spec.center_id}:{port_name}:{source_return.epoch}->{target_epoch}",
        )
        root_payload = {
            "origin_center": source_spec.center_id,
            "origin_port": port_name,
            "direction": source_spec.port_directions[port_name],
            "source_epoch": source_return.epoch,
            "target_epoch": target_epoch,
            "model_version": model_version,
            "relation_version": relation_version,
            "constraint": constraint.to_dict(),
            "physical_probe_id": physical_probe_id,
            "paid": paid,
            "measurement_valid": measurement_valid,
            "source_return_id": source_return.return_id,
        }
        root_digest = digest(root_payload)
        root_witness_id = f"root-{source_spec.center_id}-{source_return.epoch:04d}-{port_name}-{root_digest[:14]}"
        hop_payload = {
            "root_witness_id": root_witness_id,
            "issuer_center": source_spec.center_id,
            "relay_chain": [source_spec.center_id],
            "constraint": constraint.to_dict(),
            "previous_digest": root_digest,
        }
        hop_digest = digest(hop_payload)
        current_id = f"peer-{hop_digest[:20]}"
        witness = PeerWitness(
            root_witness_id=root_witness_id,
            current_witness_id=current_id,
            origin_center=source_spec.center_id,
            issuer_center=source_spec.center_id,
            origin_port=port_name,
            direction=source_spec.port_directions[port_name],
            source_epoch=source_return.epoch,
            target_epoch=target_epoch,
            model_version=model_version,
            relation_version=relation_version,
            current_constraint=constraint,
            root_constraint_payload=root_payload,
            relay_chain=(source_spec.center_id,),
            decoder_link_ids=tuple(),
            hop_digests=(hop_digest,),
            physical_probe_id=physical_probe_id,
            paid=paid,
            measurement_valid=measurement_valid,
            witness_digest="",
        )
        return replace(witness, witness_digest=digest(witness.canonical_payload()))

    def canonical_payload(self) -> dict[str, object]:
        return {
            "root_witness_id": self.root_witness_id,
            "current_witness_id": self.current_witness_id,
            "origin_center": self.origin_center,
            "issuer_center": self.issuer_center,
            "origin_port": self.origin_port,
            "direction": self.direction,
            "source_epoch": self.source_epoch,
            "target_epoch": self.target_epoch,
            "model_version": self.model_version,
            "relation_version": self.relation_version,
            "current_constraint": self.current_constraint.to_dict(),
            "root_constraint_payload": dict(self.root_constraint_payload),
            "relay_chain": list(self.relay_chain),
            "decoder_link_ids": list(self.decoder_link_ids),
            "hop_digests": list(self.hop_digests),
            "physical_probe_id": self.physical_probe_id,
            "paid": self.paid,
            "measurement_valid": self.measurement_valid,
        }

    def recompute_digest(self) -> str:
        return digest(self.canonical_payload())

    def relay(self, atlas: PeerAtlas, next_center: str) -> "PeerWitness":
        current = self.relay_chain[-1]
        if next_center in self.relay_chain:
            raise ValueError("RELAY_LOOP_REFUSED")
        affine = atlas.direct_map(current, next_center)
        link_id = atlas.direct_link_id(current, next_center)
        transported = self.current_constraint.transport(affine)
        new_chain = self.relay_chain + (next_center,)
        new_links = self.decoder_link_ids + (link_id,)
        previous = self.hop_digests[-1]
        hop_payload = {
            "root_witness_id": self.root_witness_id,
            "issuer_center": current,
            "next_center": next_center,
            "relay_chain": list(new_chain),
            "decoder_link_ids": list(new_links),
            "constraint": transported.to_dict(),
            "previous_digest": previous,
        }
        hop_digest = digest(hop_payload)
        current_id = f"peer-{hop_digest[:20]}"
        relayed = PeerWitness(
            root_witness_id=self.root_witness_id,
            current_witness_id=current_id,
            origin_center=self.origin_center,
            issuer_center=current,
            origin_port=self.origin_port,
            direction=self.direction,
            source_epoch=self.source_epoch,
            target_epoch=self.target_epoch,
            model_version=self.model_version,
            relation_version=self.relation_version,
            current_constraint=transported,
            root_constraint_payload=self.root_constraint_payload,
            relay_chain=new_chain,
            decoder_link_ids=new_links,
            hop_digests=self.hop_digests + (hop_digest,),
            physical_probe_id=self.physical_probe_id,
            paid=self.paid,
            measurement_valid=self.measurement_valid,
            witness_digest="",
        )
        return replace(relayed, witness_digest=digest(relayed.canonical_payload()))

    def verify(self, atlas: PeerAtlas, receiver_center: str, seen_root_ids: set[str]) -> tuple[bool, str]:
        if self.root_witness_id in seen_root_ids:
            return False, "DUPLICATE_ROOT_WITNESS"
        root_digest = digest(dict(self.root_constraint_payload))
        expected_root = f"root-{self.origin_center}-{self.source_epoch:04d}-{self.origin_port}-{root_digest[:14]}"
        if self.root_witness_id != expected_root:
            return False, "ROOT_PROVENANCE_DIGEST_MISMATCH"
        root_fields = {
            "origin_center": self.origin_center,
            "origin_port": self.origin_port,
            "direction": self.direction,
            "source_epoch": self.source_epoch,
            "target_epoch": self.target_epoch,
            "model_version": self.model_version,
            "relation_version": self.relation_version,
            "physical_probe_id": self.physical_probe_id,
            "paid": self.paid,
            "measurement_valid": self.measurement_valid,
        }
        if any(self.root_constraint_payload.get(key) != value for key, value in root_fields.items()):
            return False, "ROOT_TOP_LEVEL_FIELD_MISMATCH"
        if self.recompute_digest() != self.witness_digest:
            return False, "WITNESS_DIGEST_MISMATCH"
        if not self.hop_digests or self.current_witness_id != f"peer-{self.hop_digests[-1][:20]}":
            return False, "CURRENT_HOP_ID_MISMATCH"
        if not self.measurement_valid:
            return False, "MEASUREMENT_CONTRACT_INVALID"
        if not self.paid:
            return False, "UNPAID_PHYSICAL_PROBE"
        if self.target_epoch <= self.source_epoch:
            return False, "NONFUTURE_TARGET_EPOCH"
        if not self.relay_chain or self.relay_chain[0] != self.origin_center:
            return False, "ORIGIN_RELAY_MISMATCH"
        if self.relay_chain[-1] != receiver_center:
            return False, "RECEIVER_RELAY_MISMATCH"
        if len(set(self.relay_chain)) != len(self.relay_chain):
            return False, "RELAY_LOOP_REFUSED"
        if not atlas.verify_path(self.relay_chain, self.decoder_link_ids):
            return False, "DECODER_PATH_OR_DIGEST_MISMATCH"
        try:
            root_constraint = self.root_constraint_payload["constraint"]
            root = StripConstraint.create(
                self.origin_center,
                root_constraint["row"],
                root_constraint["lower"],
                root_constraint["upper"],
                label="root-rebuild",
            )
            composed = root.transport(atlas.compose_path(self.relay_chain))
        except Exception:
            return False, "ROOT_CONSTRAINT_OR_DECODER_INVALID"
        if (
            composed.chart != self.current_constraint.chart
            or composed.row != self.current_constraint.row
            or composed.lower != self.current_constraint.lower
            or composed.upper != self.current_constraint.upper
        ):
            return False, "COMPOSED_CONSTRAINT_MISMATCH"
        return True, "VERIFIED_PEER_WITNESS"

    def public_dict(self) -> dict[str, object]:
        return {**self.canonical_payload(), "witness_digest": self.witness_digest}


def mature_witness_against_return(witness: PeerWitness, direct_return: DirectReturn) -> tuple[bool, dict[str, object]]:
    if direct_return.center_id != witness.current_constraint.chart:
        raise ValueError("return chart mismatch")
    if direct_return.epoch != witness.target_epoch:
        raise ValueError("return epoch mismatch")
    observed_lower, observed_upper = direct_return.interval(witness.current_constraint.row)
    overlap = witness.current_constraint.overlaps_interval(observed_lower, observed_upper)
    gap = Fraction(0)
    if witness.current_constraint.upper < observed_lower:
        gap = observed_lower - witness.current_constraint.upper
    elif observed_upper < witness.current_constraint.lower:
        gap = witness.current_constraint.lower - observed_upper
    return overlap, {
        "witness_lower": fraction_text(witness.current_constraint.lower),
        "witness_upper": fraction_text(witness.current_constraint.upper),
        "observed_lower": fraction_text(observed_lower),
        "observed_upper": fraction_text(observed_upper),
        "gap": fraction_text(gap),
        "overlap": overlap,
    }


def public_witness_has_no_private_memory(witness: PeerWitness) -> bool:
    forbidden = {
        "private_prior",
        "private_posterior",
        "private_polygon",
        "private_residual",
        "trust_ledger",
        "energy_state",
        "hypothesis_catalog",
        "global_catalog",
    }
    return forbidden.isdisjoint(witness.public_dict())
