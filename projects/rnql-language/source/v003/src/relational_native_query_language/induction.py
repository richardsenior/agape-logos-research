"""Unsupervised, count-exact induction of relation modes from text.

The model can rank lexical candidates by structural behaviour. It deliberately
cannot prove that a latent axis has an intrinsic natural-language name: corpus
axes are gauge-permutable and require an external typed operator for alignment.
"""
from __future__ import annotations

from fractions import Fraction
from typing import Callable

from .corpus import RelationalCorpus
from .model import AliasCandidate, WordProfile


def _eligible(profile: WordProfile) -> bool:
    return profile.frequency >= 2 and profile.document_frequency >= 2


def directional_score(profile: WordProfile) -> Fraction:
    return profile.directionality * profile.context_types * profile.document_frequency


def mediating_score(profile: WordProfile) -> Fraction:
    total = profile.left_total + profile.right_total
    balance = Fraction(
        total - abs(profile.left_total - profile.right_total),
        total,
    ) if total else Fraction(0)
    return profile.bridge_density * balance * profile.context_types * profile.document_frequency


def persistent_score(profile: WordProfile) -> Fraction:
    return profile.cross_split_stability * profile.document_frequency * profile.frequency


MODE_SCORERS: dict[str, Callable[[WordProfile], Fraction]] = {
    "DIRECTIONAL_DIFFERENCE": directional_score,
    "BETWEEN_RETURN": mediating_score,
    "PERSISTENT_IMPRINT": persistent_score,
    "CONTEXTUAL_READBACK": persistent_score,
    "NONCOMMUTATIVE_SEQUENCE": directional_score,
    "CONTEXTUAL_DEPTH": mediating_score,
}


def rank_mode(corpus: RelationalCorpus, structural_role: str, limit: int = 20) -> tuple[AliasCandidate, ...]:
    scorer = MODE_SCORERS[structural_role]
    candidates: list[AliasCandidate] = []
    for word in corpus.vocabulary:
        profile = corpus.profile(word)
        if profile is None or not _eligible(profile):
            continue
        score = scorer(profile)
        candidates.append(
            AliasCandidate(
                word=word,
                score=score,
                frequency=profile.frequency,
                document_frequency=profile.document_frequency,
                evidence_count=min(profile.frequency, 5),
            )
        )
    candidates.sort(
        key=lambda item: (
            -item.score,
            -item.document_frequency,
            -item.frequency,
            item.word,
        )
    )
    return tuple(candidates[:limit])


def rank_of_word(corpus: RelationalCorpus, structural_role: str, word: str) -> int | None:
    scorer = MODE_SCORERS[structural_role]
    ranked: list[tuple[Fraction, int, int, str]] = []
    for candidate_word in corpus.vocabulary:
        profile = corpus.profile(candidate_word)
        if profile is None or not _eligible(profile):
            continue
        ranked.append((scorer(profile), profile.document_frequency, profile.frequency, candidate_word))
    ranked.sort(key=lambda item: (-item[0], -item[1], -item[2], item[3]))
    for index, item in enumerate(ranked, 1):
        if item[3] == word:
            return index
    return None


def candidate_report(corpus: RelationalCorpus, structural_role: str, limit: int = 12) -> dict[str, object]:
    candidates = rank_mode(corpus, structural_role, limit)
    return {
        "structural_role": structural_role,
        "decision": "ROUTE",
        "reason": (
            "The corpus determines relational profiles and rankings, but not the "
            "intrinsic name or orientation of a latent axis. A typed operator is "
            "required to fix that gauge."
        ),
        "candidates": [
            {
                "word": candidate.word,
                "score": [candidate.score.numerator, candidate.score.denominator],
                "frequency": candidate.frequency,
                "document_frequency": candidate.document_frequency,
            }
            for candidate in candidates
        ],
    }
