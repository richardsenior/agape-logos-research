"""Gauge and invariance controls."""
from __future__ import annotations

import hashlib
from dataclasses import replace
from typing import Iterable, Mapping

from .model import LexemeKey, Sentence, Token


def canonical_lemma_map(sentences: Iterable[Sentence]) -> dict[str, str]:
    lemmas = sorted({token.lemma for sentence in sentences for token in sentence.tokens})
    return {lemma: f"g{index:06d}" for index, lemma in enumerate(lemmas, start=1)}


def hash_lemma_map(sentences: Iterable[Sentence]) -> dict[str, str]:
    lemmas = sorted({token.lemma for sentence in sentences for token in sentence.tokens})
    return {
        lemma: "g_" + hashlib.sha256(lemma.encode("utf-8")).hexdigest()[:16]
        for lemma in lemmas
    }


def rename_sentences(
    sentences: Iterable[Sentence],
    mapping: Mapping[str, str] | None = None,
) -> tuple[Sentence, ...]:
    materialized = tuple(sentences)
    mapping = dict(mapping or canonical_lemma_map(materialized))
    result: list[Sentence] = []
    for sentence in materialized:
        tokens = tuple(replace(token, lemma=mapping[token.lemma]) for token in sentence.tokens)
        result.append(replace(sentence, tokens=tokens))
    return tuple(result)


def rename_key(key: LexemeKey, mapping: Mapping[str, str]) -> LexemeKey:
    return LexemeKey(mapping[key.lemma], key.upos)
