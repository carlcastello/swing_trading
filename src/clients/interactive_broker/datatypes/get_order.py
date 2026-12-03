from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Optional

from .common import (OrderSide, OrderStatus, OrderType, SecurityType,
                     TimeInForce)


@dataclass
class GetOrderResponse:
    order_id: str
    con_id_ex: Optional[str]
    con_id: int
    description_one: str
    listing_exchange: str
    currency: str
    account: str
    security_type: SecurityType
    order_description: str
    size_and_fills: str
    ticker: str
    remaining_quantity: Decimal
    filled_quantity: Decimal
    company_name: str
    status: OrderStatus
    average_price: Decimal
    original_order_type: OrderType
    support_tax_opt: str
    last_execution_time: datetime
    last_execution_time_r: datetime
    order_type: OrderType
    order_reference: str
    time_in_force: TimeInForce
    side: OrderSide


@dataclass
class GetOrdersResponse:
    orders: list[GetOrderResponse]
