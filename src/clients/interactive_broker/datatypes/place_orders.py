from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum, unique
from typing import Optional

from .common import (Exchange, OrderSide, OrderStatus, OrderType, SecurityType,
                     TimeInForce)


@dataclass
class MarketDataSnapshotRequest:
    con_ids: list[str]
    since: int
    fields: list[str]


@dataclass
class MarketDataSnapshotResponse:
    con_id: str
    last_price: Decimal
    symbol: Decimal
    bid_price: Decimal
    ask_price: Decimal


@unique
class Period(Enum):
    ONE_DAY = "1d"
    ONE_MINUTE = "1m"
    FIVE_MINUTES = "5m"
    TEN_MINUTES = "10m"
    FIFTEEN_MINUTES = "15m"


@unique
class Bar(Enum):
    ONE_MINUTES = "1min"
    FIVE_MINUTES = "5min"
    TEN_MINUTES = "10min"
    FIFTEEN_MINUTES = "15min"


@unique
class BarType(Enum):
    MID_POINT = 'midpoint'


@dataclass
class MarketDataHistoryRequest:
    con_id: str
    exchange: Exchange
    period: Period
    bar: Bar
    outside_rth: bool
    bar_type: BarType


@dataclass
class Candle:
    open: Decimal
    close: Decimal
    high: Decimal
    low: Decimal
    volume: Decimal
    time: datetime


@dataclass
class MarketDataHistoryResponse:
    symbol: str
    data: list[Candle]


@unique
class TrailingType(Enum):
    AMOUNT = 'AMOUNT'
    PERCENTAGE = 'PERCENTAGE'


@dataclass
class Order:
    account_id: str
    con_id: int
    con_id_ex: Optional[str]
    manual_order_indicator: bool
    external_operator: str
    security_type: str
    customer_order_id: Optional[str]
    parent_id: Optional[str]
    order_type: OrderType
    listing_exchange: Optional[Exchange]
    is_single_group: bool
    outside_rth: bool
    price: Optional[Decimal]
    auxPrice: Optional[Decimal]
    side: OrderSide
    ticker: Optional[str]
    time_in_force: TimeInForce
    trailing_amount: Optional[Decimal]
    trailing_type: Optional[TrailingType]
    customer_account: Optional[str]
    is_pro_customer: Optional[bool]
    referrer: Optional[str]
    quantity: int
    cash_quantity: Optional[float]
    fx_quantity: Optional[float]
    use_adaptive: Optional[bool]
    is_ccy_conv: Optional[bool]
    allocation_method: Optional[str]
    manual_order_time: Optional[int]
    deactivated: Optional[bool]
    strategy: Optional[str]
    strategy_parameters: list[str]


@dataclass
class PlaceOrderRequest:
    orders: list[Order]


@dataclass
class PlaceOrderResponse:
    order_id: str
    order_status: OrderStatus
    encrypt_message: int


@dataclass
class PlaceOrderWithMessageResponse:
    id: str
    message: list[str]
    isSuppressed: bool
    messageIds: list[str]
