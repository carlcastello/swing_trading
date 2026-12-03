from dataclasses import dataclass


@dataclass
class SimpleMovingAverage:
    n: int
    value: float
