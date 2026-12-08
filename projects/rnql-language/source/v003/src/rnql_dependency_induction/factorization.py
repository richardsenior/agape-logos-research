"""Versioned prime ledgers for induced dependency features.

This namespace is a reversible serialization of a frozen feature vocabulary.
It is intentionally distinct from RNQL's formal-operator prime namespace.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from typing import Iterable, Mapping

from relational_native_query_language.prime_math import primes

from .exact import canonical_json_bytes, sha256_bytes
from .model import DependencyProfile


@dataclass(frozen=True)
class FeaturePrimeCodebook:
    namespace: str
    feature_to_prime: tuple[tuple[str, int], ...]
    codebook_id: str

    @classmethod
    def from_features(
        cls,
        features: Iterable[str],
        *,
        namespace: str = "UD_DEPENDENCY_FEATURE_CODEBOOK_v0.2",
    ) -> "FeaturePrimeCodebook":
        ordered = tuple(sorted(set(features)))
        assigned = primes(len(ordered))
        pairs = tuple(zip(ordered, assigned, strict=True))
        body = {
            "namespace": namespace,
            "assignment_rule": "canonical Unicode order of frozen training feature ids",
            "pairs": pairs,
        }
        return cls(namespace, pairs, sha256_bytes(canonical_json_bytes(body)))

    @classmethod
    def from_profiles(
        cls,
        profiles: Mapping[object, DependencyProfile],
        *,
        channel: str,
        namespace: str = "UD_DEPENDENCY_FEATURE_CODEBOOK_v0.2",
    ) -> "FeaturePrimeCodebook":
        return cls.from_features(
            (feature for profile in profiles.values() for feature, _ in profile.channel(channel)),
            namespace=namespace,
        )

    @property
    def mapping(self) -> dict[str, int]:
        return dict(self.feature_to_prime)

    @property
    def inverse(self) -> dict[int, str]:
        return {prime: feature for feature, prime in self.feature_to_prime}

    def encode_counts(
        self,
        counts: Iterable[tuple[str, int]],
    ) -> tuple[tuple[tuple[int, int], ...], tuple[tuple[str, int], ...]]:
        mapping = self.mapping
        ledger: list[tuple[int, int]] = []
        unresolved: list[tuple[str, int]] = []
        for feature, exponent in sorted(counts):
            if feature in mapping:
                ledger.append((mapping[feature], int(exponent)))
            else:
                unresolved.append((feature, int(exponent)))
        return tuple(ledger), tuple(unresolved)

    def encode_profile(
        self,
        profile: DependencyProfile,
        *,
        channel: str,
    ) -> "PrimeFactorLedger":
        factors, unresolved = self.encode_counts(profile.channel(channel))
        return PrimeFactorLedger(
            namespace=self.namespace,
            codebook_id=self.codebook_id,
            factors=factors,
            unresolved=unresolved,
        )

    def decode(self, factors: Iterable[tuple[int, int]]) -> tuple[tuple[str, int], ...]:
        inverse = self.inverse
        decoded: list[tuple[str, int]] = []
        for prime, exponent in factors:
            if prime not in inverse:
                raise KeyError(f"prime {prime} is absent from codebook {self.codebook_id}")
            decoded.append((inverse[prime], int(exponent)))
        return tuple(sorted(decoded))


@dataclass(frozen=True)
class PrimeFactorLedger:
    namespace: str
    codebook_id: str
    factors: tuple[tuple[int, int], ...]
    unresolved: tuple[tuple[str, int], ...] = ()

    @property
    def complete(self) -> bool:
        return not self.unresolved

    def multiply(self, other: "PrimeFactorLedger") -> "PrimeFactorLedger":
        if (self.namespace, self.codebook_id) != (other.namespace, other.codebook_id):
            raise ValueError("prime ledgers from different codebooks cannot be multiplied")
        counter = Counter(dict(self.factors))
        counter.update(dict(other.factors))
        unresolved = Counter(dict(self.unresolved))
        unresolved.update(dict(other.unresolved))
        return PrimeFactorLedger(
            namespace=self.namespace,
            codebook_id=self.codebook_id,
            factors=tuple(sorted((prime, exponent) for prime, exponent in counter.items() if exponent)),
            unresolved=tuple(sorted((feature, exponent) for feature, exponent in unresolved.items() if exponent)),
        )

    def materialize(self, *, max_bits: int = 65536) -> int:
        value = 1
        for prime, exponent in self.factors:
            value *= prime ** exponent
            if value.bit_length() > max_bits:
                raise OverflowError(
                    "materialized Gödel integer exceeds declared bit budget; use sparse factors"
                )
        return value
