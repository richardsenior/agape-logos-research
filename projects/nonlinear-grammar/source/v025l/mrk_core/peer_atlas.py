from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from fractions import Fraction
from typing import Iterable, Mapping, Sequence

from .exact_geometry import AffineMap, ConvexPolygon, Matrix2, Point, digest, fraction_text, identity2, q


@dataclass(frozen=True)
class PeerLink:
    left: str
    right: str
    forward: AffineMap
    reverse: AffineMap
    link_id: str

    @staticmethod
    def create(left: str, right: str, matrix_left_to_right: Sequence[Sequence[object]], offset_left_to_right: Sequence[object]) -> "PeerLink":
        forward = AffineMap.create(left, right, matrix_left_to_right, offset_left_to_right)
        reverse = forward.inverse()
        payload = {
            "left": left,
            "right": right,
            "forward": forward.to_dict(),
            "reverse": reverse.to_dict(),
        }
        return PeerLink(left, right, forward, reverse, f"link-{digest(payload)[:18]}")

    def map(self, source: str, target: str) -> AffineMap:
        if source == self.left and target == self.right:
            return self.forward
        if source == self.right and target == self.left:
            return self.reverse
        raise KeyError((source, target))

    def to_dict(self) -> dict[str, object]:
        return {
            "left": self.left,
            "right": self.right,
            "link_id": self.link_id,
            "forward": self.forward.to_dict(),
            "reverse": self.reverse.to_dict(),
        }


class PeerAtlas:
    """A local chart atlas. Links are communication/decoder adjacency, not trust."""

    def __init__(self, links: Iterable[PeerLink]):
        self.links = tuple(links)
        self._maps: dict[tuple[str, str], AffineMap] = {}
        self._link_ids: dict[tuple[str, str], str] = {}
        self._neighbors: dict[str, set[str]] = {}
        for link in self.links:
            for source, target, affine in (
                (link.left, link.right, link.forward),
                (link.right, link.left, link.reverse),
            ):
                key = (source, target)
                if key in self._maps:
                    raise ValueError(f"duplicate atlas edge {key}")
                self._maps[key] = affine
                self._link_ids[key] = link.link_id
                self._neighbors.setdefault(source, set()).add(target)
                self._neighbors.setdefault(target, set())

    @staticmethod
    def from_config(raw_links: Sequence[Mapping[str, object]]) -> "PeerAtlas":
        return PeerAtlas(
            PeerLink.create(
                str(raw["left"]),
                str(raw["right"]),
                raw["matrix_left_to_right"],  # type: ignore[arg-type]
                raw["offset_left_to_right"],  # type: ignore[arg-type]
            )
            for raw in raw_links
        )

    @property
    def centers(self) -> tuple[str, ...]:
        return tuple(sorted(self._neighbors))

    def neighbors(self, center: str) -> tuple[str, ...]:
        return tuple(sorted(self._neighbors.get(center, set())))

    def direct_map(self, source: str, target: str) -> AffineMap:
        try:
            return self._maps[(source, target)]
        except KeyError as exc:
            raise KeyError(f"no decoder edge {source}->{target}") from exc

    def direct_link_id(self, source: str, target: str) -> str:
        try:
            return self._link_ids[(source, target)]
        except KeyError as exc:
            raise KeyError(f"no decoder edge {source}->{target}") from exc

    def shortest_path(self, source: str, target: str) -> tuple[str, ...]:
        if source == target:
            return (source,)
        queue: deque[tuple[str, tuple[str, ...]]] = deque([(source, (source,))])
        seen = {source}
        while queue:
            node, path = queue.popleft()
            for neighbor in self.neighbors(node):
                if neighbor in seen:
                    continue
                new_path = path + (neighbor,)
                if neighbor == target:
                    return new_path
                seen.add(neighbor)
                queue.append((neighbor, new_path))
        raise KeyError(f"no path {source}->{target}")

    def compose_path(self, path: Sequence[str]) -> AffineMap:
        if len(path) == 0:
            raise ValueError("empty path")
        if len(path) == 1:
            return AffineMap.create(path[0], path[0], identity2(), [0, 0])
        if len(set(path)) != len(path):
            raise ValueError("relay path contains loop")
        result = self.direct_map(path[0], path[1])
        for source, target in zip(path[1:], path[2:]):
            result = result.then(self.direct_map(source, target))
        return result

    def path_link_ids(self, path: Sequence[str]) -> tuple[str, ...]:
        if len(set(path)) != len(path):
            raise ValueError("relay path contains loop")
        return tuple(self.direct_link_id(a, b) for a, b in zip(path, path[1:]))

    def verify_path(self, path: Sequence[str], link_ids: Sequence[str]) -> bool:
        if len(path) < 1 or len(set(path)) != len(path):
            return False
        try:
            expected = self.path_link_ids(path)
        except KeyError:
            return False
        return tuple(link_ids) == expected

    def roundtrip_identity(self, path_out: Sequence[str]) -> bool:
        if len(path_out) < 2:
            return True
        out = self.compose_path(path_out)
        back = self.compose_path(tuple(reversed(path_out)))
        cycle = out.then(back)
        return cycle.matrix == identity2() and cycle.offset == (Fraction(0), Fraction(0))

    def map_polygon(self, polygon: ConvexPolygon, path: Sequence[str]) -> ConvexPolygon:
        return polygon.map(self.compose_path(path))

    def atlas_digest(self) -> str:
        return digest([link.to_dict() for link in sorted(self.links, key=lambda item: item.link_id)])

    def to_dict(self) -> dict[str, object]:
        return {
            "centers": list(self.centers),
            "links": [link.to_dict() for link in self.links],
            "atlas_digest": self.atlas_digest(),
        }


@dataclass(frozen=True)
class LocalChartSpec:
    center_id: str
    prior: ConvexPolygon
    local_velocity: Point
    ports: Mapping[str, tuple[Fraction, Fraction]]
    port_directions: Mapping[str, str]
    sensor_radius: Fraction
    model_radius: Fraction

    @staticmethod
    def from_config(raw: Mapping[str, object]) -> "LocalChartSpec":
        prior_raw = raw["prior"]  # type: ignore[assignment]
        prior = ConvexPolygon.rectangle(prior_raw["xmin"], prior_raw["xmax"], prior_raw["ymin"], prior_raw["ymax"])
        velocity_raw = raw["local_velocity"]  # type: ignore[assignment]
        velocity = (q(velocity_raw[0]), q(velocity_raw[1]))
        ports: dict[str, tuple[Fraction, Fraction]] = {}
        directions: dict[str, str] = {}
        for port_raw in raw["ports"]:  # type: ignore[index]
            name = str(port_raw["name"])
            row_raw = port_raw["row"]
            ports[name] = (q(row_raw[0]), q(row_raw[1]))
            directions[name] = str(port_raw["direction"])
        return LocalChartSpec(
            center_id=str(raw["center_id"]),
            prior=prior,
            local_velocity=velocity,
            ports=ports,
            port_directions=directions,
            sensor_radius=q(raw["sensor_radius"]),
            model_radius=q(raw["model_radius"]),
        )

    def public_dict(self) -> dict[str, object]:
        return {
            "center_id": self.center_id,
            "ports": {
                name: {
                    "row": [fraction_text(v) for v in row],
                    "direction": self.port_directions[name],
                }
                for name, row in self.ports.items()
            },
            "sensor_radius": fraction_text(self.sensor_radius),
            "model_radius": fraction_text(self.model_radius),
        }
