from dataclasses import dataclass

from ..calculators.datatypes.avarage_true_range import AverageTrueRange
from ..calculators.datatypes.simple_moving_average import SimpleMovingAverage


@dataclass
class Indicator:
    pass


@dataclass
class AbsIndicator(Indicator):
    true_range: AverageTrueRange
    sma_50: SimpleMovingAverage
    sma_200: SimpleMovingAverage
