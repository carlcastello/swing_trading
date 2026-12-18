from dataclasses import dataclass
from enum import Enum, unique
from typing import Optional


@unique
class Exchange(Enum):
    SMART = "SMART"
    AMEX = "AMEX"
    NYSE = "NYSE"
    CBOE = "CBOE"
    ISE = "ISE"
    CHX = "CHX"
    ARCA = "ARCA"
    ISLAND = "ISLAND"
    DRCTEDGE = "DRCTEDGE"
    BEX = "BEX"
    BATS = "BATS"
    EDGEA = "EDGEA"
    CSFBALGO = "CSFBALGO"
    JEFFALGO = "JEFFALGO"
    BYX = "BYX"
    IEX = "IEX"
    FOXRIVER = "FOXRIVER"
    TPLUS1 = "TPLUS1"
    NYSENAT = "NYSENAT"
    PSX = "PSX"


@unique
class SecurityType(Enum):
    STOCK = 'STK'
    INDEX = 'IND'
    CFD = 'CFD'
    FUTURE = 'FUT'
    OPTION = 'OPT'
    FUTURE_OPTION = 'FOP'
    BOND = 'BOND'
    MUTUAL_FUND = 'FUND'
    COMMODITY = "CMDTY"
    WARRANT = "WAR"
    DUTCH_WARRANT = "IOPT"


@unique
class Currency(Enum):
    USD = 'USD'


@dataclass
class SymbolSettings:
    id: str
    symbol: str
    company_name: str
    contract_id: Optional[int]
    security_type: SecurityType
    exchange: Exchange
    currency: Currency
    sec_id: Optional[str] = None
