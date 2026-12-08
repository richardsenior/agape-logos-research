"""Dependency-profile induction.

No target lemma is inserted into its own features.  Lexical neighbours equal
to the target lemma are masked as ``<SELF>`` to prevent trivial identity
leakage through repetition or coordination.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Iterable, Mapping

from .legacy import feature_neighbour_lemma
from .model import DependencyProfile, LexemeKey, Sentence, Token, freeze_counts


def base_relation(value: str) -> str:
    return value.split(":", 1)[0]


def direction(source: int, target: int) -> str:
    if target < source:
        return "L"
    if target > source:
        return "R"
    return "SAME"


def distance_bucket(distance: int) -> str:
    distance = abs(distance)
    if distance <= 1:
        return "1"
    if distance == 2:
        return "2"
    return "3+"


def _safe_neighbour_lemma(target: Token, neighbour: Token | None) -> str:
    if neighbour is None:
        return "<ROOT>"
    if neighbour.lemma == target.lemma:
        return "<SELF>"
    return neighbour.lemma


@dataclass(frozen=True)
class ProfilePolicy:
    relation_detail: str = "full"  # full | base | erased
    include_direction: bool = True
    include_distance: bool = True
    include_two_hop: bool = True
    include_morphology: bool = True

    def relation(self, value: str) -> str:
        if self.relation_detail == "full":
            return value
        if self.relation_detail == "base":
            return base_relation(value)
        if self.relation_detail == "erased":
            return "REL"
        raise ValueError(f"unknown relation_detail: {self.relation_detail}")


class ProfileBuilder:
    """Build immutable per-lemma, per-UPOS profiles from dependency trees."""

    def __init__(self, policy: ProfilePolicy | None = None):
        self.policy = policy or ProfilePolicy()

    def _edge_suffix(self, source: int, target: int) -> str:
        parts: list[str] = []
        if self.policy.include_direction:
            parts.append(f"DIR={direction(source, target)}")
        if self.policy.include_distance:
            parts.append(f"DIST={distance_bucket(target - source)}")
        return ":" + ":".join(parts) if parts else ""

    def build(self, sentences: Iterable[Sentence]) -> dict[LexemeKey, DependencyProfile]:
        counts: dict[LexemeKey, dict[str, Counter[str]]] = defaultdict(
            lambda: {
                "occurrences": Counter(),
                "structural": Counter(),
                "lexical_roles": Counter(),
                "adjacency": Counter(),
                "morphology": Counter(),
            }
        )
        for sentence in sentences:
            ordered = tuple(sorted(sentence.tokens, key=lambda token: token.id))
            index = {token.id: token for token in ordered}
            children: dict[int, list[Token]] = defaultdict(list)
            for token in ordered:
                children[token.head].append(token)
            positions = {token.id: position for position, token in enumerate(ordered)}

            for token in ordered:
                bucket = counts[token.key]
                bucket["occurrences"]["N"] += 1
                structural = bucket["structural"]
                lexical = bucket["lexical_roles"]
                adjacency = bucket["adjacency"]
                morph = bucket["morphology"]

                structural[f"SELF:UPOS={token.upos}"] += 1
                relation = self.policy.relation(token.deprel)
                head = index.get(token.head)
                if head is None:
                    structural["IN:ROOT"] += 1
                    lexical["IN:ROOT"] += 1
                else:
                    suffix = self._edge_suffix(token.id, head.id)
                    structural[f"IN:{relation}:HEAD_UPOS={head.upos}{suffix}"] += 1
                    neighbour = _safe_neighbour_lemma(token, head)
                    lexical[f"IN:{relation}:HEAD={neighbour}:HEAD_UPOS={head.upos}{suffix}"] += 1
                    if self.policy.include_two_hop:
                        grand = index.get(head.head)
                        grand_rel = self.policy.relation(head.deprel)
                        grand_upos = grand.upos if grand is not None else "ROOT"
                        structural[
                            f"PATH2:UP:{relation}>{grand_rel}:GRAND_UPOS={grand_upos}"
                        ] += 1

                for child in sorted(children.get(token.id, ()), key=lambda item: item.id):
                    child_rel = self.policy.relation(child.deprel)
                    suffix = self._edge_suffix(token.id, child.id)
                    structural[f"OUT:{child_rel}:CHILD_UPOS={child.upos}{suffix}"] += 1
                    neighbour = _safe_neighbour_lemma(token, child)
                    lexical[
                        f"OUT:{child_rel}:CHILD={neighbour}:CHILD_UPOS={child.upos}{suffix}"
                    ] += 1
                    if self.policy.include_two_hop:
                        grandchildren = children.get(child.id, ())
                        for grandchild in sorted(grandchildren, key=lambda item: item.id):
                            grand_rel = self.policy.relation(grandchild.deprel)
                            structural[
                                f"PATH2:DOWN:{child_rel}>{grand_rel}:GRANDCHILD_UPOS={grandchild.upos}"
                            ] += 1

                pos = positions[token.id]
                if pos > 0:
                    previous = ordered[pos - 1]
                    neighbour = _safe_neighbour_lemma(token, previous)
                    adjacency[f"PREV:{previous.upos}:{neighbour}"] += 1
                else:
                    adjacency["PREV:<BOS>"] += 1
                if pos + 1 < len(ordered):
                    following = ordered[pos + 1]
                    neighbour = _safe_neighbour_lemma(token, following)
                    adjacency[f"NEXT:{following.upos}:{neighbour}"] += 1
                else:
                    adjacency["NEXT:<EOS>"] += 1

                morph[f"UPOS={token.upos}"] += 1
                if self.policy.include_morphology:
                    for key, value in token.feats:
                        morph[f"FEAT:{key}={value}"] += 1

        result: dict[LexemeKey, DependencyProfile] = {}
        for key, bucket in counts.items():
            result[key] = DependencyProfile(
                key=key,
                occurrences=bucket["occurrences"]["N"],
                structural=freeze_counts(bucket["structural"].items()),
                lexical_roles=freeze_counts(bucket["lexical_roles"].items()),
                adjacency=freeze_counts(bucket["adjacency"].items()),
                morphology=freeze_counts(bucket["morphology"].items()),
            )
        return dict(sorted(result.items(), key=lambda item: item[0]))


def merge_profiles(
    profiles: Iterable[DependencyProfile],
    *,
    key: LexemeKey,
) -> DependencyProfile:
    materialized = tuple(profiles)
    if not materialized:
        raise ValueError("cannot merge an empty profile collection")
    channels: dict[str, Counter[str]] = {
        "structural": Counter(),
        "lexical_roles": Counter(),
        "adjacency": Counter(),
        "morphology": Counter(),
    }
    for profile in materialized:
        for name in channels:
            channels[name].update(dict(profile.channel(name)))
    return DependencyProfile(
        key=key,
        occurrences=sum(profile.occurrences for profile in materialized),
        structural=freeze_counts(channels["structural"].items()),
        lexical_roles=freeze_counts(channels["lexical_roles"].items()),
        adjacency=freeze_counts(channels["adjacency"].items()),
        morphology=freeze_counts(channels["morphology"].items()),
    )


def audit_target_leakage(profiles: Mapping[LexemeKey, DependencyProfile]) -> tuple[str, ...]:
    """Return direct self-label leaks using exact field boundaries.

    v0.2 used substring matching and therefore treated targets such as ``b``
    as if they leaked through neighbours such as ``bogusław``.  v0.2.1 first
    parses the complete neighbour-lemma field and only then compares exact
    Unicode strings.  Repeated target lemmas should already be encoded as
    ``<SELF>``; an exact target here is therefore a real regression.
    """
    findings: list[str] = []
    for key, profile in profiles.items():
        for channel in (profile.lexical_roles, profile.adjacency):
            for feature, _ in channel:
                neighbour = feature_neighbour_lemma(feature)
                if neighbour == key.lemma:
                    findings.append(f"{key.canonical}:{feature}")
    return tuple(sorted(findings))
