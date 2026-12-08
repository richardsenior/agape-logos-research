"""Exact cross-corpus retrieval and tie-aware metrics.

The implementation stays entirely in integer/Fraction arithmetic.  Histograms
are normalized conceptually, but pairwise intersections are evaluated by
cross multiplication so a full corpus run does not allocate one Fraction per
feature and candidate.
"""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from typing import Iterable, Mapping

from .model import DependencyProfile, EvaluationSummary, LexemeKey, RankRecord

PreparedHistogram = tuple[dict[str, int], int]


def _prepare(items: Iterable[tuple[str, int]]) -> PreparedHistogram:
    counts = {str(key): int(value) for key, value in items if int(value) > 0}
    return counts, sum(counts.values())


def _prepared_intersection(left: PreparedHistogram, right: PreparedHistogram) -> Fraction:
    left_counts, left_total = left
    right_counts, right_total = right
    if left_total <= 0 or right_total <= 0:
        return Fraction()
    # min(a/A, b/B) = min(aB, bA)/(AB).  Features absent from either
    # histogram contribute zero, so only the sparse intersection is visited.
    numerator = sum(
        min(left_counts[key] * right_total, right_counts[key] * left_total)
        for key in left_counts.keys() & right_counts.keys()
    )
    return Fraction(numerator, left_total * right_total)


def histogram_intersection(
    left: Iterable[tuple[str, int]],
    right: Iterable[tuple[str, int]],
) -> Fraction:
    return _prepared_intersection(_prepare(left), _prepare(right))


def _rank_prepared(
    query: DependencyProfile,
    eligible_keys: tuple[LexemeKey, ...],
    prepared_candidates: Mapping[LexemeKey, PreparedHistogram],
    *,
    channel: str,
) -> RankRecord | None:
    if query.key not in prepared_candidates or query.key not in eligible_keys:
        return None
    query_histogram = _prepare(query.channel(channel))
    scores = {
        key: _prepared_intersection(query_histogram, prepared_candidates[key])
        for key in eligible_keys
    }
    true_score = scores[query.key]
    greater = sum(score > true_score for score in scores.values())
    tied = sum(score == true_score for score in scores.values())
    return RankRecord(
        query=query.key,
        occurrences=query.occurrences,
        candidates=len(scores),
        greater_scores=greater,
        tied_scores=tied,
        score=true_score,
    )


def rank_query(
    query: DependencyProfile,
    candidates: Mapping[LexemeKey, DependencyProfile],
    *,
    channel: str,
    same_upos_only: bool = True,
) -> RankRecord | None:
    eligible_keys = tuple(
        key
        for key in sorted(candidates)
        if not same_upos_only or key.upos == query.key.upos
    )
    prepared = {
        key: _prepare(candidates[key].channel(channel))
        for key in eligible_keys
    }
    return _rank_prepared(
        query,
        eligible_keys,
        prepared,
        channel=channel,
    )


def evaluate_retrieval(
    train_profiles: Mapping[LexemeKey, DependencyProfile],
    query_profiles: Mapping[LexemeKey, DependencyProfile],
    *,
    channel: str,
    same_upos_only: bool = True,
    shared_keys_only: bool = True,
) -> EvaluationSummary:
    # The preregistered candidate universe consists of identities observable in
    # both splits. This is a closed-vocabulary transfer test, not open-vocabulary
    # word induction. Key and occurrence coverage are therefore always exposed.
    candidate_pool = (
        {key: train_profiles[key] for key in train_profiles.keys() & query_profiles.keys()}
        if shared_keys_only
        else dict(train_profiles)
    )
    prepared = {
        key: _prepare(profile.channel(channel))
        for key, profile in candidate_pool.items()
    }
    by_upos: dict[str, list[LexemeKey]] = defaultdict(list)
    for key in sorted(candidate_pool):
        by_upos[key.upos].append(key)
    all_keys = tuple(sorted(candidate_pool))

    rows: list[RankRecord] = []
    for key in sorted(query_profiles):
        eligible_keys = tuple(by_upos.get(key.upos, ())) if same_upos_only else all_keys
        record = _rank_prepared(
            query_profiles[key],
            eligible_keys,
            prepared,
            channel=channel,
        )
        if record is not None:
            rows.append(record)
    records = tuple(rows)
    if records:
        lower = sum((record.reciprocal_rank_interval[0] for record in records), Fraction()) / len(records)
        upper = sum((record.reciprocal_rank_interval[1] for record in records), Fraction()) / len(records)
    else:
        lower = Fraction()
        upper = Fraction()
    return EvaluationSummary(
        channel=channel,
        query_keys=len(records),
        holdout_keys=len(query_profiles),
        candidate_keys=len(candidate_pool),
        holdout_occurrences=sum(profile.occurrences for profile in query_profiles.values()),
        evaluated_occurrences=sum(record.occurrences for record in records),
        unique_top1=sum(record.unique_top1 for record in records),
        tied_top1=sum(record.tied_top1 for record in records),
        mrr_lower=lower,
        mrr_upper=upper,
        records=records,
    )


def occurrence_bin(value: int) -> str:
    if value == 1:
        return "1"
    if value <= 4:
        return "2-4"
    if value <= 9:
        return "5-9"
    return "10+"


def stratify(summary: EvaluationSummary) -> dict[str, dict[str, int]]:
    result: dict[str, dict[str, int]] = {}
    for label in ("1", "2-4", "5-9", "10+"):
        rows = tuple(record for record in summary.records if occurrence_bin(record.occurrences) == label)
        result[label] = {
            "queries": len(rows),
            "unique_top1": sum(record.unique_top1 for record in rows),
            "tied_top1": sum(record.tied_top1 for record in rows),
        }
    return result
