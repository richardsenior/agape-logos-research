"""Immutable domain model for CoNLL-U induction."""
from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from fractions import Fraction
from typing import Iterable


class Status(StrEnum):
    PASS = "PASS"
    ROUTE = "ROUTE"
    BLOCK = "BLOCK"


@dataclass(frozen=True, order=True)
class LexemeKey:
    lemma: str
    upos: str

    @property
    def canonical(self) -> str:
        return f"{self.lemma}::{self.upos}"


@dataclass(frozen=True)
class Token:
    id: int
    form: str
    lemma: str
    upos: str
    xpos: str
    feats: tuple[tuple[str, str], ...]
    head: int
    deprel: str
    deps: str
    misc: str

    @property
    def key(self) -> LexemeKey:
        return LexemeKey(self.lemma, self.upos)


@dataclass(frozen=True)
class Sentence:
    metadata: tuple[tuple[str, str], ...]
    tokens: tuple[Token, ...]

    @property
    def sent_id(self) -> str:
        meta = dict(self.metadata)
        return meta.get("sent_id", "")

    @property
    def text(self) -> str:
        meta = dict(self.metadata)
        return meta.get("text", "")

    def token_by_id(self, token_id: int) -> Token | None:
        if token_id == 0:
            return None
        for token in self.tokens:
            if token.id == token_id:
                return token
        return None

    def children_of(self, head_id: int) -> tuple[Token, ...]:
        return tuple(token for token in self.tokens if token.head == head_id)


@dataclass(frozen=True)
class CorpusStats:
    sentences: int
    syntactic_words: int
    unique_lexeme_keys: int
    roots: int
    malformed_sentences: int = 0


@dataclass(frozen=True)
class DependencyProfile:
    key: LexemeKey
    occurrences: int
    structural: tuple[tuple[str, int], ...]
    lexical_roles: tuple[tuple[str, int], ...]
    adjacency: tuple[tuple[str, int], ...]
    morphology: tuple[tuple[str, int], ...]

    def channel(self, name: str) -> tuple[tuple[str, int], ...]:
        channels = {
            "structural": self.structural,
            "lexical_roles": self.lexical_roles,
            "adjacency": self.adjacency,
            "morphology": self.morphology,
        }
        try:
            return channels[name]
        except KeyError as exc:
            raise ValueError(f"unknown profile channel: {name}") from exc


@dataclass(frozen=True)
class RankRecord:
    query: LexemeKey
    occurrences: int
    candidates: int
    greater_scores: int
    tied_scores: int
    score: Fraction

    @property
    def best_rank(self) -> int:
        return self.greater_scores + 1

    @property
    def worst_rank(self) -> int:
        return self.greater_scores + self.tied_scores

    @property
    def unique_top1(self) -> bool:
        return self.best_rank == 1 and self.worst_rank == 1

    @property
    def tied_top1(self) -> bool:
        return self.best_rank == 1

    @property
    def reciprocal_rank_interval(self) -> tuple[Fraction, Fraction]:
        return Fraction(1, self.worst_rank), Fraction(1, self.best_rank)


@dataclass(frozen=True)
class EvaluationSummary:
    channel: str
    query_keys: int
    holdout_keys: int
    candidate_keys: int
    holdout_occurrences: int
    evaluated_occurrences: int
    unique_top1: int
    tied_top1: int
    mrr_lower: Fraction
    mrr_upper: Fraction
    records: tuple[RankRecord, ...]

    @property
    def key_coverage(self) -> Fraction:
        return Fraction(self.query_keys, self.holdout_keys) if self.holdout_keys else Fraction()

    @property
    def occurrence_coverage(self) -> Fraction:
        return (
            Fraction(self.evaluated_occurrences, self.holdout_occurrences)
            if self.holdout_occurrences
            else Fraction()
        )

    @property
    def status(self) -> Status:
        if self.query_keys == 0:
            return Status.BLOCK
        if self.unique_top1 == self.query_keys:
            return Status.PASS
        return Status.ROUTE


def freeze_counts(items: Iterable[tuple[str, int]]) -> tuple[tuple[str, int], ...]:
    return tuple(sorted(((str(key), int(value)) for key, value in items if value), key=lambda item: item[0]))
