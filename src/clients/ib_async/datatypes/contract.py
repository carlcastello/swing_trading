from dataclasses import dataclass

from enum import unique, Enum


@unique
class Exchange(Enum):
    SMART = 'SMART'
    NYSE = 'NYSE'
    NASDAQ = 'NASDAQ'
    BATS = 'BATS'


@unique
class Currency(Enum):
    CAD = "CAD"
    USD = "USD"


@dataclass
class Contract:
    symbol: str
    exchange: Exchange
    currency: Currency
