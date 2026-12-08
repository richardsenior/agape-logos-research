from __future__ import annotations

from math import sqrt

from mrk_core.lift import ModuleLift


def test_module_lifts_are_unimodular() -> None:
    for module_rank in range(0, 7):
        law = ModuleLift(module_rank)
        assert abs(law.determinant()) == 1
        assert law.to_dict()["full_lattice_readback"]


def test_rank_one_module_lift_recovers_named_auditor_value() -> None:
    law = ModuleLift(1)
    measured = float(law.to_dict()["final_ratio"])
    auditor = (1.0 + sqrt(5.0)) / 2.0
    assert abs(measured - auditor) < 1e-12
