from dataclasses import dataclass
from decimal import Decimal


@dataclass
class TrueRange:
    actual: Decimal
    average: Decimal
