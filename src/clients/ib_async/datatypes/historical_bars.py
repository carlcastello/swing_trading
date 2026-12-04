from dataclasses import dataclass
from datetime import datetime


@dataclass
class HistoricalBar:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


@dataclass
class Contract:
    symbol: str
    exchange: str
    currency: str


@dataclass
class GetHistoricalBarsRequest:
    contract: Contract
    end_datetime: datetime
    duration: str
    bar_size: str
    what_to_show: str
    use_rth: bool


@dataclass
class GetHistoricalBarsResponse:
    contract: Contract
    bars: list[HistoricalBar]
