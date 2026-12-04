from dataclasses import dataclass
from datetime import datetime

from .contract import Contract


@dataclass
class RealTimeBar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class RealTimeBars:
    request_id: int
    contract: Contract
    bar_size: int
    what_to_show: str
    use_rth: bool

    bars: list[RealTimeBar]
