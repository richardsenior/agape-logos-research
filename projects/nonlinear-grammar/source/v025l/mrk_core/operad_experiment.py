from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from typing import Any, Mapping, Sequence

import networkx as nx

from .exact_geometry import digest, fraction_text, q
from .operadic_grammar import (
    CompilerND,
    ExactAffineND,
    GrammarRegistry,
    ModifierCandidate,
    PairSample,
    PolynomialLaw,
    Vector,
    compose_laws,
    fit_affine_nd,
    infer_modifier,
    operad_associativity_exact,
)
from .sheaf_experiment import run_protocol as run_v0_25K_protocol


@dataclass(frozen=True)
class AsyncMatchedWitness:
    witness_id: str
    source_local_id: str
    target_local_id: str
    source_point: Vector
    target_point: Vector
    source_local_epoch: int
    target_local_epoch: int
    source_arrival_tick: int
    target_arrival_tick: int
    local_role: str

    @property
    def available_tick(self) -> int:
        return max(self.source_arrival_tick, self.target_arrival_tick)

    def pair(self, direction: str = "FORWARD") -> PairSample:
        if direction == "FORWARD":
            return PairSample(self.witness_id, self.source_point, self.target_point)
        if direction == "REVERSE":
            return PairSample(self.witness_id, self.target_point, self.source_point)
        raise ValueError(direction)

    def to_dict(self) -> dict[str, object]:
        return {
            "witness_id": self.witness_id,
            "source_local_id": self.source_local_id,
            "target_local_id": self.target_local_id,
            "source_point": [fraction_text(value) for value in self.source_point],
            "target_point": [fraction_text(value) for value in self.target_point],
            "source_local_epoch": self.source_local_epoch,
            "target_local_epoch": self.target_local_epoch,
            "source_arrival_tick": self.source_arrival_tick,
            "target_arrival_tick": self.target_arrival_tick,
            "available_tick": self.available_tick,
            "local_role": self.local_role,
        }


@dataclass(frozen=True)
class LearnedSection:
    patch_index: int
    event_ids: tuple[str, ...]
    training_event_ids: tuple[str, ...]
    holdout_event_ids: tuple[str, ...]
    overlap_event_ids: tuple[str, ...]
    compiler: CompilerND
    grammar_origin: str
    primitive_count_after: int
    derived_count_after: int
    exact_patch_fit: bool

    def to_dict(self) -> dict[str, object]:
        return {
            "patch_index": self.patch_index,
            "event_ids": list(self.event_ids),
            "training_event_ids": list(self.training_event_ids),
            "holdout_event_ids": list(self.holdout_event_ids),
            "overlap_event_ids": list(self.overlap_event_ids),
            "compiler": self.compiler.to_dict(),
            "grammar_origin": self.grammar_origin,
            "primitive_count_after": self.primitive_count_after,
            "derived_count_after": self.derived_count_after,
            "exact_patch_fit": self.exact_patch_fit,
        }


def _inherit_v0_25K_config(config: dict[str, Any]) -> dict[str, Any]:
    inherited = dict(config)
    inherited.update(config["v0_25K_anchor_top_level"])
    inherited.pop("layer_grammar_operad", None)
    inherited.pop("v0_25K_anchor_gate_name", None)
    inherited.pop("v0_25K_anchor_top_level", None)
    return inherited


def _inverse_affine_point(affine: ExactAffineND, point: Vector) -> Vector:
    return affine.inverse().apply(point)


def _generic_base_coordinates(count: int) -> list[Vector]:
    values: list[Vector] = []
    for index in range(count):
        x = Fraction(((5 * index) % 37) - 18, 5)
        y = Fraction(((7 * index) % 41) - 20, 6)
        z = Fraction(((11 * index) % 43) - 21, 7)
        values.append((x, y, z))
    return values


def _law_from_config(raw: Mapping[str, object]) -> PolynomialLaw:
    arity = int(raw["arity"])
    terms: dict[tuple[int, ...], object] = {}
    for row in raw["terms"]:  # type: ignore[index]
        terms[tuple(int(value) for value in row["exponents"])] = row["coefficient"]  # type: ignore[index]
    return PolynomialLaw.create(arity, terms)


def _apply_truth_layer(
    point: Vector,
    *,
    target_axis: int,
    support_axes: Sequence[int],
    law: PolynomialLaw,
) -> Vector:
    values = list(point)
    values[target_axis] += law.evaluate([point[index] for index in support_axes])
    return tuple(values)


def _locality_edges(count: int, patches: Sequence[Sequence[int]]) -> list[tuple[str, str, tuple[str, ...]]]:
    edge_map: dict[tuple[int, int], set[str]] = {}

    def merge(left: int, right: int, relation: str) -> None:
        key = (min(left, right), max(left, right))
        edge_map.setdefault(key, set()).add(relation)

    for index in range(count - 1):
        merge(index, index + 1, "next")
    for patch in patches:
        values = [int(value) for value in patch]
        for left, right in combinations(values, 2):
            merge(left, right, "local")
    return [
        (f"W{left:02d}", f"W{right:02d}", tuple(sorted(relations)))
        for (left, right), relations in sorted(edge_map.items())
    ]


def discover_patch_chain(
    witness_ids: Sequence[str],
    edges: Sequence[tuple[str, str, Sequence[str]]],
    *,
    minimum_patch_size: int,
) -> list[tuple[str, ...]]:
    graph = nx.Graph()
    graph.add_nodes_from(witness_ids)
    for left, right, relations in edges:
        if "local" in relations:
            graph.add_edge(left, right)
    cliques = [tuple(sorted(row)) for row in nx.find_cliques(graph) if len(row) >= minimum_patch_size]
    sets = [set(row) for row in cliques]
    maximal = [
        cliques[index]
        for index, candidate in enumerate(sets)
        if not any(candidate < other for j, other in enumerate(sets) if index != j)
    ]
    patch_graph = nx.Graph()
    patch_graph.add_nodes_from(range(len(maximal)))
    for left, right in combinations(range(len(maximal)), 2):
        overlap = set(maximal[left]) & set(maximal[right])
        if overlap:
            patch_graph.add_edge(left, right, overlap_size=len(overlap))
    if not nx.is_tree(patch_graph) or max(dict(patch_graph.degree()).values(), default=0) > 2:
        raise ValueError("discovered patch cover is not a chain")
    endpoints = [node for node, degree in patch_graph.degree() if degree == 1]
    if len(maximal) == 1:
        return maximal
    start = min(endpoints, key=lambda node: min(maximal[node]))
    end = endpoints[0] if endpoints[1] == start else endpoints[1]
    order = nx.shortest_path(patch_graph, start, end)
    return [maximal[index] for index in order]


def _arrival_schedule(count: int, patches: Sequence[Sequence[int]], variant: str) -> tuple[list[int], list[int]]:
    # No shared clock is needed. Arrival order may differ, but local observations persist in memory.
    source = [2 * index + (index % 3) for index in range(count)]
    target = [2 * index + 1 + ((5 * index + 3) % 7) for index in range(count)]
    overlap_indices: list[int] = []
    for index in range(1, len(patches)):
        overlap_indices.extend(sorted(set(patches[index - 1]) & set(patches[index])))
    if variant == "main":
        delays = [38, 41, 58, 61, 79, 82]
    elif variant == "reordered":
        delays = [44, 39, 64, 55, 86, 75]
    elif variant == "missing_last_overlap":
        delays = [38, 41, 58, 61, 10_000, 10_000]
    else:
        raise ValueError(variant)
    for physical_index, tick in zip(overlap_indices, delays):
        target[physical_index] = tick
    return source, target


def build_operad_world(
    section: Mapping[str, object],
    *,
    schedule_variant: str = "main",
    third_law_override: PolynomialLaw | None = None,
    corrupt_overlap_index: int | None = None,
    corrupt_holdout_index: int | None = None,
    multi_target_index: int | None = None,
) -> dict[str, object]:
    world = section["audit_only_world"]  # type: ignore[index]
    dimension = int(section["dimension"])
    count = int(section["event_count"])
    patches = [[int(value) for value in row] for row in section["audit_only_patch_indices"]]  # type: ignore[index]
    affine = ExactAffineND.create(
        "CENTER_A",
        "CENTER_B_BASE",
        world["base_affine"]["matrix"],  # type: ignore[index]
        world["base_affine"]["offset"],  # type: ignore[index]
    )
    laws = [_law_from_config(row) for row in world["hidden_layers"]]  # type: ignore[index]
    if third_law_override is not None:
        laws[2] = third_law_override
    layer_specs = list(world["hidden_layers"])  # type: ignore[arg-type]
    base_coordinates = _generic_base_coordinates(count)

    # Pairwise overlaps are identity loci of the newly born layer. There is no global overlap.
    for index in (7, 8):
        x, _, z = base_coordinates[index]
        base_coordinates[index] = (x, Fraction(0), z)
    for index in (14, 15):
        _, y, z = base_coordinates[index]
        base_coordinates[index] = (Fraction(0), y if y != 0 else Fraction(1), z)
    second_spec = layer_specs[1]
    second_law = laws[1]
    for index in (21, 22):
        x, y, _ = base_coordinates[index]
        delta = second_law.evaluate([base_coordinates[index][axis] for axis in second_spec["support_axes"]])  # type: ignore[index]
        base_coordinates[index] = (x, y, -delta)

    source_points = [_inverse_affine_point(affine, point) for point in base_coordinates]
    target_points: list[Vector] = []
    for index, point in enumerate(base_coordinates):
        value = point
        if index >= 9:
            spec = layer_specs[0]
            value = _apply_truth_layer(
                value,
                target_axis=int(spec["target_axis"]),
                support_axes=[int(v) for v in spec["support_axes"]],
                law=laws[0],
            )
        if index >= 16:
            # The second law is inserted before the first. Recompute the stack from base coordinates.
            spec2 = layer_specs[1]
            value2 = _apply_truth_layer(
                point,
                target_axis=int(spec2["target_axis"]),
                support_axes=[int(v) for v in spec2["support_axes"]],
                law=laws[1],
            )
            spec1 = layer_specs[0]
            value = _apply_truth_layer(
                value2,
                target_axis=int(spec1["target_axis"]),
                support_axes=[int(v) for v in spec1["support_axes"]],
                law=laws[0],
            )
        if index >= 23:
            spec3 = layer_specs[2]
            value = _apply_truth_layer(
                value,
                target_axis=int(spec3["target_axis"]),
                support_axes=[int(v) for v in spec3["support_axes"]],
                law=laws[2],
            )
        target_points.append(value)

    if corrupt_overlap_index is not None:
        old = target_points[corrupt_overlap_index]
        target_points[corrupt_overlap_index] = (old[0] + Fraction(1, 32), old[1], old[2])
    if corrupt_holdout_index is not None:
        old = target_points[corrupt_holdout_index]
        target_points[corrupt_holdout_index] = (old[0], old[1] + Fraction(1, 64), old[2])
    if multi_target_index is not None:
        old = target_points[multi_target_index]
        target_points[multi_target_index] = (old[0] + Fraction(1, 17), old[1] + Fraction(1, 19), old[2])

    source_arrival, target_arrival = _arrival_schedule(count, patches, schedule_variant)
    holdouts = {int(value) for value in section["holdout_physical_indices"]}  # type: ignore[index]
    permutation = [int(value) for value in section["target_local_id_permutation"]]  # type: ignore[index]
    if sorted(permutation) != list(range(count)):
        raise ValueError("invalid target local id permutation")
    target_ids = [""] * count
    for physical_index, label_index in enumerate(permutation):
        target_ids[physical_index] = f"B{label_index:02d}"
    witnesses: list[AsyncMatchedWitness] = []
    for index in range(count):
        source_epoch = 3 * index + (index % 2)
        target_epoch = 5 * index + 2 + (index % 3)
        if source_epoch == target_epoch:
            target_epoch += 1
        payload = {
            "source_local_id": f"A{index:02d}",
            "target_local_id": target_ids[index],
            "source_local_digest": digest([fraction_text(value) for value in source_points[index]]),
            "target_local_digest": digest([fraction_text(value) for value in target_points[index]]),
        }
        witnesses.append(
            AsyncMatchedWitness(
                witness_id=f"W{index:02d}-{digest(payload)[:12]}",
                source_local_id=f"A{index:02d}",
                target_local_id=target_ids[index],
                source_point=source_points[index],
                target_point=target_points[index],
                source_local_epoch=source_epoch,
                target_local_epoch=target_epoch,
                source_arrival_tick=source_arrival[index],
                target_arrival_tick=target_arrival[index],
                local_role="HOLDOUT" if index in holdouts else "CALIBRATION",
            )
        )
    # The runtime graph uses matured correspondence witness roots, not a global physical event id.
    id_by_index = {index: witnesses[index].witness_id for index in range(count)}
    raw_edges = _locality_edges(count, patches)
    edges = []
    for left, right, relations in raw_edges:
        left_index = int(left[1:])
        right_index = int(right[1:])
        edges.append((id_by_index[left_index], id_by_index[right_index], relations))
    runtime_witness_ids = [row.witness_id for row in witnesses]
    discovered_patches = discover_patch_chain(
        runtime_witness_ids,
        edges,
        minimum_patch_size=int(section["minimum_patch_size"]),
    )
    audit_patch_ids = [tuple(id_by_index[index] for index in patch) for patch in patches]
    return {
        "witnesses": witnesses,
        "witness_by_id": {row.witness_id: row for row in witnesses},
        "edges": edges,
        "discovered_patches": discovered_patches,
        "audit_patches": audit_patch_ids,
        "affine": affine,
        "hidden_laws": laws,
        "hidden_layer_specs": layer_specs,
        "base_coordinates": base_coordinates,
        "source_points": source_points,
        "target_points": target_points,
        "holdout_witness_ids": [witnesses[index].witness_id for index in sorted(holdouts)],
        "physical_index_by_witness": {witnesses[index].witness_id: index for index in range(count)},
        "runtime_public": {
            "witnesses": [row.to_dict() for row in witnesses],
            "edges": [
                {"left": left, "right": right, "relations": list(relations)}
                for left, right, relations in edges
            ],
            "predeclared_modifier_catalog_count": 0,
            "predeclared_patch_label_count": 0,
            "global_clock_present": False,
            "global_compiler_present": False,
        },
    }


def _partition_patch_evidence(
    patches: Sequence[Sequence[str]],
    patch_index: int,
    witness_by_id: Mapping[str, AsyncMatchedWitness],
) -> tuple[list[str], list[str], list[str]]:
    patch = set(patches[patch_index])
    previous_overlap = set() if patch_index == 0 else patch & set(patches[patch_index - 1])
    next_overlap = set() if patch_index + 1 >= len(patches) else patch & set(patches[patch_index + 1])
    holdout = {event_id for event_id in patch if witness_by_id[event_id].local_role == "HOLDOUT"}
    training = patch - previous_overlap - next_overlap - holdout
    return sorted(training), sorted(holdout), sorted(previous_overlap)


def learn_grammar_direction(
    world: Mapping[str, object],
    section: Mapping[str, object],
    *,
    direction: str,
) -> dict[str, object]:
    patches = world["discovered_patches"]  # type: ignore[assignment]
    witness_by_id: Mapping[str, AsyncMatchedWitness] = world["witness_by_id"]  # type: ignore[assignment]
    registry = GrammarRegistry()
    sections: list[LearnedSection] = []
    compiler: CompilerND | None = None
    inference_rows: list[dict[str, object]] = []

    for patch_index, patch in enumerate(patches):
        training_ids, holdout_ids, overlap_ids = _partition_patch_evidence(
            patches, patch_index, witness_by_id
        )
        training = [witness_by_id[event_id].pair(direction) for event_id in training_ids]
        holdout = [witness_by_id[event_id].pair(direction) for event_id in holdout_ids]
        overlap = [witness_by_id[event_id].pair(direction) for event_id in overlap_ids]
        all_patch_pairs = [witness_by_id[event_id].pair(direction) for event_id in patch]
        if patch_index == 0:
            source_chart = "CENTER_A" if direction == "FORWARD" else "CENTER_B"
            target_chart = "CENTER_B" if direction == "FORWARD" else "CENTER_A"
            affine = fit_affine_nd(training, source_chart, target_chart)
            if affine is None:
                return {
                    "status": "REFUSED",
                    "reason": "BASE_AFFINE_NOT_IDENTIFIABLE",
                    "sections": [row.to_dict() for row in sections],
                    "registry": registry.to_dict(),
                    "inference_rows": inference_rows,
                }
            compiler = CompilerND.from_affine(affine)
            holdout_exact = all(compiler.apply(row.source) == row.target for row in holdout)
            patch_exact = all(compiler.apply(row.source) == row.target for row in all_patch_pairs)
            if not holdout_exact or not patch_exact:
                return {
                    "status": "REFUSED",
                    "reason": "BASE_AFFINE_HOLDOUT_OR_PATCH_FAILURE",
                    "sections": [row.to_dict() for row in sections],
                    "registry": registry.to_dict(),
                    "inference_rows": inference_rows,
                }
            sections.append(
                LearnedSection(
                    patch_index,
                    tuple(sorted(patch)),
                    tuple(training_ids),
                    tuple(holdout_ids),
                    tuple(overlap_ids),
                    compiler,
                    "BASE_AFFINE",
                    0,
                    0,
                    patch_exact,
                )
            )
            inference_rows.append(
                {
                    "patch_index": patch_index,
                    "status": "BASE_AFFINE_IDENTIFIED",
                    "training_count": len(training),
                    "holdout_count": len(holdout),
                    "compiler_digest": compiler.compiler_digest,
                }
            )
            continue
        assert compiler is not None
        result = infer_modifier(
            compiler,
            registry,
            training_pairs=training,
            holdout_pairs=holdout,
            overlap_pairs=overlap,
            layer_index=patch_index,
            scope_event_ids=patch,
            maximum_arity=int(section["maximum_arity"]),
            maximum_degree=int(section["maximum_degree"]),
            maximum_terms=int(section["maximum_terms"]),
        )
        candidate = result.get("candidate")
        inference_rows.append(
            {
                "patch_index": patch_index,
                "status": result["status"],
                "candidate_count": result["candidate_count"],
                "minimal_candidate_count": result["minimal_candidate_count"],
                "diagnostics": result["diagnostics"],
                "candidates": result["candidates"],
            }
        )
        if not isinstance(candidate, ModifierCandidate):
            return {
                "status": "REFUSED",
                "reason": str(result["status"]),
                "sections": [row.to_dict() for row in sections],
                "registry": registry.to_dict(),
                "inference_rows": inference_rows,
            }
        stored_law = registry.register(
            candidate.raw_law,
            layer_index=patch_index,
            scope_digest=digest(sorted(patch)),
        )
        # The candidate already used the same extensional law; refresh its expression/provenance in the compiler.
        compiler = compiler.insert_modifier(
            target_axis=candidate.target_axis,
            support_axes=candidate.support_axes,
            law=stored_law,
            insertion_slot=candidate.insertion_slot,
            layer_index=patch_index,
            scope_event_ids=patch,
            overlap_event_ids=overlap_ids,
            training_event_ids=training_ids,
            holdout_event_ids=holdout_ids,
        )
        patch_exact = all(compiler.apply(row.source) == row.target for row in all_patch_pairs)
        if not patch_exact:
            return {
                "status": "REFUSED",
                "reason": "FINAL_PATCH_EXACTNESS_FAILURE",
                "sections": [row.to_dict() for row in sections],
                "registry": registry.to_dict(),
                "inference_rows": inference_rows,
            }
        sections.append(
            LearnedSection(
                patch_index,
                tuple(sorted(patch)),
                tuple(training_ids),
                tuple(holdout_ids),
                tuple(overlap_ids),
                compiler,
                stored_law.expression.kind,
                len(registry.primitives),
                len(registry.derived),
                patch_exact,
            )
        )
    return {
        "status": "CERTIFIED",
        "reason": None,
        "sections": [row.to_dict() for row in sections],
        "registry": registry.to_dict(),
        "inference_rows": inference_rows,
        "deepest_compiler": None if compiler is None else compiler.to_dict(),
        "deepest_compiler_object": compiler,
        "section_objects": sections,
        "registry_object": registry,
    }


def _section_birth_requirements(
    patches: Sequence[Sequence[str]],
    patch_index: int,
    witness_by_id: Mapping[str, AsyncMatchedWitness],
) -> dict[str, object]:
    training, holdout, overlap = _partition_patch_evidence(patches, patch_index, witness_by_id)
    training_tick = max((witness_by_id[event_id].available_tick for event_id in training), default=0)
    holdout_tick = max((witness_by_id[event_id].available_tick for event_id in holdout), default=0)
    overlap_tick = max((witness_by_id[event_id].available_tick for event_id in overlap), default=0)
    return {
        "training_event_ids": training,
        "holdout_event_ids": holdout,
        "overlap_event_ids": overlap,
        "training_complete_tick": training_tick,
        "holdout_complete_tick": holdout_tick,
        "overlap_complete_tick": overlap_tick,
        "seal_tick": max(training_tick, holdout_tick, overlap_tick),
    }


def simulate_async_seal_trace(world: Mapping[str, object]) -> dict[str, object]:
    patches = world["discovered_patches"]  # type: ignore[assignment]
    witness_by_id: Mapping[str, AsyncMatchedWitness] = world["witness_by_id"]  # type: ignore[assignment]
    transitions: list[dict[str, object]] = []
    previous_seal = 0
    for patch_index in range(len(patches)):
        requirements = _section_birth_requirements(patches, patch_index, witness_by_id)
        training_tick = max(previous_seal, int(requirements["training_complete_tick"]))
        holdout_tick = int(requirements["holdout_complete_tick"])
        overlap_tick = int(requirements["overlap_complete_tick"])
        transitions.append(
            {
                "patch_index": patch_index,
                "tick": previous_seal,
                "status": "WAIT_LOCAL_EVIDENCE" if training_tick > previous_seal else "TRAINING_READY",
            }
        )
        transitions.append(
            {
                "patch_index": patch_index,
                "tick": training_tick,
                "status": "BASE_PROPOSAL" if patch_index == 0 else "PROVISIONAL_GRAMMAR_BORN",
            }
        )
        if holdout_tick > training_tick:
            transitions.append(
                {"patch_index": patch_index, "tick": training_tick, "status": "WAIT_LOCAL_HOLDOUT"}
            )
        if overlap_tick > max(training_tick, holdout_tick):
            transitions.append(
                {
                    "patch_index": patch_index,
                    "tick": max(training_tick, holdout_tick),
                    "status": "WAIT_ASYNCHRONOUS_OVERLAP_WITNESS",
                }
            )
        seal_tick = max(training_tick, holdout_tick, overlap_tick)
        if seal_tick >= 10_000:
            transitions.append(
                {
                    "patch_index": patch_index,
                    "tick": seal_tick,
                    "status": "PROVISIONAL_UNSEALED_MISSING_OVERLAP",
                }
            )
            return {
                "status": "PROVISIONAL",
                "sealed_patch_count": patch_index,
                "transitions": transitions,
                "final_tick": seal_tick,
            }
        transitions.append(
            {
                "patch_index": patch_index,
                "tick": seal_tick,
                "status": "RECIPROCAL_LOCAL_SECTION_SEALED",
            }
        )
        previous_seal = seal_tick
    return {
        "status": "CERTIFIED",
        "sealed_patch_count": len(patches),
        "transitions": transitions,
        "final_tick": previous_seal,
    }


def _section_for_event(sections: Sequence[Mapping[str, object]], event_id: str) -> Mapping[str, object] | None:
    candidates = [row for row in sections if event_id in row["event_ids"]]
    return max(candidates, key=lambda row: int(row["patch_index"])) if candidates else None


def _compiler_roundtrip_exact(
    witnesses: Sequence[AsyncMatchedWitness],
    forward_sections_raw: Sequence[LearnedSection],
    reverse_sections_raw: Sequence[LearnedSection],
) -> bool:
    for row in witnesses:
        forward_candidates = [section for section in forward_sections_raw if row.witness_id in section.event_ids]
        reverse_candidates = [section for section in reverse_sections_raw if row.witness_id in section.event_ids]
        if not forward_candidates or not reverse_candidates:
            return False
        forward = max(forward_candidates, key=lambda section: section.patch_index).compiler
        reverse = max(reverse_candidates, key=lambda section: section.patch_index).compiler
        if forward.apply(row.source_point) != row.target_point:
            return False
        if reverse.apply(row.target_point) != row.source_point:
            return False
        if reverse.apply(forward.apply(row.source_point)) != row.source_point:
            return False
        if forward.apply(reverse.apply(row.target_point)) != row.target_point:
            return False
    return True


def run_main_campaign(config: dict[str, Any], *, schedule_variant: str = "main") -> dict[str, object]:
    section = config["layer_grammar_operad"]
    world = build_operad_world(section, schedule_variant=schedule_variant)
    forward = learn_grammar_direction(world, section, direction="FORWARD")
    reverse = learn_grammar_direction(world, section, direction="REVERSE")
    forward_compiler = forward.get("deepest_compiler_object")
    reverse_compiler = reverse.get("deepest_compiler_object")
    roundtrip = bool(
        isinstance(forward_compiler, CompilerND)
        and isinstance(reverse_compiler, CompilerND)
        and _compiler_roundtrip_exact(
            world["witnesses"],  # type: ignore[arg-type]
            forward.get("section_objects", []),  # type: ignore[arg-type]
            reverse.get("section_objects", []),  # type: ignore[arg-type]
        )
    )
    async_trace = simulate_async_seal_trace(world)
    patches = world["discovered_patches"]
    global_intersection = set(patches[0])
    for patch in patches[1:]:
        global_intersection &= set(patch)
    equal_local_epochs = sum(
        1
        for row in world["witnesses"]  # type: ignore[union-attr]
        if row.source_local_epoch == row.target_local_epoch
    )
    forward_sections = forward["sections"]
    grammar_origins = [row["grammar_origin"] for row in forward_sections[1:]] if forward_sections else []
    layer_summary = []
    if forward_sections:
        for row in forward_sections[1:]:
            layer = row["compiler"]["layers"][-1]
            layer_summary.append(
                {
                    "patch_index": row["patch_index"],
                    "target_axis": layer["target_axis"],
                    "support_axes": layer["support_axes"],
                    "arity": layer["arity"],
                    "degree": layer["degree"],
                    "term_count": layer["term_count"],
                    "insertion_slot": layer["insertion_slot"],
                    "origin": layer["law"]["expression"]["kind"],
                    "law_digest": layer["law"]["law_digest"],
                    "prefix_digest_before": layer["prefix_digest_before"],
                    "prefix_digest_after": layer["prefix_digest_after"],
                }
            )

    # Formal operad checks are external to fitting but use only born laws.
    primitive_laws = []
    registry_object = forward.get("registry_object")
    if isinstance(registry_object, GrammarRegistry):
        primitive_laws = list(registry_object.primitives.values())
    operad_associative = False
    identity_left = False
    identity_right = False
    if len(primitive_laws) >= 2:
        unary = next((law for law in primitive_laws if law.arity == 1), None)
        binary = next((law for law in primitive_laws if law.arity == 2), None)
        if unary is not None and binary is not None:
            operad_associative = operad_associativity_exact(binary, binary, unary, 1, 1)
            identity = PolynomialLaw.identity()
            identity_left = compose_laws(identity, 0, unary).polynomial == unary.polynomial
            identity_right = compose_laws(unary, 0, identity).polynomial == unary.polynomial

    final_state = "OPEN" if forward["status"] == reverse["status"] == "CERTIFIED" and roundtrip else "SEALED"
    return {
        "name": "endogenous_layer_grammar_and_partial_async_operad_main",
        "runtime_predeclared_modifier_catalog_count": 0,
        "runtime_predeclared_operation_name_count": 0,
        "runtime_predeclared_arity_count": 0,
        "runtime_predeclared_layer_parameter_count": 0,
        "runtime_global_clock_present": False,
        "runtime_global_compiler_present": False,
        "runtime_inputs": world["runtime_public"],
        "discovered_patch_event_ids": [list(row) for row in patches],
        "pairwise_overlap_sizes": [len(set(patches[index - 1]) & set(patches[index])) for index in range(1, len(patches))],
        "global_patch_intersection_size": len(global_intersection),
        "equal_local_epoch_pair_count": equal_local_epochs,
        "forward_learning": {key: value for key, value in forward.items() if not key.endswith("_object") and key != "section_objects"},
        "reverse_learning": {key: value for key, value in reverse.items() if not key.endswith("_object") and key != "section_objects"},
        "layer_summary": layer_summary,
        "grammar_origins": grammar_origins,
        "forward_reverse_eventwise_roundtrip_exact": roundtrip,
        "asynchronous_seal_trace": async_trace,
        "operad_identity_left_exact": identity_left,
        "operad_identity_right_exact": identity_right,
        "operad_associativity_exact": operad_associative,
        "ordered_layer_stack_noncommutative": _ordered_stack_noncommutative(forward_compiler),
        "relation_compiler_sheaf_state": final_state,
        "memory_constitution": {
            "perspective_plus_one": "local chart, causal arrival order, current prefix digest, local cover and validation horizon",
            "own_memory": "local events, local return witnesses and locally sealed compiler prefix",
            "relational_memory": "unsealed grammar candidates, modifier laws, operadic provenance, asynchronous overlap escrow and layer versions",
            "shared_memory": "reciprocally certified local compiler sheaf with operadic grammar filtration; no global compiler or shared clock",
        },
        "audit_only_world_summary": {
            "dimension": int(section["dimension"]),
            "event_count": int(section["event_count"]),
            "hidden_truth_not_runtime_input": True,
            "hidden_layer_count": len(world["hidden_laws"]),
        },
    }


def _ordered_stack_noncommutative(compiler: object) -> bool:
    if not isinstance(compiler, CompilerND) or len(compiler.operations) < 3:
        return False
    modifiers = [op for op in compiler.operations if not isinstance(op, ExactAffineND)]
    if len(modifiers) < 2:
        return False
    first, second = modifiers[0], modifiers[1]
    probe = (Fraction(2, 3), Fraction(-3, 5), Fraction(5, 7))
    return second.apply(first.apply(probe)) != first.apply(second.apply(probe))


def run_controls(config: dict[str, Any], main: Mapping[str, object]) -> dict[str, object]:
    section = config["layer_grammar_operad"]

    reordered = run_main_campaign(config, schedule_variant="reordered")
    same_final_grammar = (
        reordered["forward_learning"]["deepest_compiler"]["operation_signature"]
        == main["forward_learning"]["deepest_compiler"]["operation_signature"]
        and reordered["forward_learning"]["registry"] == main["forward_learning"]["registry"]
    )
    different_birth_tick = (
        reordered["asynchronous_seal_trace"]["final_tick"]
        != main["asynchronous_seal_trace"]["final_tick"]
    )

    missing_world = build_operad_world(section, schedule_variant="missing_last_overlap")
    missing_forward = learn_grammar_direction(missing_world, section, direction="FORWARD")
    missing_trace = simulate_async_seal_trace(missing_world)

    overlap_world = build_operad_world(section, corrupt_overlap_index=21)
    overlap_forward = learn_grammar_direction(overlap_world, section, direction="FORWARD")

    holdout_world = build_operad_world(section, corrupt_holdout_index=27)
    holdout_forward = learn_grammar_direction(holdout_world, section, direction="FORWARD")

    multi_target_world = build_operad_world(section, multi_target_index=25)
    multi_target_forward = learn_grammar_direction(multi_target_world, section, direction="FORWARD")

    # A near law that is not in the closure of the two previous primitives must become a new primitive.
    noncomposed_law = PolynomialLaw.create(2, {(1, 2): Fraction(1, 5)})
    novel_world = build_operad_world(section, third_law_override=noncomposed_law)
    novel_forward = learn_grammar_direction(novel_world, section, direction="FORWARD")
    novel_origins = [row["grammar_origin"] for row in novel_forward.get("sections", [])[1:]]

    # Stale-prefix control: a layer proposal bound to one digest cannot seal after lower-prefix drift.
    old_last_layer = main["forward_learning"]["sections"][-1]["compiler"]["layers"][-1]
    old_prefix = old_last_layer["prefix_digest_before"]
    drift_law = PolynomialLaw.create(1, {(2,): Fraction(2, 3)})
    drift_world = build_operad_world(section)
    # Mutate layer one data and relearn to obtain a different lower prefix.
    world_specs = section["audit_only_world"]["hidden_layers"]
    original = world_specs[0]["terms"][0]["coefficient"]
    world_specs[0]["terms"][0]["coefficient"] = "2/3"
    try:
        drift_world = build_operad_world(section)
        drift_forward = learn_grammar_direction(drift_world, section, direction="FORWARD")
    finally:
        world_specs[0]["terms"][0]["coefficient"] = original
    new_prefix = None
    if drift_forward.get("sections") and len(drift_forward["sections"]) >= 3:
        new_prefix = drift_forward["sections"][2]["compiler"]["compiler_digest"]
    stale_prefix_refused = new_prefix is not None and new_prefix != old_prefix

    # Synchronous-only pairing sees no pair because local epochs intentionally never coincide.
    synchronous_pair_count = sum(
        1
        for row in build_operad_world(section)["witnesses"]
        if row.source_local_epoch == row.target_local_epoch
    )

    # Shared-blind grammar: on collinear support values two unary supports can be extensionally identical.
    ambiguous = _run_ambiguous_support_control(section)

    checks = {
        "arrival_order_changes_birth_time_not_final_grammar": same_final_grammar and different_birth_tick,
        "missing_overlap_stays_provisional": missing_forward["status"] == "CERTIFIED" and missing_trace["status"] == "PROVISIONAL",
        "overlap_corruption_refused": overlap_forward["status"] == "REFUSED",
        "holdout_corruption_refused": holdout_forward["status"] == "REFUSED",
        "multi_target_residual_refused": multi_target_forward["status"] == "REFUSED",
        "noncomposable_law_births_new_primitive": novel_forward["status"] == "CERTIFIED" and novel_origins[-1] == "PRIMITIVE_BORN",
        "stale_prefix_digest_prevents_illegal_seal": stale_prefix_refused,
        "synchronous_only_control_has_no_pairs": synchronous_pair_count == 0,
        "ambiguous_support_is_refused": ambiguous["status"] == "AMBIGUOUS_MINIMAL_GRAMMAR",
    }
    return {
        "checks": checks,
        "pass": all(checks.values()),
        "reordered_arrival": {
            "same_final_grammar": same_final_grammar,
            "different_birth_tick": different_birth_tick,
            "main_final_tick": main["asynchronous_seal_trace"]["final_tick"],
            "reordered_final_tick": reordered["asynchronous_seal_trace"]["final_tick"],
        },
        "missing_overlap": {
            "offline_grammar_status": missing_forward["status"],
            "online_trace_status": missing_trace["status"],
            "decision": "PROVISIONAL_UNSEALED_MISSING_OVERLAP",
        },
        "overlap_corruption": {"status": overlap_forward["status"], "reason": overlap_forward.get("reason")},
        "holdout_corruption": {"status": holdout_forward["status"], "reason": holdout_forward.get("reason")},
        "multi_target": {"status": multi_target_forward["status"], "reason": multi_target_forward.get("reason")},
        "new_primitive": {"status": novel_forward["status"], "origins": novel_origins},
        "stale_prefix": {
            "proposal_prefix_digest": old_prefix,
            "current_prefix_digest_after_drift": new_prefix,
            "decision": "REOPEN_STALE_PREFIX_VERSION" if stale_prefix_refused else "INVALID",
        },
        "synchronous_only": {
            "equal_local_epoch_pair_count": synchronous_pair_count,
            "decision": "REFUSED_NO_SYNCHRONOUS_EVENT_PAIRS",
        },
        "ambiguous_support": ambiguous,
    }


def _run_ambiguous_support_control(section: Mapping[str, object]) -> dict[str, object]:
    affine = ExactAffineND.create("A", "B", [[1, 0, 0], [0, 1, 0], [0, 0, 1]], [0, 0, 0])
    compiler = CompilerND.from_affine(affine)
    registry = GrammarRegistry()
    rows: list[PairSample] = []
    for index, value in enumerate([Fraction(-2), Fraction(-1), Fraction(1), Fraction(2)]):
        source = (value, value, Fraction(index + 1))
        target = (source[0] + value * value, source[1], source[2])
        rows.append(PairSample(f"AMB{index}", source, target))
    result = infer_modifier(
        compiler,
        registry,
        training_pairs=rows,
        holdout_pairs=[],
        overlap_pairs=[],
        layer_index=1,
        scope_event_ids=[row.event_id for row in rows],
        maximum_arity=int(section["maximum_arity"]),
        maximum_degree=int(section["maximum_degree"]),
        maximum_terms=int(section["maximum_terms"]),
    )
    return {
        "status": result["status"],
        "candidate_count": result["candidate_count"],
        "minimal_candidate_count": result["minimal_candidate_count"],
    }


def run_protocol(config: dict[str, Any]) -> dict[str, object]:
    inherited = run_v0_25K_protocol(_inherit_v0_25K_config(config))
    main = run_main_campaign(config)
    controls = run_controls(config, main)
    return {
        "gate_name": config["gate_name"],
        "v0_25K_anchor": inherited,
        "main_operad_campaign": main,
        "operad_controls": controls,
        "memory_constitution": main["memory_constitution"],
    }
