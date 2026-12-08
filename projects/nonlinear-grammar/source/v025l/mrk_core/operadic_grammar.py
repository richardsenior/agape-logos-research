from __future__ import annotations

from dataclasses import dataclass, field
from fractions import Fraction
from itertools import combinations, permutations
from typing import Iterable, Mapping, Sequence

import sympy as sp

from .exact_geometry import digest, fraction_text, q

Q = Fraction
Vector = tuple[Q, ...]
MatrixQ = tuple[tuple[Q, ...], ...]


def _vec(values: Sequence[object]) -> Vector:
    return tuple(q(value) for value in values)


def _sym(value: Q) -> sp.Rational:
    return sp.Rational(value.numerator, value.denominator)


def _frac(value: sp.Expr) -> Q:
    value = sp.Rational(value)
    return Fraction(int(value.p), int(value.q))


def _matrix(values: Sequence[Sequence[object]]) -> MatrixQ:
    rows = tuple(tuple(q(value) for value in row) for row in values)
    if not rows or any(len(row) != len(rows[0]) for row in rows):
        raise ValueError("matrix must be nonempty and rectangular")
    return rows


def _apply_ops(operations: Sequence["CompilerPrimitive"], point: Vector) -> Vector:
    value = point
    for operation in operations:
        value = operation.apply(value)
    return value


def _inverse_ops(operations: Sequence["CompilerPrimitive"], point: Vector) -> Vector:
    value = point
    for operation in reversed(operations):
        value = operation.inverse().apply(value)
    return value


@dataclass(frozen=True)
class ExactAffineND:
    source_chart: str
    target_chart: str
    matrix: MatrixQ
    offset: Vector

    @staticmethod
    def create(
        source_chart: str,
        target_chart: str,
        matrix: Sequence[Sequence[object]],
        offset: Sequence[object],
    ) -> "ExactAffineND":
        m = _matrix(matrix)
        b = _vec(offset)
        if len(m) != len(m[0]) or len(b) != len(m):
            raise ValueError("affine map must be square and match offset dimension")
        if sp.Matrix([[_sym(value) for value in row] for row in m]).det() == 0:
            raise ValueError("affine map must be invertible")
        return ExactAffineND(source_chart, target_chart, m, b)

    @property
    def dimension(self) -> int:
        return len(self.offset)

    def apply(self, point: Vector) -> Vector:
        if len(point) != self.dimension:
            raise ValueError("dimension mismatch")
        return tuple(
            sum(self.matrix[i][j] * point[j] for j in range(self.dimension)) + self.offset[i]
            for i in range(self.dimension)
        )

    def inverse(self) -> "ExactAffineND":
        matrix = sp.Matrix([[_sym(value) for value in row] for row in self.matrix])
        inv = matrix.inv()
        b = sp.Matrix([_sym(value) for value in self.offset])
        inv_b = -(inv * b)
        return ExactAffineND.create(
            self.target_chart,
            self.source_chart,
            [[_frac(inv[i, j]) for j in range(self.dimension)] for i in range(self.dimension)],
            [_frac(inv_b[i]) for i in range(self.dimension)],
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "kind": "AFFINE_ND",
            "source_chart": self.source_chart,
            "target_chart": self.target_chart,
            "matrix": [[fraction_text(value) for value in row] for row in self.matrix],
            "offset": [fraction_text(value) for value in self.offset],
            "determinant": fraction_text(
                _frac(sp.Matrix([[_sym(value) for value in row] for row in self.matrix]).det())
            ),
        }

    @property
    def operation_digest(self) -> str:
        return digest(self.to_dict())


Polynomial = dict[tuple[int, ...], Q]


def _clean_polynomial(poly: Mapping[tuple[int, ...], Q], arity: int) -> Polynomial:
    result: Polynomial = {}
    for exponent, coefficient in poly.items():
        if len(exponent) != arity:
            raise ValueError("polynomial exponent arity mismatch")
        coeff = q(coefficient)
        if coeff != 0:
            result[tuple(int(value) for value in exponent)] = coeff
    return dict(sorted(result.items()))


def _poly_add(left: Polynomial, right: Polynomial, arity: int) -> Polynomial:
    result = dict(left)
    for exponent, coefficient in right.items():
        result[exponent] = result.get(exponent, Fraction(0)) + coefficient
    return _clean_polynomial(result, arity)


def _poly_scale(poly: Polynomial, scalar: Q, arity: int) -> Polynomial:
    return _clean_polynomial({exponent: scalar * coefficient for exponent, coefficient in poly.items()}, arity)


def _poly_mul(left: Polynomial, right: Polynomial, arity: int) -> Polynomial:
    result: Polynomial = {}
    for left_exp, left_coeff in left.items():
        for right_exp, right_coeff in right.items():
            exponent = tuple(left_exp[i] + right_exp[i] for i in range(arity))
            result[exponent] = result.get(exponent, Fraction(0)) + left_coeff * right_coeff
    return _clean_polynomial(result, arity)


def _poly_pow(poly: Polynomial, power: int, arity: int) -> Polynomial:
    if power < 0:
        raise ValueError("negative polynomial power")
    result: Polynomial = {(0,) * arity: Fraction(1)}
    for _ in range(power):
        result = _poly_mul(result, poly, arity)
    return result


def _variable_poly(arity: int, index: int) -> Polynomial:
    exponent = [0] * arity
    exponent[index] = 1
    return {tuple(exponent): Fraction(1)}


def _substitute_polynomial(
    poly: Polynomial,
    substitutions: Sequence[Polynomial],
    output_arity: int,
) -> Polynomial:
    result: Polynomial = {}
    for exponent, coefficient in poly.items():
        term: Polynomial = {(0,) * output_arity: coefficient}
        for index, power in enumerate(exponent):
            term = _poly_mul(term, _poly_pow(substitutions[index], power, output_arity), output_arity)
        result = _poly_add(result, term, output_arity)
    return result


@dataclass(frozen=True)
class LawExpression:
    kind: str
    parent_digests: tuple[str, ...] = tuple()
    insertion_slot: int | None = None
    variable_permutation: tuple[int, ...] = tuple()
    sign: int = 1
    equivalent_witness_count: int = 1

    def to_dict(self) -> dict[str, object]:
        return {
            "kind": self.kind,
            "parent_digests": list(self.parent_digests),
            "insertion_slot": self.insertion_slot,
            "variable_permutation": list(self.variable_permutation),
            "sign": self.sign,
            "equivalent_witness_count": self.equivalent_witness_count,
        }


@dataclass(frozen=True)
class PolynomialLaw:
    arity: int
    terms: tuple[tuple[tuple[int, ...], Q], ...]
    expression: LawExpression = field(default_factory=lambda: LawExpression("PRIMITIVE_BORN"))

    @staticmethod
    def create(
        arity: int,
        terms: Mapping[tuple[int, ...], object],
        expression: LawExpression | None = None,
    ) -> "PolynomialLaw":
        if arity < 0:
            raise ValueError("negative arity")
        clean = _clean_polynomial({key: q(value) for key, value in terms.items()}, arity)
        return PolynomialLaw(
            arity,
            tuple(clean.items()),
            expression if expression is not None else LawExpression("PRIMITIVE_BORN"),
        )

    @staticmethod
    def identity() -> "PolynomialLaw":
        return PolynomialLaw.create(1, {(1,): Fraction(1)}, LawExpression("OPERAD_IDENTITY"))

    @property
    def polynomial(self) -> Polynomial:
        return dict(self.terms)

    @property
    def degree(self) -> int:
        return max((sum(exponent) for exponent, _ in self.terms), default=0)

    @property
    def term_count(self) -> int:
        return len(self.terms)

    def evaluate(self, arguments: Sequence[Q]) -> Q:
        if len(arguments) != self.arity:
            raise ValueError("law arity mismatch")
        total = Fraction(0)
        for exponent, coefficient in self.terms:
            term = coefficient
            for value, power in zip(arguments, exponent):
                term *= value ** power
            total += term
        return total

    def negate(self, *, inverse_of: str | None = None) -> "PolynomialLaw":
        expression = LawExpression(
            "INVERSE_DERIVED",
            parent_digests=(inverse_of or self.law_digest,),
            sign=-1,
        )
        return PolynomialLaw.create(
            self.arity,
            {exponent: -coefficient for exponent, coefficient in self.terms},
            expression,
        )

    def permute_variables(self, permutation: Sequence[int]) -> "PolynomialLaw":
        if sorted(permutation) != list(range(self.arity)):
            raise ValueError("invalid variable permutation")
        terms: Polynomial = {}
        for exponent, coefficient in self.terms:
            new_exp = tuple(exponent[permutation[index]] for index in range(self.arity))
            terms[new_exp] = terms.get(new_exp, Fraction(0)) + coefficient
        return PolynomialLaw.create(
            self.arity,
            terms,
            LawExpression(
                "VARIABLE_RELABELLING",
                parent_digests=(self.law_digest,),
                variable_permutation=tuple(permutation),
            ),
        )

    def canonical_payload(self) -> dict[str, object]:
        return {
            "arity": self.arity,
            "terms": [
                {"exponents": list(exponent), "coefficient": fraction_text(coefficient)}
                for exponent, coefficient in self.terms
            ],
        }

    @property
    def law_digest(self) -> str:
        return digest(self.canonical_payload())

    def to_dict(self) -> dict[str, object]:
        return {
            **self.canonical_payload(),
            "degree": self.degree,
            "term_count": self.term_count,
            "law_digest": self.law_digest,
            "expression": self.expression.to_dict(),
        }


def compose_laws(outer: PolynomialLaw, slot: int, inner: PolynomialLaw) -> PolynomialLaw:
    if slot < 0 or slot >= outer.arity:
        raise ValueError("operad insertion slot out of range")
    output_arity = outer.arity + inner.arity - 1
    substitutions: list[Polynomial] = []
    cursor = 0
    inner_substitutions = [_variable_poly(output_arity, slot + index) for index in range(inner.arity)]
    inner_poly = _substitute_polynomial(inner.polynomial, inner_substitutions, output_arity)
    for outer_index in range(outer.arity):
        if outer_index == slot:
            substitutions.append(inner_poly)
        else:
            variable_index = cursor if cursor < slot else cursor + inner.arity - 1
            substitutions.append(_variable_poly(output_arity, variable_index))
            cursor += 1
    result = _substitute_polynomial(outer.polynomial, substitutions, output_arity)
    return PolynomialLaw.create(
        output_arity,
        result,
        LawExpression(
            "OPERAD_COMPOSED",
            parent_digests=(outer.law_digest, inner.law_digest),
            insertion_slot=slot,
        ),
    )


@dataclass
class GrammarRegistry:
    primitives: dict[str, PolynomialLaw] = field(default_factory=dict)
    derived: dict[str, PolynomialLaw] = field(default_factory=dict)
    history: list[dict[str, object]] = field(default_factory=list)

    def clone(self) -> "GrammarRegistry":
        return GrammarRegistry(dict(self.primitives), dict(self.derived), list(self.history))

    @property
    def all_laws(self) -> dict[str, PolynomialLaw]:
        return {**self.primitives, **self.derived}

    def explain_from_existing(self, law: PolynomialLaw) -> tuple[PolynomialLaw | None, list[dict[str, object]]]:
        witnesses: list[dict[str, object]] = []
        all_laws = list(self.all_laws.values())
        for existing in all_laws:
            if existing.polynomial == law.polynomial and existing.arity == law.arity:
                witnesses.append(
                    {
                        "kind": "EXACT_REUSE",
                        "parent_digests": [existing.law_digest],
                        "slot": None,
                        "permutation": list(range(law.arity)),
                        "sign": 1,
                    }
                )
            neg = existing.negate()
            if neg.polynomial == law.polynomial and neg.arity == law.arity:
                witnesses.append(
                    {
                        "kind": "INVERSE_REUSE",
                        "parent_digests": [existing.law_digest],
                        "slot": None,
                        "permutation": list(range(law.arity)),
                        "sign": -1,
                    }
                )
        for outer in all_laws:
            for inner in all_laws:
                for slot in range(outer.arity):
                    composed = compose_laws(outer, slot, inner)
                    if composed.arity != law.arity:
                        continue
                    for permutation in permutations(range(law.arity)):
                        permuted = composed.permute_variables(permutation)
                        if permuted.polynomial == law.polynomial:
                            witnesses.append(
                                {
                                    "kind": "OPERAD_COMPOSED",
                                    "parent_digests": [outer.law_digest, inner.law_digest],
                                    "slot": slot,
                                    "permutation": list(permutation),
                                    "sign": 1,
                                }
                            )
                        negated = permuted.negate()
                        if negated.polynomial == law.polynomial:
                            witnesses.append(
                                {
                                    "kind": "OPERAD_COMPOSED_INVERSE",
                                    "parent_digests": [outer.law_digest, inner.law_digest],
                                    "slot": slot,
                                    "permutation": list(permutation),
                                    "sign": -1,
                                }
                            )
        if not witnesses:
            return None, []
        # Symmetric laws can yield several syntactic insertion witnesses. They are one extensional law.
        witnesses.sort(
            key=lambda row: (
                0 if row["kind"] == "EXACT_REUSE" else 1,
                tuple(row["parent_digests"]),
                -1 if row["slot"] is None else int(row["slot"]),
                tuple(row["permutation"]),
                int(row["sign"]),
            )
        )
        chosen = witnesses[0]
        expression = LawExpression(
            str(chosen["kind"]),
            parent_digests=tuple(str(value) for value in chosen["parent_digests"]),
            insertion_slot=None if chosen["slot"] is None else int(chosen["slot"]),
            variable_permutation=tuple(int(value) for value in chosen["permutation"]),
            sign=int(chosen["sign"]),
            equivalent_witness_count=len(witnesses),
        )
        return PolynomialLaw.create(law.arity, law.polynomial, expression), witnesses

    def register(self, law: PolynomialLaw, *, layer_index: int, scope_digest: str) -> PolynomialLaw:
        explained, witnesses = self.explain_from_existing(law)
        stored = explained if explained is not None else PolynomialLaw.create(
            law.arity,
            law.polynomial,
            LawExpression("PRIMITIVE_BORN"),
        )
        target = self.primitives if stored.expression.kind == "PRIMITIVE_BORN" else self.derived
        target.setdefault(stored.law_digest, stored)
        self.history.append(
            {
                "layer_index": int(layer_index),
                "law_digest": stored.law_digest,
                "origin": stored.expression.kind,
                "primitive_count_after": len(self.primitives),
                "derived_count_after": len(self.derived),
                "scope_digest": scope_digest,
                "operadic_witness_count": len(witnesses),
            }
        )
        return stored

    def to_dict(self) -> dict[str, object]:
        return {
            "primitives": [law.to_dict() for law in self.primitives.values()],
            "derived": [law.to_dict() for law in self.derived.values()],
            "history": list(self.history),
            "primitive_count": len(self.primitives),
            "derived_count": len(self.derived),
        }


@dataclass(frozen=True)
class ModifierLayerND:
    target_axis: int
    support_axes: tuple[int, ...]
    law: PolynomialLaw
    insertion_slot: int
    layer_index: int
    scope_event_ids: tuple[str, ...]
    overlap_event_ids: tuple[str, ...]
    training_event_ids: tuple[str, ...]
    holdout_event_ids: tuple[str, ...]
    prefix_digest_before: str
    prefix_digest_after: str

    def apply(self, point: Vector) -> Vector:
        if self.target_axis in self.support_axes:
            raise ValueError("triangular modifier support may not contain target axis")
        values = list(point)
        arguments = [point[index] for index in self.support_axes]
        values[self.target_axis] = point[self.target_axis] + self.law.evaluate(arguments)
        return tuple(values)

    def inverse(self) -> "ModifierLayerND":
        return ModifierLayerND(
            target_axis=self.target_axis,
            support_axes=self.support_axes,
            law=self.law.negate(inverse_of=self.law.law_digest),
            insertion_slot=self.insertion_slot,
            layer_index=self.layer_index,
            scope_event_ids=self.scope_event_ids,
            overlap_event_ids=self.overlap_event_ids,
            training_event_ids=self.training_event_ids,
            holdout_event_ids=self.holdout_event_ids,
            prefix_digest_before=self.prefix_digest_after,
            prefix_digest_after=self.prefix_digest_before,
        )

    @property
    def operation_digest(self) -> str:
        return digest(
            {
                "target_axis": self.target_axis,
                "support_axes": list(self.support_axes),
                "law": self.law.canonical_payload(),
            }
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "kind": "ENDOGENOUS_TRIANGULAR_UPDATE",
            "target_axis": self.target_axis,
            "support_axes": list(self.support_axes),
            "arity": self.law.arity,
            "degree": self.law.degree,
            "term_count": self.law.term_count,
            "law": self.law.to_dict(),
            "insertion_slot": self.insertion_slot,
            "layer_index": self.layer_index,
            "scope_event_ids": list(self.scope_event_ids),
            "overlap_event_ids": list(self.overlap_event_ids),
            "training_event_ids": list(self.training_event_ids),
            "holdout_event_ids": list(self.holdout_event_ids),
            "prefix_digest_before": self.prefix_digest_before,
            "prefix_digest_after": self.prefix_digest_after,
            "operation_digest": self.operation_digest,
        }


CompilerPrimitive = ExactAffineND | ModifierLayerND


@dataclass(frozen=True)
class CompilerND:
    source_chart: str
    target_chart: str
    dimension: int
    operations: tuple[CompilerPrimitive, ...]
    layers: tuple[ModifierLayerND, ...] = tuple()

    @staticmethod
    def from_affine(affine: ExactAffineND) -> "CompilerND":
        return CompilerND(
            source_chart=affine.source_chart,
            target_chart=affine.target_chart,
            dimension=affine.dimension,
            operations=(affine,),
            layers=tuple(),
        )

    def apply(self, point: Vector) -> Vector:
        return _apply_ops(self.operations, point)

    def inverse_apply(self, point: Vector) -> Vector:
        return _inverse_ops(self.operations, point)

    @property
    def compiler_digest(self) -> str:
        # Semantic digest only: provenance records may safely refer to this digest without recursion.
        return digest([operation.operation_digest for operation in self.operations])

    def insert_modifier(
        self,
        *,
        target_axis: int,
        support_axes: Sequence[int],
        law: PolynomialLaw,
        insertion_slot: int,
        layer_index: int,
        scope_event_ids: Sequence[str],
        overlap_event_ids: Sequence[str],
        training_event_ids: Sequence[str],
        holdout_event_ids: Sequence[str],
    ) -> "CompilerND":
        if insertion_slot < 0 or insertion_slot > len(self.operations):
            raise ValueError("invalid compiler insertion slot")
        placeholder = ModifierLayerND(
            target_axis=int(target_axis),
            support_axes=tuple(int(value) for value in support_axes),
            law=law,
            insertion_slot=int(insertion_slot),
            layer_index=int(layer_index),
            scope_event_ids=tuple(sorted(scope_event_ids)),
            overlap_event_ids=tuple(sorted(overlap_event_ids)),
            training_event_ids=tuple(sorted(training_event_ids)),
            holdout_event_ids=tuple(sorted(holdout_event_ids)),
            prefix_digest_before=self.compiler_digest,
            prefix_digest_after="",
        )
        operations = self.operations[:insertion_slot] + (placeholder,) + self.operations[insertion_slot:]
        provisional = CompilerND(self.source_chart, self.target_chart, self.dimension, operations, self.layers)
        layer = ModifierLayerND(
            **{**placeholder.__dict__, "prefix_digest_after": provisional.compiler_digest}
        )
        operations = self.operations[:insertion_slot] + (layer,) + self.operations[insertion_slot:]
        result = CompilerND(self.source_chart, self.target_chart, self.dimension, operations, self.layers + (layer,))
        # Recompute once more so the stored digest reflects the final serialized layer.
        final_layer = ModifierLayerND(
            **{**layer.__dict__, "prefix_digest_after": result.compiler_digest}
        )
        final_operations = self.operations[:insertion_slot] + (final_layer,) + self.operations[insertion_slot:]
        return CompilerND(
            self.source_chart,
            self.target_chart,
            self.dimension,
            final_operations,
            self.layers + (final_layer,),
        )

    def inverse_compiler(self) -> "CompilerND":
        inverse_operations = tuple(operation.inverse() for operation in reversed(self.operations))
        inverse_layers = tuple(
            operation for operation in inverse_operations if isinstance(operation, ModifierLayerND)
        )
        return CompilerND(
            self.target_chart,
            self.source_chart,
            self.dimension,
            inverse_operations,
            inverse_layers,
        )

    def operation_signature(self) -> tuple[str, ...]:
        rows: list[str] = []
        for operation in self.operations:
            if isinstance(operation, ExactAffineND):
                rows.append("AFFINE_ND")
            else:
                rows.append(
                    f"UPDATE[t={operation.target_axis}|s={','.join(str(v) for v in operation.support_axes)}|a={operation.law.arity}|d={operation.law.degree}]"
                )
        return tuple(rows)

    def to_dict(self) -> dict[str, object]:
        return {
            "source_chart": self.source_chart,
            "target_chart": self.target_chart,
            "dimension": self.dimension,
            "operations": [operation.to_dict() for operation in self.operations],
            "layers": [layer.to_dict() for layer in self.layers],
            "operation_signature": list(self.operation_signature()),
            "compiler_digest": self.compiler_digest,
        }


@dataclass(frozen=True)
class PairSample:
    event_id: str
    source: Vector
    target: Vector


@dataclass(frozen=True)
class ModifierCandidate:
    target_axis: int
    support_axes: tuple[int, ...]
    raw_law: PolynomialLaw
    law: PolynomialLaw
    insertion_slot: int
    compiler: CompilerND
    training_exact: bool
    holdout_exact: bool
    overlap_exact: bool
    complexity: tuple[int, int, int, int]
    explanation_count: int

    def to_dict(self) -> dict[str, object]:
        return {
            "target_axis": self.target_axis,
            "support_axes": list(self.support_axes),
            "raw_law": self.raw_law.to_dict(),
            "law": self.law.to_dict(),
            "insertion_slot": self.insertion_slot,
            "training_exact": self.training_exact,
            "holdout_exact": self.holdout_exact,
            "overlap_exact": self.overlap_exact,
            "complexity": list(self.complexity),
            "explanation_count": self.explanation_count,
            "compiler_digest": self.compiler.compiler_digest,
        }


def _monomial_exponents(arity: int, maximum_degree: int) -> list[tuple[int, ...]]:
    if arity == 0:
        return [tuple()]
    rows: list[tuple[int, ...]] = []

    def recurse(position: int, remaining: int, current: list[int]) -> None:
        if position == arity - 1:
            rows.append(tuple(current + [remaining]))
            return
        for value in range(remaining + 1):
            recurse(position + 1, remaining - value, current + [value])

    for degree in range(maximum_degree + 1):
        recurse(0, degree, [])
    return rows


def _solve_unique(design: Sequence[Sequence[Q]], values: Sequence[Q]) -> tuple[Q, ...] | None:
    if not design:
        return None
    matrix = sp.Matrix([[_sym(value) for value in row] for row in design])
    vector = sp.Matrix([_sym(value) for value in values])
    if matrix.rank() != matrix.cols:
        return None
    if matrix.row_join(vector).rank() != matrix.rank():
        return None
    solution = matrix.gauss_jordan_solve(vector)[0]
    if any(symbol.free_symbols for symbol in solution):
        return None
    return tuple(_frac(value) for value in solution)


def fit_sparse_polynomial_laws(
    samples: Sequence[tuple[tuple[Q, ...], Q]],
    *,
    maximum_degree: int,
    maximum_terms: int,
) -> list[PolynomialLaw]:
    if not samples:
        return []
    arity = len(samples[0][0])
    if any(len(arguments) != arity for arguments, _ in samples):
        raise ValueError("inconsistent sample arity")
    monomials = _monomial_exponents(arity, maximum_degree)
    candidates: dict[str, PolynomialLaw] = {}
    for term_count in range(1, min(maximum_terms, len(monomials)) + 1):
        for chosen in combinations(monomials, term_count):
            design = [
                [
                    _evaluate_monomial(arguments, exponent)
                    for exponent in chosen
                ]
                for arguments, _ in samples
            ]
            values = [value for _, value in samples]
            coefficients = _solve_unique(design, values)
            if coefficients is None or any(coefficient == 0 for coefficient in coefficients):
                continue
            law = PolynomialLaw.create(arity, dict(zip(chosen, coefficients)))
            if all(law.evaluate(arguments) == value for arguments, value in samples):
                candidates[law.law_digest] = law
    return sorted(
        candidates.values(),
        key=lambda law: (law.degree, law.term_count, _coefficient_description_cost(law)),
    )


def _evaluate_monomial(arguments: Sequence[Q], exponent: Sequence[int]) -> Q:
    value = Fraction(1)
    for argument, power in zip(arguments, exponent):
        value *= argument ** power
    return value


def _coefficient_description_cost(law: PolynomialLaw) -> int:
    return sum(
        abs(coefficient.numerator).bit_length() + coefficient.denominator.bit_length()
        for _, coefficient in law.terms
    )


def fit_affine_nd(
    samples: Sequence[PairSample], source_chart: str, target_chart: str
) -> ExactAffineND | None:
    if not samples:
        return None
    dimension = len(samples[0].source)
    if any(len(row.source) != dimension or len(row.target) != dimension for row in samples):
        raise ValueError("inconsistent affine dimension")
    design = [list(row.source) + [Fraction(1)] for row in samples]
    if sp.Matrix([[_sym(value) for value in row] for row in design]).rank() < dimension + 1:
        return None
    coefficients: list[tuple[Q, ...]] = []
    for output_axis in range(dimension):
        solution = _solve_unique(design, [row.target[output_axis] for row in samples])
        if solution is None:
            return None
        coefficients.append(solution)
    matrix = [row[:dimension] for row in coefficients]
    offset = [row[-1] for row in coefficients]
    try:
        affine = ExactAffineND.create(source_chart, target_chart, matrix, offset)
    except ValueError:
        return None
    return affine if all(affine.apply(row.source) == row.target for row in samples) else None


def infer_modifier(
    compiler: CompilerND,
    registry: GrammarRegistry,
    *,
    training_pairs: Sequence[PairSample],
    holdout_pairs: Sequence[PairSample],
    overlap_pairs: Sequence[PairSample],
    layer_index: int,
    scope_event_ids: Sequence[str],
    maximum_arity: int,
    maximum_degree: int,
    maximum_terms: int,
) -> dict[str, object]:
    candidates: list[ModifierCandidate] = []
    diagnostics: list[dict[str, object]] = []
    dimension = compiler.dimension
    for insertion_slot in range(len(compiler.operations) + 1):
        transformed: list[tuple[str, Vector, Vector]] = []
        for row in training_pairs:
            before = _apply_ops(compiler.operations[:insertion_slot], row.source)
            after = _inverse_ops(compiler.operations[insertion_slot:], row.target)
            transformed.append((row.event_id, before, after))
        changed_axes = [
            axis
            for axis in range(dimension)
            if any(before[axis] != after[axis] for _, before, after in transformed)
        ]
        if len(changed_axes) != 1:
            diagnostics.append(
                {
                    "insertion_slot": insertion_slot,
                    "status": "MULTI_TARGET_OR_ZERO_RESIDUAL",
                    "changed_axes": changed_axes,
                }
            )
            continue
        target_axis = changed_axes[0]
        unchanged_exact = all(
            all(before[axis] == after[axis] for axis in range(dimension) if axis != target_axis)
            for _, before, after in transformed
        )
        if not unchanged_exact:
            diagnostics.append(
                {
                    "insertion_slot": insertion_slot,
                    "status": "NON_TRIANGULAR_RESIDUAL",
                    "changed_axes": changed_axes,
                }
            )
            continue
        available_support = [axis for axis in range(dimension) if axis != target_axis]
        slot_candidate_count = 0
        for arity in range(0, min(maximum_arity, len(available_support)) + 1):
            for support_axes in combinations(available_support, arity):
                samples = [
                    (
                        tuple(before[axis] for axis in support_axes),
                        after[target_axis] - before[target_axis],
                    )
                    for _, before, after in transformed
                ]
                laws = fit_sparse_polynomial_laws(
                    samples,
                    maximum_degree=maximum_degree,
                    maximum_terms=maximum_terms,
                )
                for raw_law in laws:
                    explained, witnesses = registry.explain_from_existing(raw_law)
                    law = explained if explained is not None else raw_law
                    trial = compiler.insert_modifier(
                        target_axis=target_axis,
                        support_axes=support_axes,
                        law=law,
                        insertion_slot=insertion_slot,
                        layer_index=layer_index,
                        scope_event_ids=scope_event_ids,
                        overlap_event_ids=[row.event_id for row in overlap_pairs],
                        training_event_ids=[row.event_id for row in training_pairs],
                        holdout_event_ids=[row.event_id for row in holdout_pairs],
                    )
                    training_exact = all(trial.apply(row.source) == row.target for row in training_pairs)
                    holdout_exact = all(trial.apply(row.source) == row.target for row in holdout_pairs)
                    overlap_exact = all(
                        compiler.apply(row.source) == trial.apply(row.source) == row.target
                        for row in overlap_pairs
                    )
                    if training_exact and holdout_exact and overlap_exact:
                        origin_cost = 0 if explained is not None else 1
                        complexity = (
                            origin_cost,
                            law.arity,
                            law.degree,
                            law.term_count,
                        )
                        candidates.append(
                            ModifierCandidate(
                                target_axis,
                                tuple(support_axes),
                                raw_law,
                                law,
                                insertion_slot,
                                trial,
                                training_exact,
                                holdout_exact,
                                overlap_exact,
                                complexity,
                                len(witnesses),
                            )
                        )
                        slot_candidate_count += 1
        diagnostics.append(
            {
                "insertion_slot": insertion_slot,
                "status": "SEARCHED",
                "changed_axes": changed_axes,
                "valid_candidate_count": slot_candidate_count,
            }
        )
    # Deduplicate extensionally identical compiler results.
    unique: dict[str, ModifierCandidate] = {}
    for candidate in candidates:
        unique.setdefault(candidate.compiler.compiler_digest, candidate)
    ordered = sorted(
        unique.values(),
        key=lambda candidate: (
            candidate.complexity,
            candidate.insertion_slot,
            candidate.target_axis,
            candidate.support_axes,
            candidate.law.law_digest,
        ),
    )
    if not ordered:
        return {
            "status": "NO_VALID_MODIFIER",
            "candidate": None,
            "candidate_count": 0,
            "minimal_candidate_count": 0,
            "diagnostics": diagnostics,
            "candidates": [],
        }
    best_complexity = ordered[0].complexity
    minimal = [candidate for candidate in ordered if candidate.complexity == best_complexity]
    if len(minimal) != 1:
        return {
            "status": "AMBIGUOUS_MINIMAL_GRAMMAR",
            "candidate": None,
            "candidate_count": len(ordered),
            "minimal_candidate_count": len(minimal),
            "diagnostics": diagnostics,
            "candidates": [candidate.to_dict() for candidate in ordered],
        }
    return {
        "status": "UNIQUE_ENDOGENOUS_MODIFIER",
        "candidate": minimal[0],
        "candidate_count": len(ordered),
        "minimal_candidate_count": 1,
        "diagnostics": diagnostics,
        "candidates": [candidate.to_dict() for candidate in ordered],
    }


def operad_associativity_exact(
    outer: PolynomialLaw,
    middle: PolynomialLaw,
    inner: PolynomialLaw,
    outer_slot: int,
    middle_slot: int,
) -> bool:
    # (outer ∘_outer_slot middle) ∘_(outer_slot + middle_slot) inner
    left = compose_laws(
        compose_laws(outer, outer_slot, middle),
        outer_slot + middle_slot,
        inner,
    )
    # outer ∘_outer_slot (middle ∘_middle_slot inner)
    right = compose_laws(outer, outer_slot, compose_laws(middle, middle_slot, inner))
    return left.polynomial == right.polynomial and left.arity == right.arity
