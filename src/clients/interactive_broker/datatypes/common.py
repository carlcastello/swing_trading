from enum import Enum, unique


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
class OrderSide(Enum):
    BUY = "BUY"
    SELL = "SELL"
    ASSN = "ASSN"
    EXER = "EXER"


@unique
class TimeInForce(Enum):
    GTC = "GTC"
    OPG = "OPG"
    DAY = "DAY"
    IOC = "IOC"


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
class OrderType(Enum):
    LIMIT = 'LMT'
    MARKET = 'MKT'
    STOP = 'STP'
    STOP_LIMIT = 'STOP_LIMIT'
    MID_PRICE = 'MIDPRICE'
    TRAILING_ORDER = 'TRAIL'
    TRAILING_LIMIT = 'TRAILLMT'


@unique
class OrderStatus(Enum):
    INACTIVE = "inactive"
    PENDING_SUBMIT = "pending_submit"
    PRE_SUBMITTED = "pre_submitted"
    SUBMITTED = "submitted"
    FILLED = "filled"
    PENDING_CANCEL = "pending_cancel"
    CANCELLED = "cancelled"
    WARN_STATE = "warn_state"
    SORT_BY_TIME = "sort_by_time"
