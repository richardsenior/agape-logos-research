from __future__ import annotations

import json
from pathlib import Path

from mrk_core.domains import RelationalDomain, elementary_charts
from mrk_core.experiment import run_protocol
from mrk_core.predictive_rank import certify_predictive_rank


ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config" / "frozen_protocol.json").read_text(encoding="utf-8"))


def _domain(name: str, suite: str = "main_domains") -> RelationalDomain:
    raw = next(item for item in CONFIG[suite] if item["name"] == name)
    return RelationalDomain.from_dict(raw)


def _certificate(domain: RelationalDomain):
    return certify_predictive_rank(
        domain,
        CONFIG["training_horizons"],
        CONFIG["holdout_horizons"],
        CONFIG["stability_window"],
        CONFIG["state_test_radius"],
        CONFIG["state_test_limit"],
    )


def test_zero_one_and_duplicate_ranks() -> None:
    assert _certificate(_domain("sealed_single_channel")).selected_rank == 0
    assert _certificate(_domain("single_predictive_channel")).selected_rank == 1
    duplicate = _certificate(_domain("duplicated_view_of_one_relation"))
    assert duplicate.selected_rank == 1
    assert duplicate.raw_dimension == 2


def test_horizon_reveals_independent_directions() -> None:
    dual = _certificate(_domain("delayed_dual_relation"))
    triad = _certificate(_domain("delayed_triad_relation"))
    quad = _certificate(_domain("delayed_quad_relation"))
    assert dict(dual.rank_curve)[1] == 1
    assert dict(dual.rank_curve)[2] == 2
    assert dict(triad.rank_curve)[3] == 3
    assert dict(quad.rank_curve)[4] == 4
    assert dual.certified and triad.certified and quad.certified


def test_rank_is_invariant_under_unimodular_recharting() -> None:
    domain = _domain("delayed_triad_relation")
    base = _certificate(domain)
    for label, chart in elementary_charts(domain.raw_dimension):
        transformed = _certificate(domain.rechart(chart, label))
        assert transformed.selected_rank == base.selected_rank
        assert transformed.holdout_rank == base.holdout_rank
        assert transformed.certified == base.certified


def test_late_reveal_control_is_refused() -> None:
    control = _domain("late_reveal_six_channel_control", "negative_controls")
    certificate = _certificate(control)
    assert not certificate.certified
    assert certificate.selected_rank == 5
    assert certificate.holdout_rank == 6
    assert "new_future_direction_on_holdout" in str(certificate.refusal_reason)


def test_full_protocol_observes_multiple_admissible_ranks() -> None:
    result = run_protocol(CONFIG)
    assert result["certified_ranks"] == [0, 1, 2, 3, 4]
