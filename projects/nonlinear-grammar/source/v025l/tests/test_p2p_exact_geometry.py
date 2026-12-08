from __future__ import annotations

from fractions import Fraction

import pytest

from mrk_core.exact_geometry import ConvexPolygon, StripConstraint, identity2
from mrk_core.peer_atlas import LocalChartSpec, PeerAtlas


def _atlas(config: dict[str, object]) -> PeerAtlas:
    return PeerAtlas.from_config(config["peer_to_peer"]["peer_links"])


def test_affine_chart_roundtrip_is_exact(config: dict[str, object]) -> None:
    atlas = _atlas(config)
    path = atlas.compose_path(("CENTER_A", "CENTER_B", "CENTER_C"))
    cycle = path.then(path.inverse())
    assert cycle.matrix == identity2()
    assert cycle.offset == (Fraction(0), Fraction(0))


def test_composed_path_matches_two_direct_steps(config: dict[str, object]) -> None:
    atlas = _atlas(config)
    point = (Fraction(3, 7), Fraction(-2, 5))
    direct = atlas.compose_path(("CENTER_A", "CENTER_B", "CENTER_C")).apply(point)
    step = atlas.direct_map("CENTER_B", "CENTER_C").apply(
        atlas.direct_map("CENTER_A", "CENTER_B").apply(point)
    )
    assert direct == step


def test_strip_transport_matches_composed_map(config: dict[str, object]) -> None:
    atlas = _atlas(config)
    strip = StripConstraint.create("CENTER_A", [1, -2], "-3/4", "5/4")
    step = strip.transport(atlas.direct_map("CENTER_A", "CENTER_B"))
    step = step.transport(atlas.direct_map("CENTER_B", "CENTER_C"))
    composed = strip.transport(atlas.compose_path(("CENTER_A", "CENTER_B", "CENTER_C")))
    assert step.chart == composed.chart
    assert step.row == composed.row
    assert step.lower == composed.lower
    assert step.upper == composed.upper


def test_unimodular_atlas_preserves_polygon_area(config: dict[str, object]) -> None:
    atlas = _atlas(config)
    polygon = ConvexPolygon.rectangle(-2, 3, -1, 4)
    mapped = atlas.map_polygon(polygon, ("CENTER_A", "CENTER_B", "CENTER_C"))
    assert mapped.area == polygon.area


def test_shortest_path_is_peer_to_peer(config: dict[str, object]) -> None:
    atlas = _atlas(config)
    assert atlas.shortest_path("CENTER_A", "CENTER_C") == ("CENTER_A", "CENTER_B", "CENTER_C")


def test_looping_decoder_path_is_refused(config: dict[str, object]) -> None:
    atlas = _atlas(config)
    with pytest.raises(ValueError, match="loop"):
        atlas.compose_path(("CENTER_A", "CENTER_B", "CENTER_A"))


def test_unknown_decoder_edge_is_refused(config: dict[str, object]) -> None:
    atlas = _atlas(config)
    with pytest.raises(KeyError, match="no decoder edge"):
        atlas.direct_map("CENTER_A", "UNKNOWN")


def test_public_chart_spec_hides_prior_and_velocity(config: dict[str, object]) -> None:
    raw = config["peer_to_peer"]["local_charts"][0]
    public = LocalChartSpec.from_config(raw).public_dict()
    assert "ports" in public
    assert "prior" not in public
    assert "local_velocity" not in public
