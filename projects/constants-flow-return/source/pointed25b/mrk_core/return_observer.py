from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

from .ring import Pair, cayley_step


Channel = Literal["first", "second"]
Direction = Literal["up", "down"]


@dataclass(frozen=True)
class CrossingEvent:
    index: int
    position: float
    channel: Channel
    direction: Direction
    token: str
    first_value: float
    second_value: float

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ClosureEvent:
    winding: int
    position: float
    residual: float
    word: tuple[str, ...]

    def to_dict(self) -> dict[str, object]:
        value = asdict(self)
        value["word"] = list(self.word)
        return value


class ReturnObserver:
    """Streaming observer of zero events and complete oriented returns."""

    def __init__(self, step: float) -> None:
        if step <= 0.0:
            raise ValueError("step must be positive")
        self.step_size = float(step)
        self.update = cayley_step(step)
        self.state = Pair.one()
        self.position = 0.0
        self.events: list[CrossingEvent] = []
        self.closures: list[ClosureEvent] = []
        self._word: list[str] = []
        self.steps = 0

    @staticmethod
    def _crossed(left: float, right: float) -> bool:
        if left == 0.0:
            return False
        return right == 0.0 or left * right < 0.0

    @staticmethod
    def _fraction(left: float, right: float) -> float:
        denom = abs(left) + abs(right)
        return 0.0 if denom == 0.0 else abs(left) / denom

    def _register(
        self,
        channel: Channel,
        previous_value: float,
        current_value: float,
        previous_state: Pair,
        current_state: Pair,
    ) -> None:
        fraction = self._fraction(previous_value, current_value)
        position = self.position + fraction * self.step_size
        direction: Direction = "up" if current_value > previous_value else "down"
        prefix = "A" if channel == "first" else "B"
        token = f"{prefix}_{direction}"
        interpolated = Pair(
            previous_state.x + fraction * (current_state.x - previous_state.x),
            previous_state.y + fraction * (current_state.y - previous_state.y),
        ).normalized()
        event = CrossingEvent(
            index=len(self.events),
            position=float(position),
            channel=channel,
            direction=direction,
            token=token,
            first_value=float(interpolated.x),
            second_value=float(interpolated.y),
        )
        self.events.append(event)
        self._word.append(token)

        if channel == "second" and direction == "up" and interpolated.x > 0.0:
            residual = interpolated.distance(Pair.one())
            closure = ClosureEvent(
                winding=len(self.closures) + 1,
                position=float(position),
                residual=float(residual),
                word=tuple(self._word),
            )
            self.closures.append(closure)
            self._word.clear()

    def step_once(self) -> None:
        previous = self.state
        current = self.update * previous
        if self._crossed(previous.x, current.x):
            self._register("first", previous.x, current.x, previous, current)
        if self._crossed(previous.y, current.y):
            self._register("second", previous.y, current.y, previous, current)
        self.state = current
        self.position += self.step_size
        self.steps += 1

    def run_until_closures(self, count: int, max_steps: int = 20_000_000) -> tuple[ClosureEvent, ...]:
        if count <= 0:
            return tuple()
        while len(self.closures) < count and self.steps < max_steps:
            self.step_once()
        if len(self.closures) < count:
            raise RuntimeError("required returns were not reached")
        return tuple(self.closures)

    def pending_word(self) -> tuple[str, ...]:
        return tuple(self._word)
