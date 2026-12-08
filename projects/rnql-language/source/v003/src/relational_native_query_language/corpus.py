"""Source-locked corpus loader and exact relational word statistics."""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from importlib import resources
import json
from pathlib import Path
from typing import Iterable, Iterator

from .model import WordProfile
from .prime_math import CorpusPrimeCodebook


@dataclass(frozen=True, slots=True)
class CorpusRecord:
    record_id: int
    source_id: str
    turn: int
    fragment: int
    tokens: tuple[str, ...]


@dataclass(slots=True)
class _MutableWordStats:
    frequency: int
    documents: set[str]
    left: Counter[str]
    right: Counter[str]
    bridge_pairs: set[tuple[str, str]]

    @classmethod
    def empty(cls) -> "_MutableWordStats":
        return cls(0, set(), Counter(), Counter(), set())


def _data_path(name: str) -> Path:
    return Path(resources.files("relational_native_query_language.data").joinpath(name))


def load_records(path: Path | None = None) -> tuple[CorpusRecord, ...]:
    source = path or _data_path("user_project_relations_10k.jsonl")
    records: list[CorpusRecord] = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        item = json.loads(line)
        records.append(
            CorpusRecord(
                record_id=int(item["record_id"]),
                source_id=str(item["source_id"]),
                turn=int(item["turn"]),
                fragment=int(item["fragment"]),
                tokens=tuple(str(token) for token in item["tokens"]),
            )
        )
    return tuple(records)


def load_manifest(path: Path | None = None) -> dict[str, object]:
    source = path or _data_path("user_project_relations_10k.manifest.json")
    return json.loads(source.read_text(encoding="utf-8"))


def iter_tokens(records: Iterable[CorpusRecord]) -> Iterator[str]:
    for record in records:
        yield from record.tokens


def _simpson_context_overlap(left: Counter[str], right: Counter[str]) -> Fraction:
    keys = set(left) | set(right)
    intersection = sum(min(left[key], right[key]) for key in keys)
    union = sum(max(left[key], right[key]) for key in keys)
    return Fraction(intersection, union) if union else Fraction(0)


class RelationalCorpus:
    """Directed adjacency graph over words, split by source document."""

    def __init__(self, records: tuple[CorpusRecord, ...]) -> None:
        self.records = records
        self._stats: dict[str, _MutableWordStats] = defaultdict(_MutableWordStats.empty)
        self._split_contexts: dict[str, dict[str, Counter[str]]] = {
            "train": defaultdict(Counter),
            "holdout": defaultdict(Counter),
        }
        manifest = load_manifest()
        split = manifest["split"]
        self.train_ids = frozenset(split["train_chat_ids"])
        self.holdout_ids = frozenset(split["holdout_chat_ids"])
        for record in records:
            split_name = "train" if record.source_id in self.train_ids else "holdout"
            tokens = record.tokens
            for index, word in enumerate(tokens):
                stats = self._stats[word]
                stats.frequency += 1
                stats.documents.add(record.source_id)
                if index:
                    neighbour = tokens[index - 1]
                    stats.left[neighbour] += 1
                    self._split_contexts[split_name][word][f"L:{neighbour}"] += 1
                if index + 1 < len(tokens):
                    neighbour = tokens[index + 1]
                    stats.right[neighbour] += 1
                    self._split_contexts[split_name][word][f"R:{neighbour}"] += 1
                if index and index + 1 < len(tokens):
                    stats.bridge_pairs.add((tokens[index - 1], tokens[index + 1]))

        self.codebook = CorpusPrimeCodebook.from_tokens(iter_tokens(records))

    @property
    def vocabulary(self) -> tuple[str, ...]:
        return tuple(sorted(self._stats))

    @property
    def token_count(self) -> int:
        return sum(stats.frequency for stats in self._stats.values())

    def profile(self, word: str) -> WordProfile | None:
        stats = self._stats.get(word)
        if stats is None:
            return None
        left_total = sum(stats.left.values())
        right_total = sum(stats.right.values())
        all_contexts = set(stats.left) | set(stats.right)
        directional_num = sum(abs(stats.left[key] - stats.right[key]) for key in all_contexts)
        directional_den = left_total + right_total
        directionality = Fraction(directional_num, directional_den) if directional_den else Fraction(0)
        bridge_density = Fraction(len(stats.bridge_pairs), stats.frequency) if stats.frequency else Fraction(0)
        stability = _simpson_context_overlap(
            self._split_contexts["train"].get(word, Counter()),
            self._split_contexts["holdout"].get(word, Counter()),
        )
        return WordProfile(
            word=word,
            frequency=stats.frequency,
            document_frequency=len(stats.documents),
            left_total=left_total,
            right_total=right_total,
            context_types=len(all_contexts),
            bridge_pairs=len(stats.bridge_pairs),
            directionality=directionality,
            bridge_density=bridge_density,
            cross_split_stability=stability,
        )

    def evidence(self, word: str, limit: int = 5) -> tuple[dict[str, object], ...]:
        result: list[dict[str, object]] = []
        for record in self.records:
            if word not in record.tokens:
                continue
            positions = tuple(index for index, token in enumerate(record.tokens) if token == word)
            result.append(
                {
                    "source_id": record.source_id,
                    "record_id": record.record_id,
                    "positions": positions,
                    "tokens": record.tokens,
                }
            )
            if len(result) >= limit:
                break
        return tuple(result)
