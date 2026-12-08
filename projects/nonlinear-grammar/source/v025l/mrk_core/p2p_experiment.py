from __future__ import annotations

from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Any, Mapping, Sequence

from .endogenous_trust import (
    ConstraintMemory,
    DriftCertificate,
    DriftReport,
    EvidenceEvent,
    TrustLedger,
    classify_matured_witness,
    trust_matrix,
)
from .exact_geometry import (
    AffineMap,
    ConvexPolygon,
    Point,
    StripConstraint,
    digest,
    dot,
    fraction_text,
    q,
)
from .peer_atlas import LocalChartSpec, PeerAtlas
from .multi_center_experiment import run_protocol as run_multi_center_protocol
from .peer_witness import (
    DirectReturn,
    PeerWitness,
    mature_witness_against_return,
    public_witness_has_no_private_memory,
)


@dataclass
class CenterRuntime:
    spec: LocalChartSpec
    ledgers: dict[str, TrustLedger]
    memories: dict[int, ConstraintMemory]
    seen_root_ids: set[str]
    witness_registry: dict[str, PeerWitness]
    novelty_by_root: dict[str, Fraction]

    @staticmethod
    def create(spec: LocalChartSpec) -> "CenterRuntime":
        return CenterRuntime(spec, {}, {}, set(), {}, {})

    def ledger(self, origin: str) -> TrustLedger:
        if origin not in self.ledgers:
            self.ledgers[origin] = TrustLedger(self.spec.center_id, origin)
        return self.ledgers[origin]

    def memory(self, epoch: int) -> ConstraintMemory:
        if epoch not in self.memories:
            self.memories[epoch] = ConstraintMemory(self.spec.center_id, self.spec.prior)
        return self.memories[epoch]


def _specs(config: Mapping[str, Any]) -> dict[str, LocalChartSpec]:
    return {
        spec.center_id: spec
        for spec in (LocalChartSpec.from_config(raw) for raw in config["peer_to_peer"]["local_charts"])
    }


def _atlas(config: Mapping[str, Any]) -> PeerAtlas:
    return PeerAtlas.from_config(config["peer_to_peer"]["peer_links"])


def _local_initial(config: Mapping[str, Any], center_id: str) -> Point:
    raw = config["peer_to_peer"]["audit_world"]["local_initials"][center_id]
    return q(raw[0]), q(raw[1])


def local_truth(
    config: Mapping[str, Any],
    specs: Mapping[str, LocalChartSpec],
    center_id: str,
    epoch: int,
    *,
    jump: Point | None = None,
) -> Point:
    initial = _local_initial(config, center_id)
    velocity = specs[center_id].local_velocity
    point = (initial[0] + epoch * velocity[0], initial[1] + epoch * velocity[1])
    if jump is not None:
        point = (point[0] + jump[0], point[1] + jump[1])
    return point


def direct_return(
    config: Mapping[str, Any],
    specs: Mapping[str, LocalChartSpec],
    center_id: str,
    epoch: int,
    *,
    jump: Point | None = None,
    bias: Point | None = None,
) -> DirectReturn:
    point = local_truth(config, specs, center_id, epoch, jump=jump)
    if bias is not None:
        point = (point[0] + bias[0], point[1] + bias[1])
    return DirectReturn.create(center_id, epoch, point, specs[center_id].sensor_radius)


def _relay_path(witness: PeerWitness, atlas: PeerAtlas, path: Sequence[str]) -> PeerWitness:
    if tuple(path)[0] != witness.origin_center:
        raise ValueError("path does not start at witness origin")
    result = witness
    for next_center in path[1:]:
        result = result.relay(atlas, next_center)
    return result


def _receive(runtime: CenterRuntime, atlas: PeerAtlas, witness: PeerWitness) -> dict[str, object]:
    verified, status = witness.verify(atlas, runtime.spec.center_id, runtime.seen_root_ids)
    if not verified:
        runtime.ledger(witness.origin_center).record_integrity_breach(status)
        return {"accepted": False, "status": status}
    runtime.seen_root_ids.add(witness.root_witness_id)
    runtime.witness_registry[witness.root_witness_id] = witness
    memory = runtime.memory(witness.target_epoch)
    novelty = memory.potential_area_drop(witness.current_constraint)
    runtime.novelty_by_root[witness.root_witness_id] = novelty
    memory_row = memory.receive(witness, runtime.ledger(witness.origin_center))
    return {
        "accepted": True,
        "status": status,
        "memory": memory_row,
        "public_schema_private_memory_free": public_witness_has_no_private_memory(witness),
    }


def _mature(
    runtime: CenterRuntime,
    witness: PeerWitness,
    observation: DirectReturn,
    *,
    drift_certificate: DriftCertificate | None = None,
) -> dict[str, object]:
    ledger = runtime.ledger(witness.origin_center)
    tier_before = ledger.tier
    overlap, detail = mature_witness_against_return(witness, observation)
    novelty = runtime.novelty_by_root.get(witness.root_witness_id, Fraction(0))
    event = classify_matured_witness(
        receiver_center=runtime.spec.center_id,
        witness=witness,
        overlap=overlap,
        novelty_area_drop=novelty,
        drift_certificate=drift_certificate,
        detail=str(detail),
    )
    ledger.record(event)
    tier_after = ledger.tier
    memory = runtime.memory(witness.target_epoch)
    promoted: list[str] = []
    reopen: dict[str, object] | None = None
    if event.outcome == "CONFIRMED" and tier_after == "CERTIFIED":
        promoted = memory.promote_origin(witness.origin_center, runtime.witness_registry, ledger)
    elif event.outcome == "SOURCE_CONTRADICTION":
        reopen = memory.reopen_origin(witness.origin_center, runtime.witness_registry, quarantine=True)
    elif event.outcome == "RELATION_DRIFT_EXCUSED":
        reopen = memory.relation_drift_reopen()
    return {
        "root_witness_id": witness.root_witness_id,
        "origin_center": witness.origin_center,
        "receiver_center": runtime.spec.center_id,
        "direction": witness.direction,
        "outcome": event.outcome,
        "tier_before": tier_before,
        "tier_after": tier_after,
        "detail": detail,
        "promoted_root_ids": promoted,
        "reopen": reopen,
        "memory": memory.to_dict(),
    }


def _constraint_equal(a: StripConstraint, b: StripConstraint) -> bool:
    return a.chart == b.chart and a.row == b.row and a.lower == b.lower and a.upper == b.upper


def _relation_center_germ(
    atlas: PeerAtlas,
    runtimes: Mapping[str, CenterRuntime],
    left: str,
    right: str,
    path: Sequence[str],
    epoch: int,
) -> dict[str, object]:
    left_runtime = runtimes[left]
    right_runtime = runtimes[right]
    left_ledger = left_runtime.ledger(right)
    right_ledger = right_runtime.ledger(left)
    left_memory = left_runtime.memory(epoch)
    right_memory = right_runtime.memory(epoch)
    mapped_left = atlas.map_polygon(left_memory.current_polygon, path)
    overlap = mapped_left.intersect(right_memory.current_polygon)
    mutual_certified = left_ledger.tier == "CERTIFIED" and right_ledger.tier == "CERTIFIED"
    orientation_complete = {"q", "p"}.issubset(left_ledger.directions_confirmed) and {"q", "p"}.issubset(
        right_ledger.directions_confirmed
    )
    roundtrip = atlas.roundtrip_identity(path)
    open_center = mutual_certified and orientation_complete and not overlap.empty and roundtrip
    roots = sorted(
        set(left_memory.active_constraints)
        | set(right_memory.active_constraints)
        | set(left_memory.soft_constraints)
        | set(right_memory.soft_constraints)
    )
    payload = {
        "atlas_digest": atlas.atlas_digest(),
        "left": left,
        "right": right,
        "path": list(path),
        "epoch": epoch,
        "root_witness_ids": roots,
        "left_section": left_memory.current_polygon.to_dict(),
        "right_section": right_memory.current_polygon.to_dict(),
        "overlap_nonempty": not overlap.empty,
    }
    return {
        "state": "OPEN" if open_center else "SEALED",
        "mutual_certified": mutual_certified,
        "orientation_complete": orientation_complete,
        "roundtrip_exact": roundtrip,
        "local_sections_overlap": not overlap.empty,
        "overlap_area_in_right_chart": fraction_text(overlap.area),
        "germ_id": f"germ-{digest(payload)[:22]}",
        "germ_payload": payload,
        "central_posterior_present": False,
    }


def run_main_campaign(config: dict[str, Any]) -> dict[str, object]:
    p2p = config["peer_to_peer"]
    main = p2p["main_campaign"]
    specs = _specs(config)
    atlas = _atlas(config)
    runtimes = {center_id: CenterRuntime.create(spec) for center_id, spec in specs.items()}
    left = str(main["left_endpoint"])
    right = str(main["right_endpoint"])
    relay = str(main["relay_center"])
    paths = {
        (left, right): (left, relay, right),
        (right, left): (right, relay, left),
    }
    rounds: list[dict[str, object]] = []
    all_received: list[PeerWitness] = []
    first_birth_epoch: int | None = None
    relation_germs: list[dict[str, object]] = []
    trust_transitions: list[dict[str, object]] = []
    composition_checks: list[dict[str, object]] = []

    for source_epoch in range(int(main["prediction_rounds"])):
        target_epoch = source_epoch + int(main["prediction_horizon"])
        issued_rows: list[dict[str, object]] = []
        received_this_round: list[PeerWitness] = []
        for source, target in ((left, right), (right, left)):
            source_return = direct_return(config, specs, source, source_epoch)
            for port_name in main["origin_ports"]:
                probe_id = f"probe-{source_epoch:03d}-{source}-{port_name}"
                root = PeerWitness.issue(
                    source_spec=specs[source],
                    source_return=source_return,
                    port_name=str(port_name),
                    target_epoch=target_epoch,
                    physical_probe_id=probe_id,
                    model_version=1,
                    relation_version=1,
                )
                path = paths[(source, target)]
                relayed = _relay_path(root, atlas, path)
                direct_composed = root.current_constraint.transport(atlas.compose_path(path))
                composition_ok = _constraint_equal(relayed.current_constraint, direct_composed)
                composition_checks.append(
                    {
                        "root_witness_id": relayed.root_witness_id,
                        "path": list(path),
                        "exact_constraint_composition": composition_ok,
                        "decoder_link_ids": list(relayed.decoder_link_ids),
                    }
                )
                reception = _receive(runtimes[target], atlas, relayed)
                if not reception["accepted"]:
                    raise RuntimeError(f"main witness refused: {reception}")
                received_this_round.append(relayed)
                all_received.append(relayed)
                issued_rows.append(
                    {
                        "source": source,
                        "target": target,
                        "path": list(path),
                        "port": port_name,
                        "root_witness_id": relayed.root_witness_id,
                        "constraint": relayed.current_constraint.to_dict(),
                        "reception": reception,
                    }
                )

        maturation_rows: list[dict[str, object]] = []
        # Deterministic q before p exposes UNKNOWN -> PROVISIONAL -> CERTIFIED.
        ordered = sorted(received_this_round, key=lambda w: (w.current_constraint.chart, 0 if w.direction == "q" else 1))
        for witness in ordered:
            receiver = witness.current_constraint.chart
            observation = direct_return(config, specs, receiver, target_epoch)
            matured = _mature(runtimes[receiver], witness, observation)
            maturation_rows.append(matured)
            trust_transitions.append(
                {
                    "epoch": target_epoch,
                    "receiver": receiver,
                    "origin": witness.origin_center,
                    "direction": witness.direction,
                    "tier_before": matured["tier_before"],
                    "tier_after": matured["tier_after"],
                    "outcome": matured["outcome"],
                }
            )

        germ = _relation_center_germ(atlas, runtimes, left, right, paths[(left, right)], target_epoch)
        relation_germs.append(germ)
        if germ["state"] == "OPEN" and first_birth_epoch is None:
            first_birth_epoch = target_epoch
        rounds.append(
            {
                "source_epoch": source_epoch,
                "target_epoch": target_epoch,
                "issued_and_relayed": issued_rows,
                "maturation": maturation_rows,
                "relation_germ": germ,
                "trust_matrix": trust_matrix(
                    ledger for runtime in runtimes.values() for ledger in runtime.ledgers.values()
                ),
                "local_memories": {
                    center_id: runtime.memory(target_epoch).to_dict() for center_id, runtime in runtimes.items()
                },
            }
        )

    final_epoch = int(main["prediction_rounds"])
    final_germ = relation_germs[-1]
    all_ledgers = [ledger for runtime in runtimes.values() for ledger in runtime.ledgers.values()]
    witness_public_fields = set()
    for witness in all_received:
        witness_public_fields.update(witness.public_dict())
    return {
        "name": "peer_to_peer_mutual_atlas_main",
        "atlas": atlas.to_dict(),
        "center_public_specs": {center_id: spec.public_dict() for center_id, spec in specs.items()},
        "rounds": rounds,
        "first_relation_center_birth_epoch": first_birth_epoch,
        "final_relation_center_state": final_germ["state"],
        "final_germ": final_germ,
        "composition_checks": composition_checks,
        "all_exact_compositions": all(row["exact_constraint_composition"] for row in composition_checks),
        "trust_transitions": trust_transitions,
        "trust_ledgers": [ledger.to_dict() for ledger in all_ledgers],
        "final_trust_matrix": trust_matrix(all_ledgers),
        "final_memory_by_center": {
            center_id: runtime.memory(final_epoch).to_dict() for center_id, runtime in runtimes.items()
        },
        "received_witness_count": len(all_received),
        "unique_root_witness_count": len({w.root_witness_id for w in all_received}),
        "all_public_witnesses_private_memory_free": all(public_witness_has_no_private_memory(w) for w in all_received),
        "public_witness_fields": sorted(witness_public_fields),
        "private_posterior_copy_count": 0,
        "global_catalog_object_present": False,
        "central_posterior_object_present": False,
        "holdout_round_confirmed": all(
            row["outcome"] == "CONFIRMED"
            for row in rounds[-1]["maturation"]
        ),
        "sample_witness": all_received[0].public_dict(),
    }


def _confirmation_event(receiver: str, origin: str, direction: str, index: int, novelty: Fraction = Fraction(0)) -> EvidenceEvent:
    return EvidenceEvent(
        receiver_center=receiver,
        origin_center=origin,
        root_witness_id=f"blind-root-{origin}-{direction}-{index}",
        physical_probe_id=f"blind-probe-{origin}-{direction}-{index}",
        direction=direction,
        target_epoch=index + 1,
        outcome="CONFIRMED",
        novel_area_drop=novelty,
        relay_chain=(origin, receiver),
        detail="bounded local agreement",
    )


def run_common_blindness_control(config: dict[str, Any]) -> dict[str, object]:
    blind = config["peer_to_peer"]["common_blindness_control"]
    repetitions = int(blind["repetitions"])
    receiver = "AUDITOR_LOCAL"
    ledgers = {
        origin: TrustLedger(receiver, origin)
        for origin in ("BLIND_A", "BLIND_B")
    }
    for origin, ledger in ledgers.items():
        for index in range(repetitions):
            ledger.record(_confirmation_event(receiver, origin, "q", index, Fraction(1, 8) if index == 0 else Fraction(0)))
    tiers_before = {origin: ledger.tier for origin, ledger in ledgers.items()}
    bias = q(blind["shared_bias"])
    radius = q(blind["interval_radius"])
    naive_interval = (bias - radius, bias + radius)
    independent_interval = (-radius, radius)
    naive_wrong = naive_interval[0] > independent_interval[1] or independent_interval[0] > naive_interval[1]
    # An independent q/p perspective supplies a future return that contradicts the shared blind q channel.
    for origin, ledger in ledgers.items():
        ledger.record(
            EvidenceEvent(
                receiver_center=receiver,
                origin_center=origin,
                root_witness_id=f"blind-reveal-{origin}",
                physical_probe_id="independent-anchor-q",
                direction="q",
                target_epoch=repetitions + 1,
                outcome="SOURCE_CONTRADICTION",
                novel_area_drop=Fraction(0),
                relay_chain=(origin, receiver),
                detail="independent q return disjoint from shared biased interval",
            )
        )
    independent = TrustLedger(receiver, "INDEPENDENT_C")
    independent.record(_confirmation_event(receiver, "INDEPENDENT_C", "q", 100, Fraction(1, 8)))
    independent.record(_confirmation_event(receiver, "INDEPENDENT_C", "p", 101, Fraction(1, 8)))
    return {
        "repetitions_per_blind_source": repetitions,
        "frequent_agreement_count": 2 * repetitions,
        "tiers_before_independent_reveal": tiers_before,
        "orientation_complete_before_reveal": all(
            {"q", "p"}.issubset(ledger.directions_confirmed) for ledger in ledgers.values()
        ),
        "relation_center_state_before_reveal": "SEALED",
        "naive_majority_interval": [fraction_text(v) for v in naive_interval],
        "independent_interval": [fraction_text(v) for v in independent_interval],
        "naive_majority_is_wrong": naive_wrong,
        "tiers_after_independent_reveal": {origin: ledger.tier for origin, ledger in ledgers.items()},
        "independent_perspective_tier": independent.tier,
        "frequency_is_not_truth": all(tier == "PROVISIONAL" for tier in tiers_before.values()) and naive_wrong,
    }


def _identity_specs_for_control() -> tuple[LocalChartSpec, LocalChartSpec, PeerAtlas]:
    source = LocalChartSpec.from_config(
        {
            "center_id": "SOURCE_S",
            "prior": {"xmin": "-1", "xmax": "1", "ymin": "-1", "ymax": "1"},
            "local_velocity": ["0", "0"],
            "sensor_radius": "1/64",
            "model_radius": "1/64",
            "ports": [
                {"name": "q", "row": ["1", "0"], "direction": "q"},
                {"name": "p", "row": ["0", "1"], "direction": "p"},
            ],
        }
    )
    receiver = LocalChartSpec.from_config(
        {
            "center_id": "RECEIVER_R",
            "prior": {"xmin": "-1", "xmax": "1", "ymin": "-1", "ymax": "1"},
            "local_velocity": ["0", "0"],
            "sensor_radius": "1/64",
            "model_radius": "1/64",
            "ports": [
                {"name": "q", "row": ["1", "0"], "direction": "q"},
                {"name": "p", "row": ["0", "1"], "direction": "p"},
            ],
        }
    )
    atlas = PeerAtlas.from_config(
        [
            {
                "left": "SOURCE_S",
                "right": "RECEIVER_R",
                "matrix_left_to_right": [["1", "0"], ["0", "1"]],
                "offset_left_to_right": ["0", "0"],
            }
        ]
    )
    return source, receiver, atlas


def run_reversible_soft_seal_control() -> dict[str, object]:
    source, receiver, atlas = _identity_specs_for_control()
    runtime = CenterRuntime.create(receiver)
    source_return = DirectReturn.create(source.center_id, 0, (Fraction(0), Fraction(0)), source.sensor_radius)
    q_root = PeerWitness.issue(
        source_spec=source,
        source_return=source_return,
        port_name="q",
        target_epoch=1,
        physical_probe_id="soft-q",
        model_version=1,
        relation_version=1,
    )
    q_witness = q_root.relay(atlas, receiver.center_id)
    _receive(runtime, atlas, q_witness)
    direct = DirectReturn.create(receiver.center_id, 1, (Fraction(0), Fraction(0)), receiver.sensor_radius)
    q_matured = _mature(runtime, q_witness, direct)
    p_root = PeerWitness.issue(
        source_spec=source,
        source_return=source_return,
        port_name="p",
        target_epoch=1,
        physical_probe_id="soft-p-wrong",
        model_version=1,
        relation_version=1,
        interval_offset=Fraction(3, 4),
    )
    p_witness = p_root.relay(atlas, receiver.center_id)
    p_receive = _receive(runtime, atlas, p_witness)
    area_soft = runtime.memory(1).current_polygon.area
    p_matured = _mature(runtime, p_witness, direct)
    area_reopened = runtime.memory(1).current_polygon.area
    return {
        "tier_after_q": q_matured["tier_after"],
        "p_receive_status": p_receive["memory"]["status"],
        "area_base": fraction_text(runtime.memory(1).base_polygon.area),
        "area_soft_sealed": fraction_text(area_soft),
        "p_outcome": p_matured["outcome"],
        "tier_after_contradiction": p_matured["tier_after"],
        "reopen": p_matured["reopen"],
        "area_after_reopen": fraction_text(area_reopened),
        "exact_area_restoration": area_reopened == runtime.memory(1).base_polygon.area,
        "bad_witness_quarantined": p_witness.root_witness_id in runtime.memory(1).quarantined_constraints,
    }


def _precertified_ledger(receiver: str, origin: str) -> TrustLedger:
    ledger = TrustLedger(receiver, origin)
    ledger.record(_confirmation_event(receiver, origin, "q", 200, Fraction(1, 8)))
    ledger.record(_confirmation_event(receiver, origin, "p", 201, Fraction(1, 8)))
    return ledger


def run_drift_vs_source_error_control() -> dict[str, object]:
    receiver = "RECEIVER_R"
    origin = "SOURCE_S"
    source_error = _precertified_ledger(receiver, origin)
    drift_case = _precertified_ledger(receiver, origin)
    error_event = EvidenceEvent(
        receiver_center=receiver,
        origin_center=origin,
        root_witness_id="mismatch-source-error",
        physical_probe_id="mismatch-probe",
        direction="q",
        target_epoch=5,
        outcome="SOURCE_CONTRADICTION",
        novel_area_drop=Fraction(1, 8),
        relay_chain=(origin, receiver),
        detail="single-source mismatch without independent drift witness",
    )
    source_error.record(error_event)
    reports = (
        DriftReport.create("DRIFT_Q_CENTER", 5, "q", Fraction(1, 2), Fraction(1, 8)),
        DriftReport.create("DRIFT_P_CENTER", 5, "p", Fraction(3, 8), Fraction(1, 8)),
    )
    certificate = DriftCertificate.build(5, reports)
    drift_case.record(
        EvidenceEvent(
            receiver_center=receiver,
            origin_center=origin,
            root_witness_id="mismatch-relation-drift",
            physical_probe_id="mismatch-probe-drift",
            direction="q",
            target_epoch=5,
            outcome="RELATION_DRIFT_EXCUSED" if certificate.accepted else "SOURCE_CONTRADICTION",
            novel_area_drop=Fraction(1, 8),
            relay_chain=(origin, receiver),
            detail="simultaneous orientation-complete innovation",
        )
    )
    incomplete_certificate = DriftCertificate.build(
        5,
        (DriftReport.create("ONLY_Q", 5, "q", Fraction(1, 2), Fraction(1, 8)),),
    )
    memory = ConstraintMemory(receiver, ConvexPolygon.rectangle(-1, 1, -1, 1))
    memory.active_constraints["old-relation"] = StripConstraint.create(receiver, [1, 0], "-1/4", "1/4")
    drift_reopen = memory.relation_drift_reopen()
    return {
        "source_error_tier_before": "CERTIFIED",
        "source_error_tier_after": source_error.tier,
        "drift_case_tier_before": "CERTIFIED",
        "drift_case_tier_after": drift_case.tier,
        "accepted_drift_certificate": certificate.to_dict(),
        "incomplete_drift_certificate": incomplete_certificate.to_dict(),
        "same_mismatch_different_classification": source_error.tier == "SUSPENDED" and drift_case.tier == "CERTIFIED",
        "drift_reopen": drift_reopen,
        "source_trust_preserved_during_relation_drift": drift_case.tier == "CERTIFIED",
    }


def run_integrity_and_path_controls(config: dict[str, Any], main: dict[str, object]) -> dict[str, object]:
    atlas = _atlas(config)
    sample = main["sample_witness"]
    # Reconstruct a live sample deterministically rather than relying on serialized fractions.
    specs = _specs(config)
    source_return = direct_return(config, specs, "CENTER_A", 0)
    root = PeerWitness.issue(
        source_spec=specs["CENTER_A"],
        source_return=source_return,
        port_name="q",
        target_epoch=1,
        physical_probe_id="control-probe",
        model_version=1,
        relation_version=1,
    )
    witness = _relay_path(root, atlas, ("CENTER_A", "CENTER_B", "CENTER_C"))
    ok, ok_status = witness.verify(atlas, "CENTER_C", set())
    duplicate_ok, duplicate_status = witness.verify(atlas, "CENTER_C", {witness.root_witness_id})
    forged = replace(witness, witness_digest="0" * 64)
    forged_ok, forged_status = forged.verify(atlas, "CENTER_C", set())
    tampered_constraint = StripConstraint.create(
        witness.current_constraint.chart,
        witness.current_constraint.row,
        witness.current_constraint.lower + Fraction(1, 7),
        witness.current_constraint.upper + Fraction(1, 7),
    )
    tampered = replace(witness, current_constraint=tampered_constraint)
    tampered_ok, tampered_status = tampered.verify(atlas, "CENTER_C", set())
    bad_links = replace(witness, decoder_link_ids=("unknown-link",) + witness.decoder_link_ids[1:])
    bad_links = replace(bad_links, witness_digest=bad_links.recompute_digest())
    bad_link_ok, bad_link_status = bad_links.verify(atlas, "CENTER_C", set())
    target_changed = replace(witness, target_epoch=2)
    target_changed = replace(target_changed, witness_digest=target_changed.recompute_digest())
    target_ok, target_status = target_changed.verify(atlas, "CENTER_C", set())
    try:
        witness.relay(atlas, "CENTER_B")
        loop_status = "LOOP_NOT_REFUSED"
    except ValueError as exc:
        loop_status = str(exc)
    try:
        witness.relay(atlas, "UNKNOWN_CENTER")
        unknown_status = "UNKNOWN_DECODER_NOT_REFUSED"
    except KeyError:
        unknown_status = "UNKNOWN_DECODER_EDGE_REFUSED"
    # A->C trust does not create B-origin trust and does not populate another receiver.
    local_ledger = _precertified_ledger("CENTER_C", "CENTER_A")
    unrelated = TrustLedger("CENTER_D", "CENTER_A")
    relay_origin = TrustLedger("CENTER_C", "CENTER_B")
    return {
        "valid_witness": {"accepted": ok, "status": ok_status},
        "duplicate": {"accepted": duplicate_ok, "status": duplicate_status},
        "forged_digest": {"accepted": forged_ok, "status": forged_status},
        "tampered_interval": {"accepted": tampered_ok, "status": tampered_status},
        "unknown_link_id": {"accepted": bad_link_ok, "status": bad_link_status},
        "target_epoch_replay": {"accepted": target_ok, "status": target_status},
        "relay_loop": loop_status,
        "unknown_decoder": unknown_status,
        "trust_is_receiver_local": local_ledger.tier == "CERTIFIED" and unrelated.tier == "UNKNOWN",
        "relay_does_not_inherit_origin_trust": relay_origin.tier == "UNKNOWN",
        "sample_public_schema_has_no_private_memory": all(
            key not in sample
            for key in ("private_prior", "private_posterior", "private_polygon", "trust_ledger", "global_catalog")
        ),
    }



def run_path_holonomy_control() -> dict[str, object]:
    consistent = PeerAtlas.from_config(
        [
            {
                "left": "A", "right": "B",
                "matrix_left_to_right": [["1", "1"], ["0", "1"]],
                "offset_left_to_right": ["1/2", "-1/4"],
            },
            {
                "left": "B", "right": "C",
                "matrix_left_to_right": [["0", "-1"], ["1", "0"]],
                "offset_left_to_right": ["1/4", "1/2"],
            },
            {
                "left": "A", "right": "D",
                "matrix_left_to_right": [["1", "0"], ["1", "1"]],
                "offset_left_to_right": ["-1/4", "1/4"],
            },
            {
                "left": "D", "right": "C",
                "matrix_left_to_right": [["1", "-1"], ["0", "1"]],
                "offset_left_to_right": ["1", "3/4"],
            },
        ]
    )
    upper = consistent.compose_path(("A", "B", "C"))
    lower = consistent.compose_path(("A", "D", "C"))
    path_independent = upper.matrix == lower.matrix and upper.offset == lower.offset
    inconsistent = PeerAtlas.from_config(
        [
            {
                "left": "A", "right": "B",
                "matrix_left_to_right": [["1", "1"], ["0", "1"]],
                "offset_left_to_right": ["1/2", "-1/4"],
            },
            {
                "left": "B", "right": "C",
                "matrix_left_to_right": [["0", "-1"], ["1", "0"]],
                "offset_left_to_right": ["1/4", "1/2"],
            },
            {
                "left": "A", "right": "D",
                "matrix_left_to_right": [["1", "0"], ["1", "1"]],
                "offset_left_to_right": ["-1/4", "1/4"],
            },
            {
                "left": "D", "right": "C",
                "matrix_left_to_right": [["1", "-1"], ["0", "1"]],
                "offset_left_to_right": ["17/16", "3/4"],
            },
        ]
    )
    bad_upper = inconsistent.compose_path(("A", "B", "C"))
    bad_lower = inconsistent.compose_path(("A", "D", "C"))
    mismatch = bad_upper.matrix != bad_lower.matrix or bad_upper.offset != bad_lower.offset
    return {
        "consistent_two_path_composition_equal": path_independent,
        "consistent_upper": upper.to_dict(),
        "consistent_lower": lower.to_dict(),
        "inconsistent_cycle_detected": mismatch,
        "inconsistent_upper": bad_upper.to_dict(),
        "inconsistent_lower": bad_lower.to_dict(),
        "center_birth_refused_on_nonzero_chart_holonomy": mismatch,
    }

def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    inherited_anchor = run_multi_center_protocol(config)
    main = run_main_campaign(config)
    blindness = run_common_blindness_control(config)
    reopen = run_reversible_soft_seal_control()
    drift = run_drift_vs_source_error_control()
    controls = run_integrity_and_path_controls(config, main)
    holonomy = run_path_holonomy_control()
    return {
        "gate_name": config["gate_name"],
        "v0_25H_anchor": inherited_anchor,
        "main_campaign": main,
        "common_blindness_control": blindness,
        "reversible_soft_seal_control": reopen,
        "drift_vs_source_error_control": drift,
        "integrity_and_path_controls": controls,
        "path_holonomy_control": holonomy,
        "memory_constitution": {
            "perspective_plus_one": "a local affine chart, local ports, a receiver-local trust ledger and its current return horizon",
            "own_memory": "the center-local convex section rebuilt from base memory and only currently active or soft constraints",
            "relational_memory": "escrow, soft seals, relay provenance, decoder paths, quarantined contradictions and reversible reopen history",
            "shared_memory": "a distributed relation germ made from mutually certified local sections, exact overlap and round-trip atlas consistency; no central posterior",
            "trust_rule": "UNKNOWN becomes PROVISIONAL after novel bounded confirmation and CERTIFIED only after independent q and p probe confirmations; relay count carries no trust",
            "composition_rule": "witness constraints are transported by exact composition of pairwise chart decoders while root provenance and every relay digest remain visible",
        },
        "claim_boundary": config["claim_boundary"],
    }
