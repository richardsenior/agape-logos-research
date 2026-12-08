"""Exact prime arithmetic and versioned compression ledgers."""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Mapping

from relational_kernel.canonical import canonical_data, deep_freeze, fingerprint


def is_prime(value: int) -> bool:
    if value < 2:
        return False
    if value in (2, 3):
        return True
    if value % 2 == 0 or value % 3 == 0:
        return False
    candidate = 5
    step = 2
    while candidate * candidate <= value:
        if value % candidate == 0:
            return False
        candidate += step
        step = 6 - step
    return True


def primes(count: int) -> tuple[int, ...]:
    if count < 0:
        raise ValueError("count must be non-negative")
    result: list[int] = []
    candidate = 2
    while len(result) < count:
        if is_prime(candidate):
            result.append(candidate)
        candidate += 1
    return tuple(result)


def factorize(value: int) -> tuple[tuple[int, int], ...]:
    if value < 1:
        raise ValueError("factorization is defined here for positive integers")
    if value == 1:
        return ()
    factors: list[tuple[int, int]] = []
    remaining = value
    divisor = 2
    while divisor * divisor <= remaining:
        exponent = 0
        while remaining % divisor == 0:
            remaining //= divisor
            exponent += 1
        if exponent:
            factors.append((divisor, exponent))
        divisor = 3 if divisor == 2 else divisor + 2
    if remaining > 1:
        factors.append((remaining, 1))
    return tuple(factors)


def expanded_factors(value: int) -> tuple[int, ...]:
    return tuple(
        prime
        for prime, exponent in factorize(value)
        for _ in range(exponent)
    )


@dataclass(frozen=True, slots=True)
class CorpusPrimeCodebook:
    """Frequency-ranked prime assignment. Compression only, never ontology."""

    word_to_prime: Mapping[str, int]
    prime_to_word: Mapping[str, str]
    counts: Mapping[str, int]
    codebook_id: str

    def __post_init__(self) -> None:
        canonical_data({"word_to_prime": self.word_to_prime, "counts": self.counts})
        object.__setattr__(self, "word_to_prime", deep_freeze(self.word_to_prime))
        object.__setattr__(self, "prime_to_word", deep_freeze({str(k): v for k, v in self.prime_to_word.items()}))
        object.__setattr__(self, "counts", deep_freeze(self.counts))

    def word_for_prime(self, prime: int) -> str | None:
        return self.prime_to_word.get(str(prime))

    @classmethod
    def from_tokens(cls, tokens: Iterable[str]) -> "CorpusPrimeCodebook":
        counts = Counter(tokens)
        ranked = sorted(counts, key=lambda word: (-counts[word], word))
        assigned = primes(len(ranked))
        word_to_prime = dict(zip(ranked, assigned, strict=True))
        prime_to_word = {prime: word for word, prime in word_to_prime.items()}
        body = {
            "schema": "corpus-frequency-prime-codebook/v0.1",
            "ranking": [(word, counts[word]) for word in ranked],
            "tie_break": "Unicode codepoint order",
        }
        return cls(
            word_to_prime=word_to_prime,
            prime_to_word=prime_to_word,
            counts=dict(counts),
            codebook_id=fingerprint(body),
        )

    def inventory(self, tokens: Iterable[str]) -> tuple[tuple[int, int], ...]:
        counter = Counter(tokens)
        return tuple(
            sorted((self.word_to_prime[word], count) for word, count in counter.items())
        )

    def ordered_code(self, tokens: Iterable[str]) -> tuple[int, ...]:
        return tuple(self.word_to_prime[word] for word in tokens)
