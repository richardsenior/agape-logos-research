from __future__ import annotations

from mrk_core.return_observer import ReturnObserver
from mrk_core.ring import Pair, cayley_step, power, scalar_compound


def test_cayley_step_has_unit_norm() -> None:
    for count in [8, 32, 128, 1024]:
        item = cayley_step(1.0 / count)
        assert abs(item.norm_sq() - 1.0) < 1e-14


def test_power_and_inverse_roundtrip() -> None:
    item = power(cayley_step(1.0 / 64.0), 123)
    back = item * item.inverse()
    assert back.distance(Pair.one()) < 1e-12


def test_scalar_compound_refines_stably() -> None:
    values = [scalar_compound(2**level) for level in range(4, 12)]
    assert all(left < right for left, right in zip(values[:-1], values[1:], strict=True))
    assert values[-1] - values[-2] < values[1] - values[0]


def test_return_word_and_carry() -> None:
    observer = ReturnObserver(1.0 / 256.0)
    closures = observer.run_until_closures(3)
    assert len(closures) == 3
    assert {item.word for item in closures} == {("A_down", "B_down", "A_up", "B_up")}
    assert max(item.residual for item in closures) < 1e-12
    assert all(left.position < right.position for left, right in zip(closures[:-1], closures[1:], strict=True))
