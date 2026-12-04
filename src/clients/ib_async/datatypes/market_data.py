from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class MarketData:
    timestamp: datetime

    bid: Optional[float]
    bid_size: Optional[float]

    ask: Optional[float]
    ask_size: Optional[float]

    last: Optional[float]
    last_size: Optional[float]

    volume: Optional[float]

    high: Optional[float]
    low: Optional[float]

    close: Optional[float]
