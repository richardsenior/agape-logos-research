from __future__ import annotations


def test_local_rank_depends_on_state_and_orientation(protocol_result: dict[str, object]) -> None:
    rows = {
        (row["anchor"], int(row["horizon"])): row
        for row in protocol_result["nonlinear_local_rows"]  # type: ignore[index]
    }
    symmetric = rows[("symmetric_zero", 2)]
    assert symmetric["scalar_rank"] == 1
    assert not symmetric["orientation_closed"]
    for anchor in ("off_center_q", "off_center_p"):
        row = rows[(anchor, 2)]
        assert row["scalar_rank"] == 2
        assert row["orientation_closed"]
        assert row["oriented_module_rank"] == 1
        assert len(set(row["rank_across_tolerances"])) == 1
        assert len(set(row["orientation_augmented_rank_across_tolerances"])) == 1
