from dataclasses import dataclass
from decimal import Decimal


@dataclass
class AverageTrueRange:
    period: int
    true_range: Decimal
    average_true_range: Decimal
