from __future__ import annotations

from dataclasses import dataclass

from .return_observer import ReturnObserver


@dataclass(frozen=True)
class ClockCertificate:
    level: int
    requested_closures: int
    closure_count: int
    crossing_count: int
    words: tuple[tuple[str, ...], ...]
    positions: tuple[float, ...]
    residuals: tuple[float, ...]

    @property
    def one_tick_per_return(self) -> bool:
        return self.closure_count == self.requested_closures

    @property
    def word_consistent(self) -> bool:
        return bool(self.words) and len(set(self.words)) == 1

    def to_dict(self) -> dict[str, object]:
        return {
            "level": self.level,
            "requested_closures": self.requested_closures,
            "closure_count": self.closure_count,
            "crossing_count": self.crossing_count,
            "words": [list(word) for word in self.words],
            "positions": list(self.positions),
            "residuals": list(self.residuals),
            "one_tick_per_return": self.one_tick_per_return,
            "word_consistent": self.word_consistent,
        }


class ReturnClock:
    """One causal scale tick is emitted only after a complete oriented return."""

    def __init__(self, level: int) -> None:
        if level < 1:
            raise ValueError("level must be positive")
        self.level = int(level)
        self.count = 2 ** self.level
        self.observer = ReturnObserver(1.0 / float(self.count))

    def certificate(self, closures: int) -> ClockCertificate:
        values = self.observer.run_until_closures(int(closures))
        return ClockCertificate(
            level=self.level,
            requested_closures=int(closures),
            closure_count=len(values),
            crossing_count=len(self.observer.events),
            words=tuple(item.word for item in values),
            positions=tuple(float(item.position) for item in values),
            residuals=tuple(float(item.residual) for item in values),
        )
