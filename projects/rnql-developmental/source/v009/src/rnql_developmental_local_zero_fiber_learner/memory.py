"""Describe how one minimal relation accumulates contextual reflections."""
from __future__ import annotations

from collections import Counter

from .atlas import coordinate_delta
from .model import LearnedModel, TransitionRecord


def build_relation_memory(
    model: LearnedModel,
    records: tuple[TransitionRecord, ...],
) -> dict[str, object]:
    parent_id = model.split.split_parent_id
    if parent_id is None:
        return {"status": "ROUTE", "reason": "NO_SPLIT_PARENT"}
    parent = next(item for item in model.split.coarse_actions if item.action_id == parent_id)
    observation_to_cluster = dict(model.quotient.observation_to_cluster)
    coordinates = dict(model.atlas.coordinates)
    lengths = tuple(item.order for item in model.atlas.action_orders)
    episode_by_id = {item.episode_id: item for item in model.segmentation.episodes}

    occurrences: list[dict[str, object]] = []
    seen: set[tuple[object, ...]] = set()
    growth: list[dict[str, int]] = []
    checkpoints = {1, 5, 10}
    duration_counts: Counter[int] = Counter()
    margin_counts: Counter[int] = Counter()
    for record in records:
        if record.coarse_signature != parent.signature:
            continue
        source = coordinates[observation_to_cluster[record.before.observation_id]]
        target = coordinates[observation_to_cluster[record.after.observation_id]]
        delta = coordinate_delta(source, target, lengths)
        episode = episode_by_id[record.record_id]
        context = (
            source[1:],
            delta,
            episode.sample_count,
            episode.zero_cell.tangent_direction,
            episode.zero_cell.energy_margin,
        )
        seen.add(context)
        duration_counts[episode.sample_count] += 1
        margin_counts[episode.zero_cell.energy_margin] += 1
        occurrences.append(
            {
                "record_id": record.record_id,
                "source_coordinate": source,
                "target_coordinate": target,
                "delta": delta,
                "local_zero_frame_id": episode.zero_cell.local_frame_id,
                "local_zero_tick": episode.zero_cell.anchor_tick,
                "energy_margin": episode.zero_cell.energy_margin,
                "duration_samples": episode.sample_count,
            }
        )
        count = len(occurrences)
        if count in checkpoints:
            growth.append({"occurrences": count, "distinct_reflections": len(seen)})
    growth.append({"occurrences": len(occurrences), "distinct_reflections": len(seen)})

    return {
        "status": "PASS",
        "core_relation": {
            "coarse_action_id": parent.action_id,
            "signed_curvature_word": parent.signature,
            "topological_effects": tuple(sorted({tuple(item["delta"]) for item in occurrences})),
        },
        "memory_growth": tuple(growth),
        "occurrence_count": len(occurrences),
        "distinct_reflection_count": len(seen),
        "distinct_local_zero_frames": len({item["local_zero_frame_id"] for item in occurrences}),
        "duration_distribution": tuple(sorted(duration_counts.items())),
        "energy_margin_distribution": tuple(sorted(margin_counts.items())),
        "three_faces": {
            "topological": {
                "curvature_word": parent.signature,
                "predictive_returns": model.split.split_periods,
                "contextual_deltas": tuple(rule.delta for rule in model.contextual_action.rules),
            },
            "spectral_temporal": {
                "duration_values": tuple(sorted(duration_counts)),
                "energy_margin_values": tuple(sorted(margin_counts)),
                "local_zero_definition": "unique transverse sign reversal of discrete motor-energy current",
            },
            "causal_contextual": {
                "context_axis": model.contextual_action.rules[0].coordinate_axis,
                "rules": model.contextual_action.rules,
                "direct_experience_count": len(occurrences),
            },
        },
        "occurrences": tuple(occurrences),
        "interpretation": (
            "THE_RELATION_CORE_REMAINS_FIXED_WHILE_ITS_APPEND_ONLY_MEMORY_ACCUMULATES_"
            "DISTINCT_CONTEXTUAL_REFLECTIONS_AND_LOCAL_ZERO_FRAMES"
        ),
    }


__all__ = ["build_relation_memory"]
