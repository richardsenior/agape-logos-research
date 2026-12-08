from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
import json
from typing import Iterable, Mapping, Sequence


Q = Fraction
Point = tuple[Q, Q]
Row = tuple[Q, Q]
Matrix2 = tuple[tuple[Q, Q], tuple[Q, Q]]


def q(value: object) -> Q:
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value, 1)
    return Fraction(str(value))


def qvec(values: Sequence[object]) -> tuple[Q, ...]:
    return tuple(q(v) for v in values)


def qmat(values: Sequence[Sequence[object]]) -> Matrix2:
    rows = tuple(tuple(q(v) for v in row) for row in values)
    if len(rows) != 2 or any(len(row) != 2 for row in rows):
        raise ValueError("expected 2x2 matrix")
    return rows  # type: ignore[return-value]


def canonical_json(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value: object) -> str:
    return sha256(canonical_json(value).encode("utf-8")).hexdigest()


def fraction_text(value: Q) -> str:
    return str(value.numerator) if value.denominator == 1 else f"{value.numerator}/{value.denominator}"


def point_add(a: Point, b: Point) -> Point:
    return (a[0] + b[0], a[1] + b[1])


def point_sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1])


def point_scale(s: Q, a: Point) -> Point:
    return (s * a[0], s * a[1])


def dot(row: Row, point: Point) -> Q:
    return row[0] * point[0] + row[1] * point[1]


def mat_vec(matrix: Matrix2, point: Point) -> Point:
    return (
        matrix[0][0] * point[0] + matrix[0][1] * point[1],
        matrix[1][0] * point[0] + matrix[1][1] * point[1],
    )


def row_mat(row: Row, matrix: Matrix2) -> Row:
    return (
        row[0] * matrix[0][0] + row[1] * matrix[1][0],
        row[0] * matrix[0][1] + row[1] * matrix[1][1],
    )


def mat_mul(left: Matrix2, right: Matrix2) -> Matrix2:
    return (
        (
            left[0][0] * right[0][0] + left[0][1] * right[1][0],
            left[0][0] * right[0][1] + left[0][1] * right[1][1],
        ),
        (
            left[1][0] * right[0][0] + left[1][1] * right[1][0],
            left[1][0] * right[0][1] + left[1][1] * right[1][1],
        ),
    )


def det2(matrix: Matrix2) -> Q:
    return matrix[0][0] * matrix[1][1] - matrix[0][1] * matrix[1][0]


def inv2(matrix: Matrix2) -> Matrix2:
    determinant = det2(matrix)
    if determinant == 0:
        raise ValueError("singular 2x2 matrix")
    return (
        (matrix[1][1] / determinant, -matrix[0][1] / determinant),
        (-matrix[1][0] / determinant, matrix[0][0] / determinant),
    )


def identity2() -> Matrix2:
    return ((Q(1), Q(0)), (Q(0), Q(1)))


def signed_area(vertices: Sequence[Point]) -> Q:
    if len(vertices) < 3:
        return Q(0)
    total = Q(0)
    for a, b in zip(vertices, vertices[1:] + vertices[:1]):
        total += a[0] * b[1] - a[1] * b[0]
    return total / 2


def _dedupe_vertices(vertices: Iterable[Point]) -> tuple[Point, ...]:
    result: list[Point] = []
    for point in vertices:
        if not result or point != result[-1]:
            result.append(point)
    if len(result) > 1 and result[0] == result[-1]:
        result.pop()
    if len(result) >= 3 and signed_area(result) < 0:
        result.reverse()
    return tuple(result)


@dataclass(frozen=True)
class AffineMap:
    """Exact affine chart transition: target = M * source + b."""

    source: str
    target: str
    matrix: Matrix2
    offset: Point
    map_id: str

    @staticmethod
    def create(source: str, target: str, matrix: Sequence[Sequence[object]], offset: Sequence[object]) -> "AffineMap":
        m = qmat(matrix)
        b_raw = qvec(offset)
        if len(b_raw) != 2:
            raise ValueError("expected 2-vector offset")
        b: Point = (b_raw[0], b_raw[1])
        payload = {
            "source": source,
            "target": target,
            "matrix": [[fraction_text(v) for v in row] for row in m],
            "offset": [fraction_text(v) for v in b],
        }
        return AffineMap(source, target, m, b, f"map-{digest(payload)[:18]}")

    def apply(self, point: Point) -> Point:
        return point_add(mat_vec(self.matrix, point), self.offset)

    def inverse(self) -> "AffineMap":
        inverse_matrix = inv2(self.matrix)
        inverse_offset = point_scale(Q(-1), mat_vec(inverse_matrix, self.offset))
        return AffineMap.create(self.target, self.source, inverse_matrix, inverse_offset)

    def then(self, next_map: "AffineMap") -> "AffineMap":
        """Return next_map ∘ self."""
        if self.target != next_map.source:
            raise ValueError(f"chart mismatch: {self.target} != {next_map.source}")
        matrix = mat_mul(next_map.matrix, self.matrix)
        offset = point_add(mat_vec(next_map.matrix, self.offset), next_map.offset)
        return AffineMap.create(self.source, next_map.target, matrix, offset)

    def transform_strip(self, row_source: Row, lower: Q, upper: Q) -> tuple[Row, Q, Q]:
        """Transform l <= row_source*x_source <= u into target coordinates."""
        inverse_matrix = inv2(self.matrix)
        row_target = row_mat(row_source, inverse_matrix)
        shift = dot(row_target, self.offset)
        return row_target, lower + shift, upper + shift

    def to_dict(self) -> dict[str, object]:
        return {
            "source": self.source,
            "target": self.target,
            "matrix": [[fraction_text(v) for v in row] for row in self.matrix],
            "offset": [fraction_text(v) for v in self.offset],
            "map_id": self.map_id,
        }


@dataclass(frozen=True)
class ConvexPolygon:
    vertices: tuple[Point, ...]

    @staticmethod
    def rectangle(xmin: object, xmax: object, ymin: object, ymax: object) -> "ConvexPolygon":
        x0, x1, y0, y1 = q(xmin), q(xmax), q(ymin), q(ymax)
        if not (x0 < x1 and y0 < y1):
            raise ValueError("invalid rectangle")
        return ConvexPolygon(((x0, y0), (x1, y0), (x1, y1), (x0, y1)))

    @staticmethod
    def from_vertices(vertices: Sequence[Sequence[object] | Point]) -> "ConvexPolygon":
        points: list[Point] = []
        for raw in vertices:
            p = qvec(raw)  # type: ignore[arg-type]
            if len(p) != 2:
                raise ValueError("expected 2D vertex")
            points.append((p[0], p[1]))
        return ConvexPolygon(_dedupe_vertices(points))

    @property
    def empty(self) -> bool:
        return len(self.vertices) < 3 or self.area == 0

    @property
    def area(self) -> Q:
        return abs(signed_area(list(self.vertices)))

    def centroid(self) -> Point:
        if self.empty:
            raise ValueError("empty polygon")
        # Vertex average is sufficient as an interior representative for convex polygons.
        n = Q(len(self.vertices), 1)
        return (
            sum((p[0] for p in self.vertices), Q(0)) / n,
            sum((p[1] for p in self.vertices), Q(0)) / n,
        )

    def bounds(self, row: Row) -> tuple[Q, Q]:
        if self.empty:
            raise ValueError("empty polygon")
        values = [dot(row, p) for p in self.vertices]
        return min(values), max(values)

    def clip_halfspace(self, row: Row, upper: Q) -> "ConvexPolygon":
        if self.empty:
            return self
        output: list[Point] = []
        points = list(self.vertices)
        for start, end in zip(points, points[1:] + points[:1]):
            fs = dot(row, start) - upper
            fe = dot(row, end) - upper
            start_inside = fs <= 0
            end_inside = fe <= 0
            if start_inside and end_inside:
                output.append(end)
            elif start_inside and not end_inside:
                denominator = fs - fe
                if denominator != 0:
                    t = fs / denominator
                    output.append(point_add(start, point_scale(t, point_sub(end, start))))
            elif not start_inside and end_inside:
                denominator = fs - fe
                if denominator != 0:
                    t = fs / denominator
                    output.append(point_add(start, point_scale(t, point_sub(end, start))))
                output.append(end)
        return ConvexPolygon(_dedupe_vertices(output))

    def clip_strip(self, row: Row, lower: Q, upper: Q) -> "ConvexPolygon":
        if lower > upper:
            raise ValueError("invalid strip")
        first = self.clip_halfspace(row, upper)
        return first.clip_halfspace((-row[0], -row[1]), -lower)

    def map(self, affine: AffineMap) -> "ConvexPolygon":
        return ConvexPolygon(_dedupe_vertices(affine.apply(p) for p in self.vertices))

    def intersect(self, other: "ConvexPolygon") -> "ConvexPolygon":
        """Exact convex polygon intersection by clipping against oriented edges."""
        result = self
        if other.empty:
            return ConvexPolygon(tuple())
        vertices = list(other.vertices)
        if signed_area(vertices) < 0:
            vertices.reverse()
        for start, end in zip(vertices, vertices[1:] + vertices[:1]):
            dx = end[0] - start[0]
            dy = end[1] - start[1]
            # Inside is left of edge: dx*(y-y0)-dy*(x-x0) >= 0.
            # Equivalent dy*x - dx*y <= dy*x0 - dx*y0.
            row = (dy, -dx)
            upper = dy * start[0] - dx * start[1]
            result = result.clip_halfspace(row, upper)
            if result.empty:
                break
        return result

    def contains(self, point: Point) -> bool:
        if self.empty:
            return False
        vertices = list(self.vertices)
        if signed_area(vertices) < 0:
            vertices.reverse()
        for start, end in zip(vertices, vertices[1:] + vertices[:1]):
            dx = end[0] - start[0]
            dy = end[1] - start[1]
            cross = dx * (point[1] - start[1]) - dy * (point[0] - start[0])
            if cross < 0:
                return False
        return True

    def to_dict(self) -> dict[str, object]:
        return {
            "vertices": [[fraction_text(x), fraction_text(y)] for x, y in self.vertices],
            "area": fraction_text(self.area),
            "empty": self.empty,
        }


@dataclass(frozen=True)
class StripConstraint:
    chart: str
    row: Row
    lower: Q
    upper: Q
    constraint_id: str

    @staticmethod
    def create(chart: str, row: Sequence[object], lower: object, upper: object, label: str = "") -> "StripConstraint":
        r_raw = qvec(row)
        if len(r_raw) != 2:
            raise ValueError("expected 2D row")
        r: Row = (r_raw[0], r_raw[1])
        lo, hi = q(lower), q(upper)
        if lo > hi:
            raise ValueError("invalid interval")
        payload = {
            "chart": chart,
            "row": [fraction_text(v) for v in r],
            "lower": fraction_text(lo),
            "upper": fraction_text(hi),
            "label": label,
        }
        return StripConstraint(chart, r, lo, hi, f"constraint-{digest(payload)[:18]}")

    def transport(self, affine: AffineMap) -> "StripConstraint":
        if affine.source != self.chart:
            raise ValueError("constraint/chart mismatch")
        row, lower, upper = affine.transform_strip(self.row, self.lower, self.upper)
        return StripConstraint.create(affine.target, row, lower, upper, self.constraint_id)

    def apply(self, polygon: ConvexPolygon) -> ConvexPolygon:
        return polygon.clip_strip(self.row, self.lower, self.upper)

    def overlaps_interval(self, lower: Q, upper: Q) -> bool:
        return not (self.upper < lower or upper < self.lower)

    def to_dict(self) -> dict[str, object]:
        return {
            "chart": self.chart,
            "row": [fraction_text(v) for v in self.row],
            "lower": fraction_text(self.lower),
            "upper": fraction_text(self.upper),
            "constraint_id": self.constraint_id,
        }


def polygon_from_config(raw: Mapping[str, object]) -> ConvexPolygon:
    return ConvexPolygon.rectangle(raw["xmin"], raw["xmax"], raw["ymin"], raw["ymax"])
