"""Frozen orientation anchors for RNQL formal operators.

Anchors name already-defined mathematical operations.  They do not cause the
corpus to assign those meanings to prime numbers.  Their only legal role is to
ask whether dependency profiles of candidate aliases remain coherent across
corpora.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from .model import DependencyProfile, LexemeKey, Status
from .profiles import merge_profiles
from .retrieval import histogram_intersection


@dataclass(frozen=True)
class AnchorSpec:
    operator_id: str
    prime: int
    canonical_lemmas: tuple[str, ...]
    candidate_aliases: tuple[str, ...]
    allowed_upos: tuple[str, ...]


@dataclass(frozen=True)
class AnchorDiagnostic:
    operator_id: str
    prime: int
    status: Status
    train_anchor_keys: tuple[str, ...]
    holdout_alias_keys: tuple[str, ...]
    missing_lemmas: tuple[str, ...]
    scores: tuple[tuple[str, int, int], ...]
    note: str


def default_registry_path() -> Path:
    return Path(__file__).with_name("data") / "anchor_registry.json"


def load_anchor_registry(path: str | Path | None = None) -> tuple[AnchorSpec, ...]:
    raw = json.loads(Path(path or default_registry_path()).read_text(encoding="utf-8"))
    return tuple(
        AnchorSpec(
            operator_id=item["operator_id"],
            prime=int(item["prime"]),
            canonical_lemmas=tuple(item["canonical_lemmas"]),
            candidate_aliases=tuple(item["candidate_aliases"]),
            allowed_upos=tuple(item["allowed_upos"]),
        )
        for item in raw["anchors"]
    )


def _matching(
    profiles: Mapping[LexemeKey, DependencyProfile],
    lemmas: tuple[str, ...],
    upos: tuple[str, ...],
) -> tuple[DependencyProfile, ...]:
    wanted = set(lemmas)
    allowed = set(upos)
    return tuple(
        profile
        for key, profile in sorted(profiles.items())
        if key.lemma in wanted and key.upos in allowed
    )


def diagnose_anchors(
    train_profiles: Mapping[LexemeKey, DependencyProfile],
    holdout_profiles: Mapping[LexemeKey, DependencyProfile],
    *,
    channel: str = "lexical_roles",
    registry: tuple[AnchorSpec, ...] | None = None,
) -> tuple[AnchorDiagnostic, ...]:
    diagnostics: list[AnchorDiagnostic] = []
    for spec in registry or load_anchor_registry():
        seeds = _matching(train_profiles, spec.canonical_lemmas, spec.allowed_upos)
        aliases = _matching(holdout_profiles, spec.candidate_aliases, spec.allowed_upos)
        all_requested = set(spec.canonical_lemmas) | set(spec.candidate_aliases)
        present = {profile.key.lemma for profile in seeds + aliases}
        missing = tuple(sorted(all_requested - present))
        if not seeds:
            status = Status.BLOCK
            scores: tuple[tuple[str, int, int], ...] = ()
            note = "Brak kanonicznej kotwicy w korpusie treningowym."
        elif not aliases:
            status = Status.ROUTE
            scores = ()
            note = "Kotwica istnieje, lecz holdout nie zawiera zadeklarowanego aliasu."
        else:
            prototype = merge_profiles(
                seeds,
                key=LexemeKey(f"<anchor:{spec.operator_id}>", "ANCHOR"),
            )
            scored = []
            for alias in aliases:
                score = histogram_intersection(prototype.channel(channel), alias.channel(channel))
                scored.append((alias.key.canonical, score.numerator, score.denominator))
            scores = tuple(sorted(scored))
            # This is deliberately ROUTE: similarity is evidence, not a proof of
            # identity between a word and a mathematical operator.
            status = Status.ROUTE
            note = (
                "Profil zależnościowy dostarcza ranking zgodności. Bez niezależnego "
                "świadka operacyjnego nie nadaje formalnej semantyki słowu."
            )
        diagnostics.append(
            AnchorDiagnostic(
                operator_id=spec.operator_id,
                prime=spec.prime,
                status=status,
                train_anchor_keys=tuple(profile.key.canonical for profile in seeds),
                holdout_alias_keys=tuple(profile.key.canonical for profile in aliases),
                missing_lemmas=missing,
                scores=scores,
                note=note,
            )
        )
    return tuple(diagnostics)
