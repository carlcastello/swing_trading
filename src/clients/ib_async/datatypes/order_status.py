from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class OrderStatus:
    order_id: int
    order_reference: str
    status: str
    filled: float
    remaining: float
    avg_fill_price: float
    last_fill_price: float
    permanent_id: int
    parent_id: int
    client_id: int
    why_held: str
    mkt_cap_price: float
    occurred_at: Optional[datetime] = None
