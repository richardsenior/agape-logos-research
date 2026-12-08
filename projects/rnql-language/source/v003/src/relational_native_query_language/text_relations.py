"""Convert surface text into an ordered relation token plus a prime inventory."""
from __future__ import annotations

from collections import Counter
import re
import unicodedata

from relational_kernel.canonical import fingerprint

from .prime_math import CorpusPrimeCodebook

WORD_RE = re.compile(r"[^\W\d_]+(?:[-’'][^\W\d_]+)*", re.UNICODE)


def tokenize(text: str) -> tuple[str, ...]:
    return tuple(
        unicodedata.normalize("NFKC", match.group(0)).casefold().replace("’", "'")
        for match in WORD_RE.finditer(text)
    )


def factor_text(text: str, codebook: CorpusPrimeCodebook) -> dict[str, object]:
    tokens = tokenize(text)
    unknown = tuple(sorted(set(tokens) - set(codebook.word_to_prime)))
    if unknown:
        return {
            "decision": "ROUTE",
            "tokens": tokens,
            "unknown_words": unknown,
            "codebook_id": codebook.codebook_id,
        }
    ordered = codebook.ordered_code(tokens)
    counts = Counter(ordered)
    inventory = tuple(sorted(counts.items()))
    directed_edges = tuple((ordered[index], ordered[index + 1]) for index in range(max(len(ordered) - 1, 0)))
    payload = {
        "schema": "relational-text-token/v0.1",
        "tokens": tokens,
        "ordered_prime_code": ordered,
        "prime_inventory": inventory,
        "directed_adjacency": directed_edges,
        "codebook_id": codebook.codebook_id,
    }
    return {
        "decision": "PASS",
        **payload,
        "token_id": fingerprint(payload),
        "claim_boundary": "prime inventory stores multiplicity; ordered code and directed edges store grammar",
    }
