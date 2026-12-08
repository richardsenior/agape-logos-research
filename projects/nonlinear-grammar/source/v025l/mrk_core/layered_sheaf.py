from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from typing import Iterable, Mapping, Sequence

import networkx as nx

from .decoder_negotiation import CalibrationEvent, fit_directional_decoder, exact_rank
from .exact_geometry import AffineMap, Point, Q, digest, fraction_text, q


def _point(values: Sequence[object]) -> Point:
    if len(values) != 2:
        raise ValueError("expected 2D point")
    return (q(values[0]), q(values[1]))


def _relations_match(left: Mapping[str, object], right: Mapping[str, object]) -> bool:
    return tuple(left.get("relations", ())) == tuple(right.get("relations", ()))


@dataclass(frozen=True)
class LocalEvent:
    local_id: str
    chart: str
    point: Point
    epoch: int
    local_role: str
    local_digest: str

    @staticmethod
    def create(
        *,
        local_id: str,
        chart: str,
        point: Sequence[object] | Point,
        epoch: int,
        local_role: str,
    ) -> "LocalEvent":
        p = _point(point)
        payload = {
            "local_id": local_id,
            "chart": chart,
            "point": [fraction_text(v) for v in p],
            "epoch": int(epoch),
            "local_role": local_role,
        }
        return LocalEvent(local_id, chart, p, int(epoch), local_role, digest(payload))

    def to_dict(self) -> dict[str, object]:
        return {
            "local_id": self.local_id,
            "chart": self.chart,
            "point": [fraction_text(v) for v in self.point],
            "epoch": self.epoch,
            "local_role": self.local_role,
            "local_digest": self.local_digest,
        }


@dataclass
class LocalEventStream:
    chart: str
    events: dict[str, LocalEvent]
    graph: nx.Graph

    @staticmethod
    def create(
        *,
        chart: str,
        events: Sequence[LocalEvent],
        edges: Sequence[tuple[str, str, Sequence[str]]],
    ) -> "LocalEventStream":
        event_map = {event.local_id: event for event in events}
        if len(event_map) != len(events):
            raise ValueError("duplicate local event id")
        graph = nx.Graph()
        for event in events:
            graph.add_node(event.local_id)
        for left, right, relations in edges:
            if left not in event_map or right not in event_map:
                raise ValueError("edge references unknown event")
            rel = tuple(sorted(set(str(value) for value in relations)))
            graph.add_edge(left, right, relations=rel)
        return LocalEventStream(chart=chart, events=event_map, graph=graph)

    def to_dict(self) -> dict[str, object]:
        return {
            "chart": self.chart,
            "events": [self.events[key].to_dict() for key in sorted(self.events)],
            "edges": [
                {
                    "left": min(left, right),
                    "right": max(left, right),
                    "relations": list(data.get("relations", ())),
                }
                for left, right, data in sorted(
                    self.graph.edges(data=True), key=lambda row: (min(row[0], row[1]), max(row[0], row[1]))
                )
            ],
        }


def enumerate_structural_correspondences(
    source: LocalEventStream,
    target: LocalEventStream,
    *,
    maximum_candidates: int = 256,
) -> list[dict[str, str]]:
    """Enumerate graph-isomorphic event matchings without reading coordinates or local ids as shared identities."""
    matcher = nx.algorithms.isomorphism.GraphMatcher(
        source.graph,
        target.graph,
        edge_match=_relations_match,
    )
    candidates: list[dict[str, str]] = []
    for mapping in matcher.isomorphisms_iter():
        candidates.append(dict(mapping))
        if len(candidates) > maximum_candidates:
            raise ValueError("structural correspondence candidate cap exceeded")
    return candidates


def maximal_local_patch_chain(stream: LocalEventStream, minimum_patch_size: int = 4) -> list[tuple[str, ...]]:
    local_graph = nx.Graph()
    local_graph.add_nodes_from(stream.graph.nodes)
    for left, right, data in stream.graph.edges(data=True):
        if "local" in tuple(data.get("relations", ())):
            local_graph.add_edge(left, right)
    cliques = [tuple(sorted(clique)) for clique in nx.find_cliques(local_graph) if len(clique) >= minimum_patch_size]
    if not cliques:
        raise ValueError("no local patches discovered")
    # Remove strict subsets defensively.
    sets = [set(clique) for clique in cliques]
    maximal = [cliques[i] for i, candidate in enumerate(sets) if not any(candidate < other for j, other in enumerate(sets) if i != j)]
    if len(maximal) == 1:
        return maximal
    patch_graph = nx.Graph()
    patch_graph.add_nodes_from(range(len(maximal)))
    for i, j in combinations(range(len(maximal)), 2):
        overlap = set(maximal[i]) & set(maximal[j])
        if overlap:
            patch_graph.add_edge(i, j, overlap_size=len(overlap))
    if not nx.is_tree(patch_graph) or max(dict(patch_graph.degree()).values()) > 2:
        raise ValueError("local patch cover is not a chain")
    endpoints = [idx for idx, degree in patch_graph.degree() if degree == 1]
    if len(endpoints) != 2:
        raise ValueError("patch chain endpoints are not unique")
    # Local orientation only: choose the endpoint containing the lexicographically smallest local event id.
    start = min(endpoints, key=lambda idx: min(maximal[idx]))
    order = list(nx.shortest_path(patch_graph, start, endpoints[0] if endpoints[1] == start else endpoints[1]))
    return [maximal[idx] for idx in order]


@dataclass(frozen=True)
class ShearOperation:
    axis: str
    coefficient: Q

    def apply(self, point: Point) -> Point:
        if self.axis == "X":
            return (point[0] + self.coefficient * point[1] * point[1], point[1])
        if self.axis == "Y":
            return (point[0], point[1] + self.coefficient * point[0] * point[0])
        raise ValueError(self.axis)

    def inverse(self) -> "ShearOperation":
        return ShearOperation(self.axis, -self.coefficient)

    def to_dict(self) -> dict[str, object]:
        return {"kind": f"SHEAR_{self.axis}", "coefficient": fraction_text(self.coefficient)}


@dataclass(frozen=True)
class CompilerOperation:
    kind: str
    affine: AffineMap | None = None
    shear: ShearOperation | None = None

    @staticmethod
    def affine_op(affine: AffineMap) -> "CompilerOperation":
        return CompilerOperation("AFFINE", affine=affine)

    @staticmethod
    def shear_op(shear: ShearOperation) -> "CompilerOperation":
        return CompilerOperation(f"SHEAR_{shear.axis}", shear=shear)

    def apply(self, point: Point) -> Point:
        if self.affine is not None:
            return self.affine.apply(point)
        if self.shear is not None:
            return self.shear.apply(point)
        raise RuntimeError("empty operation")

    def inverse(self) -> "CompilerOperation":
        if self.affine is not None:
            return CompilerOperation.affine_op(self.affine.inverse())
        if self.shear is not None:
            return CompilerOperation.shear_op(self.shear.inverse())
        raise RuntimeError("empty operation")

    def to_dict(self) -> dict[str, object]:
        if self.affine is not None:
            return {"kind": "AFFINE", "map": self.affine.to_dict()}
        if self.shear is not None:
            return self.shear.to_dict()
        raise RuntimeError("empty operation")


@dataclass(frozen=True)
class LayerRecord:
    layer_index: int
    side: str
    operation: ShearOperation
    supporting_event_ids: tuple[str, ...]
    overlap_event_ids: tuple[str, ...]
    prefix_digest_before: str
    prefix_digest_after: str

    def to_dict(self) -> dict[str, object]:
        return {
            "layer_index": self.layer_index,
            "side": self.side,
            "operation": self.operation.to_dict(),
            "supporting_event_ids": list(self.supporting_event_ids),
            "overlap_event_ids": list(self.overlap_event_ids),
            "prefix_digest_before": self.prefix_digest_before,
            "prefix_digest_after": self.prefix_digest_after,
        }


@dataclass(frozen=True)
class LayeredCompiler:
    source_chart: str
    target_chart: str
    operations: tuple[CompilerOperation, ...]
    layers: tuple[LayerRecord, ...]

    @staticmethod
    def from_affine(affine: AffineMap) -> "LayeredCompiler":
        return LayeredCompiler(
            source_chart=affine.source,
            target_chart=affine.target,
            operations=(CompilerOperation.affine_op(affine),),
            layers=tuple(),
        )

    def apply(self, point: Point) -> Point:
        value = point
        for operation in self.operations:
            value = operation.apply(value)
        return value

    def inverse_apply(self, point: Point) -> Point:
        value = point
        for operation in reversed(self.operations):
            value = operation.inverse().apply(value)
        return value

    @property
    def compiler_digest(self) -> str:
        return digest([operation.to_dict() for operation in self.operations])

    def with_modifier(
        self,
        *,
        side: str,
        operation: ShearOperation,
        supporting_event_ids: Sequence[str],
        overlap_event_ids: Sequence[str],
    ) -> "LayeredCompiler":
        primitive = CompilerOperation.shear_op(operation)
        if side == "POST":
            operations = self.operations + (primitive,)
        elif side == "PRE":
            operations = (primitive,) + self.operations
        else:
            raise ValueError(side)
        result = LayeredCompiler(self.source_chart, self.target_chart, operations, self.layers)
        record = LayerRecord(
            layer_index=len(self.layers) + 1,
            side=side,
            operation=operation,
            supporting_event_ids=tuple(sorted(supporting_event_ids)),
            overlap_event_ids=tuple(sorted(overlap_event_ids)),
            prefix_digest_before=self.compiler_digest,
            prefix_digest_after=result.compiler_digest,
        )
        return LayeredCompiler(self.source_chart, self.target_chart, operations, self.layers + (record,))

    def operation_signature(self) -> tuple[str, ...]:
        return tuple(operation.kind for operation in self.operations)

    def to_dict(self) -> dict[str, object]:
        return {
            "source_chart": self.source_chart,
            "target_chart": self.target_chart,
            "operations": [operation.to_dict() for operation in self.operations],
            "operation_signature": list(self.operation_signature()),
            "layers": [layer.to_dict() for layer in self.layers],
            "compiler_digest": self.compiler_digest,
        }


def _infer_shear_coefficient(before: Point, after: Point, axis: str) -> tuple[bool, Q | None]:
    if axis == "X":
        if before[1] != after[1]:
            return False, None
        denominator = before[1] * before[1]
        difference = after[0] - before[0]
    elif axis == "Y":
        if before[0] != after[0]:
            return False, None
        denominator = before[0] * before[0]
        difference = after[1] - before[1]
    else:
        raise ValueError(axis)
    if denominator == 0:
        return (difference == 0), None
    return True, difference / denominator


def infer_single_modifier(
    compiler: LayeredCompiler,
    pairs: Sequence[tuple[str, Point, Point]],
    overlap_event_ids: Sequence[str],
) -> dict[str, object]:
    candidates: list[tuple[str, ShearOperation, LayeredCompiler]] = []
    diagnostics: list[dict[str, object]] = []
    overlap_set = set(overlap_event_ids)
    for side in ("POST", "PRE"):
        for axis in ("X", "Y"):
            coefficients: list[Q] = []
            structurally_valid = True
            identity_on_overlap = True
            for event_id, source, target in pairs:
                if side == "POST":
                    before = compiler.apply(source)
                    after = target
                else:
                    before = source
                    after = compiler.inverse_apply(target)
                valid, coefficient = _infer_shear_coefficient(before, after, axis)
                if not valid:
                    structurally_valid = False
                    break
                if coefficient is not None:
                    coefficients.append(coefficient)
                if event_id in overlap_set and before != after:
                    identity_on_overlap = False
            coefficient_unique = len(set(coefficients)) == 1 and bool(coefficients)
            if structurally_valid and coefficient_unique:
                operation = ShearOperation(axis, coefficients[0])
                trial = compiler.with_modifier(
                    side=side,
                    operation=operation,
                    supporting_event_ids=[row[0] for row in pairs],
                    overlap_event_ids=overlap_event_ids,
                )
                exact = all(trial.apply(source) == target for _, source, target in pairs)
                if exact and identity_on_overlap:
                    candidates.append((side, operation, trial))
            diagnostics.append(
                {
                    "side": side,
                    "axis": axis,
                    "structurally_valid": structurally_valid,
                    "coefficient_unique": coefficient_unique,
                    "coefficient": None if not coefficient_unique else fraction_text(coefficients[0]),
                    "identity_on_overlap": identity_on_overlap,
                }
            )
    if len(candidates) == 1:
        side, operation, trial = candidates[0]
        return {
            "status": "UNIQUE_MODIFIER",
            "compiler": trial,
            "side": side,
            "axis": operation.axis,
            "coefficient": operation.coefficient,
            "candidate_count": 1,
            "diagnostics": diagnostics,
        }
    return {
        "status": "NO_MODIFIER" if not candidates else "AMBIGUOUS_MODIFIER",
        "compiler": None,
        "side": None,
        "axis": None,
        "coefficient": None,
        "candidate_count": len(candidates),
        "diagnostics": diagnostics,
    }


@dataclass(frozen=True)
class LocalDecoderSection:
    patch_index: int
    event_ids: tuple[str, ...]
    training_event_ids: tuple[str, ...]
    holdout_event_ids: tuple[str, ...]
    overlap_with_previous: tuple[str, ...]
    compiler: LayeredCompiler
    training_exact: bool
    holdout_exact: bool
    overlap_exact: bool

    def to_dict(self) -> dict[str, object]:
        return {
            "patch_index": self.patch_index,
            "event_ids": list(self.event_ids),
            "training_event_ids": list(self.training_event_ids),
            "holdout_event_ids": list(self.holdout_event_ids),
            "overlap_with_previous": list(self.overlap_with_previous),
            "compiler": self.compiler.to_dict(),
            "training_exact": self.training_exact,
            "holdout_exact": self.holdout_exact,
            "overlap_exact": self.overlap_exact,
        }


@dataclass(frozen=True)
class LocalDecoderSheaf:
    source_chart: str
    target_chart: str
    sections: tuple[LocalDecoderSection, ...]
    status: str
    refusal_reason: str | None
    covered_event_ids: tuple[str, ...]
    overlap_compatible: bool
    prefix_preserved: bool

    def section_for_event(self, event_id: str) -> LocalDecoderSection | None:
        candidates = [section for section in self.sections if event_id in section.event_ids]
        if not candidates:
            return None
        return max(candidates, key=lambda section: section.patch_index)

    def apply_event(self, event_id: str, point: Point) -> Point | None:
        section = self.section_for_event(event_id)
        return None if section is None else section.compiler.apply(point)

    def to_dict(self) -> dict[str, object]:
        return {
            "source_chart": self.source_chart,
            "target_chart": self.target_chart,
            "sections": [section.to_dict() for section in self.sections],
            "status": self.status,
            "refusal_reason": self.refusal_reason,
            "covered_event_ids": list(self.covered_event_ids),
            "overlap_compatible": self.overlap_compatible,
            "prefix_preserved": self.prefix_preserved,
            "section_count": len(self.sections),
            "modifier_layer_count": 0 if not self.sections else len(self.sections[-1].compiler.layers),
        }


def _paired_rows(
    source: LocalEventStream,
    target: LocalEventStream,
    mapping: Mapping[str, str],
    event_ids: Iterable[str],
) -> list[tuple[str, Point, Point]]:
    return [
        (event_id, source.events[event_id].point, target.events[mapping[event_id]].point)
        for event_id in sorted(event_ids)
    ]


def learn_local_decoder_sheaf(
    source: LocalEventStream,
    target: LocalEventStream,
    mapping: Mapping[str, str],
    *,
    holdout_event_ids: Sequence[str],
    minimum_patch_size: int = 4,
) -> LocalDecoderSheaf:
    if set(mapping) != set(source.events) or set(mapping.values()) != set(target.events):
        return LocalDecoderSheaf(
            source.chart, target.chart, tuple(), "REFUSED", "CORRESPONDENCE_NOT_TOTAL", tuple(), False, False
        )
    patches = maximal_local_patch_chain(source, minimum_patch_size=minimum_patch_size)
    holdout = set(holdout_event_ids)
    sections: list[LocalDecoderSection] = []
    first_patch = set(patches[0])
    first_train = sorted(first_patch - holdout)
    first_holdout = sorted(first_patch & holdout)
    events = [
        CalibrationEvent.create(
            event_id=f"internal-{event_id}",
            physical_probe_id=f"local-{source.chart}-{event_id}",
            initiator=source.chart,
            source_center=source.chart,
            target_center=target.chart,
            source_point=source.events[event_id].point,
            target_point=target.events[mapping[event_id]].point,
            physical_cost=0,
            epoch=source.events[event_id].epoch,
        )
        for event_id in first_train
    ]
    proposal = fit_directional_decoder(events, source.chart, target.chart)
    if proposal.affine_map is None or not proposal.training_fit_exact or proposal.status not in {"PROVISIONAL"}:
        return LocalDecoderSheaf(
            source.chart,
            target.chart,
            tuple(),
            "REFUSED",
            "BASE_AFFINE_SECTION_NOT_IDENTIFIABLE",
            tuple(),
            False,
            False,
        )
    compiler = LayeredCompiler.from_affine(proposal.affine_map)
    first_training_exact = all(
        compiler.apply(source.events[event_id].point) == target.events[mapping[event_id]].point
        for event_id in first_train
    )
    first_holdout_exact = all(
        compiler.apply(source.events[event_id].point) == target.events[mapping[event_id]].point
        for event_id in first_holdout
    )
    if not first_training_exact or not first_holdout_exact:
        return LocalDecoderSheaf(
            source.chart,
            target.chart,
            tuple(),
            "REFUSED",
            "BASE_SECTION_HOLDOUT_FAILURE",
            tuple(),
            False,
            False,
        )
    sections.append(
        LocalDecoderSection(
            0,
            tuple(sorted(first_patch)),
            tuple(first_train),
            tuple(first_holdout),
            tuple(),
            compiler,
            first_training_exact,
            first_holdout_exact,
            True,
        )
    )
    prefix_preserved = True
    overlap_compatible = True
    for patch_index in range(1, len(patches)):
        patch = set(patches[patch_index])
        previous_patch = set(patches[patch_index - 1])
        overlap = sorted(patch & previous_patch)
        train = sorted(patch - holdout)
        patch_holdout = sorted(patch & holdout)
        rows = _paired_rows(source, target, mapping, train)
        before_digest = compiler.compiler_digest
        modifier = infer_single_modifier(compiler, rows, overlap)
        next_compiler = modifier.get("compiler")
        if not isinstance(next_compiler, LayeredCompiler):
            return LocalDecoderSheaf(
                source.chart,
                target.chart,
                tuple(sections),
                "REFUSED",
                f"LAYER_{patch_index}_{modifier['status']}",
                tuple(sorted(set().union(*(set(row.event_ids) for row in sections)))),
                False,
                prefix_preserved,
            )
        training_exact = all(
            next_compiler.apply(source.events[event_id].point) == target.events[mapping[event_id]].point
            for event_id in train
        )
        holdout_exact = all(
            next_compiler.apply(source.events[event_id].point) == target.events[mapping[event_id]].point
            for event_id in patch_holdout
        )
        overlap_exact = all(
            compiler.apply(source.events[event_id].point)
            == next_compiler.apply(source.events[event_id].point)
            == target.events[mapping[event_id]].point
            for event_id in overlap
        )
        prefix_preserved = prefix_preserved and next_compiler.layers[-1].prefix_digest_before == before_digest
        overlap_compatible = overlap_compatible and overlap_exact
        if not training_exact or not holdout_exact or not overlap_exact:
            return LocalDecoderSheaf(
                source.chart,
                target.chart,
                tuple(sections),
                "REFUSED",
                "LOCAL_SECTION_OR_OVERLAP_FAILURE",
                tuple(sorted(set().union(*(set(row.event_ids) for row in sections)))),
                overlap_compatible,
                prefix_preserved,
            )
        compiler = next_compiler
        sections.append(
            LocalDecoderSection(
                patch_index,
                tuple(sorted(patch)),
                tuple(train),
                tuple(patch_holdout),
                tuple(overlap),
                compiler,
                training_exact,
                holdout_exact,
                overlap_exact,
            )
        )
    covered = tuple(sorted(set().union(*(set(section.event_ids) for section in sections))))
    all_covered = set(covered) == set(source.events)
    status = "CERTIFIED" if all_covered and overlap_compatible and prefix_preserved else "REFUSED"
    reason = None if status == "CERTIFIED" else "PATCH_COVER_OR_PREFIX_FAILURE"
    return LocalDecoderSheaf(
        source.chart,
        target.chart,
        tuple(sections),
        status,
        reason,
        covered,
        overlap_compatible,
        prefix_preserved,
    )


def negotiate_correspondence_and_sheaf(
    source: LocalEventStream,
    target: LocalEventStream,
    *,
    holdout_event_ids: Sequence[str],
    maximum_candidates: int = 256,
    minimum_patch_size: int = 4,
) -> dict[str, object]:
    candidates = enumerate_structural_correspondences(source, target, maximum_candidates=maximum_candidates)
    passing: list[tuple[dict[str, str], LocalDecoderSheaf]] = []
    evaluations: list[dict[str, object]] = []
    for index, mapping in enumerate(candidates):
        sheaf = learn_local_decoder_sheaf(
            source,
            target,
            mapping,
            holdout_event_ids=holdout_event_ids,
            minimum_patch_size=minimum_patch_size,
        )
        evaluations.append(
            {
                "candidate_index": index,
                "mapping": dict(sorted(mapping.items())),
                "sheaf_status": sheaf.status,
                "refusal_reason": sheaf.refusal_reason,
                "section_count": len(sheaf.sections),
                "modifier_layer_count": 0 if not sheaf.sections else len(sheaf.sections[-1].compiler.layers),
            }
        )
        if sheaf.status == "CERTIFIED":
            passing.append((mapping, sheaf))
    if len(passing) == 1:
        mapping, sheaf = passing[0]
        return {
            "status": "CERTIFIED",
            "refusal_reason": None,
            "structural_candidate_count": len(candidates),
            "compiler_valid_candidate_count": 1,
            "mapping": dict(sorted(mapping.items())),
            "sheaf": sheaf,
            "evaluations": evaluations,
        }
    return {
        "status": "REFUSED",
        "refusal_reason": "NO_TOTAL_CORRESPONDENCE" if not candidates else (
            "NO_COMPILER_CONSISTENT_CORRESPONDENCE" if not passing else "AMBIGUOUS_CORRESPONDENCE"
        ),
        "structural_candidate_count": len(candidates),
        "compiler_valid_candidate_count": len(passing),
        "mapping": None,
        "sheaf": None,
        "evaluations": evaluations,
    }


def monomial_exponents(maximum_degree: int) -> list[tuple[int, int]]:
    return [(i, j) for total in range(maximum_degree + 1) for i in range(total + 1) for j in [total - i]]


def _feature_row(point: Point, exponents: Sequence[tuple[int, int]]) -> list[Q]:
    return [point[0] ** i * point[1] ** j for i, j in exponents]


def global_polynomial_map_exists(pairs: Sequence[tuple[Point, Point]], maximum_degree: int) -> bool:
    exponents = monomial_exponents(maximum_degree)
    design = [_feature_row(source, exponents) for source, _ in pairs]
    rank_design = exact_rank(design)
    for output_index in (0, 1):
        augmented = [row + [target[output_index]] for row, (_, target) in zip(design, pairs)]
        if exact_rank(augmented) != rank_design:
            return False
    return True


def correspondence_is_inverse(
    forward: Mapping[str, str], reverse: Mapping[str, str]
) -> bool:
    return all(reverse.get(target) == source for source, target in forward.items()) and len(forward) == len(reverse)


def sheaf_roundtrip_exact(
    source: LocalEventStream,
    target: LocalEventStream,
    forward_mapping: Mapping[str, str],
    forward_sheaf: LocalDecoderSheaf,
    reverse_mapping: Mapping[str, str],
    reverse_sheaf: LocalDecoderSheaf,
) -> bool:
    for source_id, target_id in forward_mapping.items():
        forward_section = forward_sheaf.section_for_event(source_id)
        reverse_section = reverse_sheaf.section_for_event(target_id)
        if forward_section is None or reverse_section is None:
            return False
        source_point = source.events[source_id].point
        target_point = target.events[target_id].point
        if forward_section.compiler.apply(source_point) != target_point:
            return False
        if reverse_section.compiler.apply(target_point) != source_point:
            return False
        if reverse_section.compiler.apply(forward_section.compiler.apply(source_point)) != source_point:
            return False
        if forward_section.compiler.apply(reverse_section.compiler.apply(target_point)) != target_point:
            return False
    return True
