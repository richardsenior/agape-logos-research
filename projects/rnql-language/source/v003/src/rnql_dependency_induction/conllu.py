"""Strict, dependency-free parser for the CoNLL-U interchange format."""
from __future__ import annotations

import unicodedata
from pathlib import Path
from typing import Iterable, Iterator, TextIO

from .model import CorpusStats, Sentence, Token


def normalize_lemma(value: str) -> str:
    value = unicodedata.normalize("NFKC", value.strip()).casefold()
    return value if value and value != "_" else "<missing>"


def parse_feats(value: str) -> tuple[tuple[str, str], ...]:
    if not value or value == "_":
        return ()
    pairs: list[tuple[str, str]] = []
    for item in value.split("|"):
        if "=" not in item:
            raise ValueError(f"invalid FEATS entry: {item!r}")
        key, raw = item.split("=", 1)
        pairs.append((key, raw))
    return tuple(sorted(pairs))


def _metadata(comment: str) -> tuple[str, str] | None:
    body = comment[1:].strip()
    if "=" not in body:
        return None
    key, value = body.split("=", 1)
    return key.strip(), value.strip()


def parse_conllu(lines: Iterable[str], *, strict: bool = True) -> tuple[Sentence, ...]:
    sentences: list[Sentence] = []
    metadata: list[tuple[str, str]] = []
    tokens: list[Token] = []

    def finish() -> None:
        nonlocal metadata, tokens
        if not metadata and not tokens:
            return
        if not tokens:
            if strict:
                raise ValueError("sentence block has metadata but no syntactic words")
            metadata = []
            return
        ids = [token.id for token in tokens]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate token ids in sentence")
        known = set(ids)
        roots = 0
        for token in tokens:
            if token.head == 0:
                roots += 1
            elif token.head not in known:
                raise ValueError(f"head {token.head} is absent in sentence")
        if strict and roots != 1:
            raise ValueError(f"strict CoNLL-U tree requires one root, found {roots}")
        sentences.append(Sentence(tuple(metadata), tuple(tokens)))
        metadata = []
        tokens = []

    for line_number, raw in enumerate(lines, start=1):
        line = raw.rstrip("\n\r")
        if not line.strip():
            finish()
            continue
        if line.startswith("#"):
            item = _metadata(line)
            if item is not None:
                metadata.append(item)
            continue
        columns = line.split("\t")
        if len(columns) != 10:
            raise ValueError(f"line {line_number}: expected 10 columns, got {len(columns)}")
        raw_id = columns[0]
        if "-" in raw_id or "." in raw_id:
            # Multi-word tokens and empty nodes are metadata for the basic tree.
            continue
        try:
            token_id = int(raw_id)
            head = int(columns[6])
        except ValueError as exc:
            raise ValueError(f"line {line_number}: ID and HEAD must be integers") from exc
        tokens.append(
            Token(
                id=token_id,
                form=columns[1],
                lemma=normalize_lemma(columns[2]),
                upos=columns[3] if columns[3] != "_" else "X",
                xpos=columns[4],
                feats=parse_feats(columns[5]),
                head=head,
                deprel=columns[7] if columns[7] != "_" else "dep",
                deps=columns[8],
                misc=columns[9],
            )
        )
    finish()
    return tuple(sentences)


def parse_conllu_file(path: str | Path, *, strict: bool = True) -> tuple[Sentence, ...]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return parse_conllu(handle, strict=strict)


def corpus_stats(sentences: Iterable[Sentence]) -> CorpusStats:
    materialized = tuple(sentences)
    keys = {token.key for sentence in materialized for token in sentence.tokens}
    roots = sum(token.head == 0 for sentence in materialized for token in sentence.tokens)
    return CorpusStats(
        sentences=len(materialized),
        syntactic_words=sum(len(sentence.tokens) for sentence in materialized),
        unique_lexeme_keys=len(keys),
        roots=roots,
    )
