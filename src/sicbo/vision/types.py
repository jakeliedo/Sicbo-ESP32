"""Value types for the vision pipeline."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DiceReading:
    """Confirmed reading of three dice, each value 1–6."""

    values: tuple[int, int, int]

    def __post_init__(self) -> None:
        for v in self.values:
            if not (1 <= v <= 6):
                raise ValueError(f"Dice value out of range: {v}")

    @property
    def total(self) -> int:
        return sum(self.values)

    @property
    def is_triplet(self) -> bool:
        return self.values[0] == self.values[1] == self.values[2]


class DetectionError(Exception):
    """Raised when dice cannot be reliably detected from the current frame."""
