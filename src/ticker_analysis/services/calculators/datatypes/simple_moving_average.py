from dataclasses import dataclass
from decimal import Decimal


@dataclass
class SimpleMovingAverage:
    n: int
    value: Decimal
