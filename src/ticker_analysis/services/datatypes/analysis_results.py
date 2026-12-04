from dataclasses import dataclass
from enum import Enum

from .indicator import Indicator


class BreakoutDirection(Enum):
    BULLISH = "bullish"
    BEARISH = "bearish"
    NONE = "none"


@dataclass
class AnalysisResults:
    direction: BreakoutDirection
    indicator: Indicator
    symbol: str
