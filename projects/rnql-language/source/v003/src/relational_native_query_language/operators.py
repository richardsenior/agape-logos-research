"""Typed primitive registry and algorithmic meanings of composite numbers."""
from __future__ import annotations

from dataclasses import replace
from itertools import permutations
from typing import Iterable

from .model import OperatorSpec, TypedComposition
from .prime_math import expanded_factors, primes


# The signatures are the scientific commitment. Prime values are assigned only
# after canonical ordering; they are not typed in by hand in this table.
UNASSIGNED_PRIMITIVES: tuple[OperatorSpec, ...] = (
    OperatorSpec(
        operator_id="DIFFERENCE",
        input_types=("C0_NODE_STATE",),
        output_type="C1_EDGE_RELATION",
        structural_role="DIRECTIONAL_DIFFERENCE",
        canonical_pl="różnica / gradient",
        canonical_en="difference / gradient",
    ),
    OperatorSpec(
        operator_id="MEDIATION",
        input_types=("C1_EDGE_RELATION",),
        output_type="C0_NODE_STATE",
        structural_role="BETWEEN_RETURN",
        canonical_pl="pomiędzy / zwrot relacji",
        canonical_en="mediation / relational return",
    ),
    OperatorSpec(
        operator_id="MEMORY_APPEND",
        input_types=("EXPERIENCE",),
        output_type="MEMORY_STATE",
        structural_role="PERSISTENT_IMPRINT",
        canonical_pl="pamięć / imprint",
        canonical_en="memory / imprint",
        construction_depth=1,
        dependencies=("DIFFERENCE", "MEDIATION"),
    ),
    OperatorSpec(
        operator_id="OBSERVE",
        input_types=("SYSTEM_STATE",),
        output_type="READBACK",
        structural_role="CONTEXTUAL_READBACK",
        canonical_pl="obserwacja / odczyt",
        canonical_en="observation / readback",
        construction_depth=1,
    ),
    OperatorSpec(
        operator_id="ORDER",
        input_types=("ITEM_STREAM",),
        output_type="ORDERED_HISTORY",
        structural_role="NONCOMMUTATIVE_SEQUENCE",
        canonical_pl="porządek / następstwo",
        canonical_en="order / sequence",
        construction_depth=1,
    ),
    OperatorSpec(
        operator_id="REFINE",
        input_types=("COARSE_TOKEN",),
        output_type="REFINED_TOKEN",
        structural_role="CONTEXTUAL_DEPTH",
        canonical_pl="rafinacja / zejście w głąb",
        canonical_en="refinement / depth descent",
        construction_depth=1,
    ),
)


def assign_primes(specs: Iterable[OperatorSpec]) -> tuple[OperatorSpec, ...]:
    ordered = sorted(specs, key=lambda spec: spec.structural_key)
    assigned = primes(len(ordered))
    return tuple(replace(spec, prime=prime) for spec, prime in zip(ordered, assigned, strict=True))


PRIMITIVES = assign_primes(UNASSIGNED_PRIMITIVES)
BY_PRIME = {spec.prime: spec for spec in PRIMITIVES}
BY_ID = {spec.operator_id: spec for spec in PRIMITIVES}


def type_composition(application_order: tuple[int, ...], input_type: str | None = None) -> TypedComposition:
    """Typecheck operators in the order in which they are applied.

    ``(2, 3)`` means: apply P2 first, then P3, i.e. ``P3 ∘ P2``.
    """
    if not application_order:
        raise ValueError("composition must contain at least one operator")
    specs: list[OperatorSpec] = []
    for prime in application_order:
        if prime not in BY_PRIME:
            raise KeyError(f"no primitive operator assigned to prime {prime}")
        specs.append(BY_PRIME[prime])
    current = input_type or specs[0].input_types[0]
    start = current
    for spec in specs:
        if len(spec.input_types) != 1:
            raise TypeError(f"{spec.operator_id} is not unary")
        if current != spec.input_types[0]:
            raise TypeError(
                f"type mismatch before P{spec.prime}/{spec.operator_id}: "
                f"have {current}, need {spec.input_types[0]}"
            )
        current = spec.output_type
    expression = " ∘ ".join(f"P{spec.prime}" for spec in reversed(specs))
    inventory: dict[str, int] = {}
    for prime in application_order:
        key = str(prime)
        inventory[key] = inventory.get(key, 0) + 1
    return TypedComposition(
        application_order=application_order,
        input_type=start,
        output_type=current,
        expression=expression,
        inventory=inventory,
    )


def valid_compositions_for_number(value: int) -> tuple[TypedComposition, ...]:
    factors = expanded_factors(value)
    if not factors or any(factor not in BY_PRIME for factor in factors):
        return ()
    results: dict[tuple[int, ...], TypedComposition] = {}
    for order in sorted(set(permutations(factors))):
        try:
            composition = type_composition(tuple(order))
        except (KeyError, TypeError, ValueError):
            continue
        results[composition.application_order] = composition
    return tuple(results[key] for key in sorted(results))


def registry_as_data() -> tuple[dict[str, object], ...]:
    return tuple(
        {
            "prime": spec.prime,
            "operator_id": spec.operator_id,
            "signature": spec.signature,
            "structural_role": spec.structural_role,
            "canonical_pl": spec.canonical_pl,
            "canonical_en": spec.canonical_en,
            "construction_depth": spec.construction_depth,
            "dependencies": spec.dependencies,
        }
        for spec in PRIMITIVES
    )
