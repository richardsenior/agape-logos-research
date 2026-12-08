from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Sequence

from .exact import (
    Matrix,
    Vector,
    as_matrix,
    determinant,
    identity,
    matmul,
    matrix_power,
    shape,
    transpose,
    vstack,
)
from .primitives import Edge, full_return, parse_fraction


@dataclass(frozen=True)
class PortTerm:
    kind: str
    left: int
    right: int
    coefficient: Fraction

    @classmethod
    def from_dict(cls, raw: dict[str, object]) -> "PortTerm":
        return cls(
            kind=str(raw["kind"]),
            left=int(raw["left"]),
            right=int(raw["right"]),
            coefficient=parse_fraction(raw["coefficient"]),  # type: ignore[arg-type]
        )


@dataclass(frozen=True)
class Port:
    name: str
    terms: tuple[PortTerm, ...]

    @classmethod
    def from_dict(cls, raw: dict[str, object]) -> "Port":
        return cls(
            name=str(raw["name"]),
            terms=tuple(PortTerm.from_dict(item) for item in raw["terms"]),  # type: ignore[index]
        )


@dataclass(frozen=True)
class LinearReturnNetwork:
    name: str
    role: str
    ring_count: int
    edges: tuple[Edge, ...]
    ports: tuple[Port, ...]
    meaning: str = ""

    @classmethod
    def from_dict(cls, raw: dict[str, object]) -> "LinearReturnNetwork":
        return cls(
            name=str(raw["name"]),
            role=str(raw.get("role", "")),
            ring_count=int(raw["ring_count"]),
            edges=tuple(Edge.from_dict(item) for item in raw["edges"]),  # type: ignore[index]
            ports=tuple(Port.from_dict(item) for item in raw["ports"]),  # type: ignore[index]
            meaning=str(raw.get("meaning", "")),
        )

    @property
    def state_dimension(self) -> int:
        return 2 * self.ring_count

    @property
    def output_dimension(self) -> int:
        return len(self.ports)

    def validate(self) -> None:
        if self.ring_count <= 0:
            raise ValueError("ring_count must be positive")
        if not self.ports:
            raise ValueError("at least one port is required")
        for edge in self.edges:
            if edge.left == edge.right:
                raise ValueError("self-edge is not allowed")
            if not (0 <= edge.left < self.ring_count and 0 <= edge.right < self.ring_count):
                raise ValueError("edge endpoint outside network")
        for port in self.ports:
            if not port.terms:
                raise ValueError("empty port is not allowed")
            for term in port.terms:
                if term.kind not in {"q_difference", "p_difference"}:
                    raise ValueError("unsupported port term")
                if not (0 <= term.left < self.ring_count and 0 <= term.right < self.ring_count):
                    raise ValueError("port endpoint outside network")

    def port_row(self, port: Port) -> tuple[Fraction, ...]:
        row = [Fraction(0, 1) for _ in range(self.state_dimension)]
        for term in port.terms:
            offset = 0 if term.kind == "q_difference" else 1
            row[2 * term.left + offset] -= term.coefficient
            row[2 * term.right + offset] += term.coefficient
        return tuple(row)

    def port_matrix(self) -> Matrix:
        return tuple(self.port_row(port) for port in self.ports)

    def emergent_monodromy(self, refinement: int) -> Matrix:
        """Generate one closure-to-closure map only by running local primitives."""

        self.validate()
        columns: list[Vector] = []
        for column in range(self.state_dimension):
            seed = tuple(
                Fraction(1 if index == column else 0, 1)
                for index in range(self.state_dimension)
            )
            columns.append(full_return(seed, self.ring_count, self.edges, int(refinement)))
        return transpose(tuple(columns))

    def future_response(self, horizon: int, refinement: int, stride: int = 1) -> Matrix:
        if horizon <= 0 or stride <= 0:
            raise ValueError("horizon and stride must be positive")
        monodromy = self.emergent_monodromy(refinement)
        sampled = matrix_power(monodromy, int(stride))
        readout = self.port_matrix()
        blocks: list[Matrix] = []
        current = sampled
        for _ in range(int(horizon)):
            blocks.append(matmul(readout, current))
            current = matmul(sampled, current)
        return vstack(blocks)

    def orientation(self) -> Matrix:
        rows: list[list[int]] = []
        for index in range(self.state_dimension):
            row = [0 for _ in range(self.state_dimension)]
            if index % 2 == 0:
                row[index + 1] = -1
            else:
                row[index - 1] = 1
            rows.append(row)
        return as_matrix(rows)

    def symplectic_form(self) -> Matrix:
        rows: list[list[int]] = []
        for index in range(self.state_dimension):
            row = [0 for _ in range(self.state_dimension)]
            if index % 2 == 0:
                row[index + 1] = 1
            else:
                row[index - 1] = -1
            rows.append(row)
        return as_matrix(rows)

    def monodromy_certificate(self, refinement: int) -> dict[str, object]:
        monodromy = self.emergent_monodromy(refinement)
        omega = self.symplectic_form()
        symplectic = matmul(matmul(transpose(monodromy), omega), monodromy) == omega
        return {
            "determinant": str(determinant(monodromy)),
            "unimodular": abs(determinant(monodromy)) == 1,
            "symplectic": symplectic,
            "state_dimension": self.state_dimension,
        }

    def graph_components(self) -> tuple[tuple[int, ...], ...]:
        adjacency = {node: set() for node in range(self.ring_count)}
        for edge in self.edges:
            adjacency[edge.left].add(edge.right)
            adjacency[edge.right].add(edge.left)
        unseen = set(adjacency)
        components: list[tuple[int, ...]] = []
        while unseen:
            start = min(unseen)
            stack = [start]
            unseen.remove(start)
            found: list[int] = []
            while stack:
                node = stack.pop()
                found.append(node)
                for nxt in sorted(adjacency[node]):
                    if nxt in unseen:
                        unseen.remove(nxt)
                        stack.append(nxt)
            components.append(tuple(sorted(found)))
        return tuple(components)

    def topological_module_capacity(self) -> int:
        return self.ring_count - len(self.graph_components())

    def edge_mode_vectors(self) -> tuple[tuple[Vector, Vector], ...]:
        modes: list[tuple[Vector, Vector]] = []
        for edge in self.edges:
            q = [Fraction(0, 1) for _ in range(self.state_dimension)]
            p = [Fraction(0, 1) for _ in range(self.state_dimension)]
            q[2 * edge.left] = Fraction(-1, 1)
            q[2 * edge.right] = Fraction(1, 1)
            p[2 * edge.left + 1] = Fraction(-1, 1)
            p[2 * edge.right + 1] = Fraction(1, 1)
            modes.append((tuple(q), tuple(p)))
        return tuple(modes)

    def to_dict(self) -> dict[str, object]:
        return {
            "name": self.name,
            "role": self.role,
            "meaning": self.meaning,
            "ring_count": self.ring_count,
            "state_dimension": self.state_dimension,
            "output_dimension": self.output_dimension,
            "edge_count": len(self.edges),
            "port_count": len(self.ports),
            "graph_components": [list(value) for value in self.graph_components()],
            "topological_module_capacity": self.topological_module_capacity(),
        }
