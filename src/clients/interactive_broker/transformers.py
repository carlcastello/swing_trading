from datetime import UTC, datetime
from decimal import Decimal
from enum import Enum
from typing import Union

from dacite import Config, from_dict

from clients.interactive_broker.datatypes.common import (OrderSide,
                                                         OrderStatus,
                                                         OrderType,
                                                         SecurityType,
                                                         TimeInForce)

from .constant import EXT_OPERATOR
from .datatypes.get_order import GetOrderResponse, GetOrdersResponse
from .datatypes.place_orders import (Candle, MarketDataHistoryResponse,
                                     MarketDataSnapshotResponse,
                                     PlaceOrderRequest, PlaceOrderResponse,
                                     PlaceOrderWithMessageResponse)


def market_data_snapshot_json_response__to__market_data_snapshot_respose(response: dict):
    return MarketDataSnapshotResponse(
        con_id=response['conid'],
        last_price=Decimal(response['31']),
        symbol=Decimal(response['55']),
        bid_price=Decimal(response['84']),
        ask_price=Decimal(response['86']),
    )


def candle_json_response__to__candle_response(candle_response: dict) -> Candle:
    return Candle(
        open=Decimal(candle_response['o']),
        close=Decimal(candle_response['c']),
        high=Decimal(candle_response['h']),
        low=Decimal(candle_response['l']),
        volume=Decimal(candle_response['v']),
        time=datetime.fromtimestamp(candle_response['t'] / 1000)
    )


def market_data_history_json_response__to__market_data_history_response(response: dict) -> MarketDataHistoryResponse:
    return MarketDataHistoryResponse(
        symbol=response['symbol'],
        data=[
            candle_json_response__to__candle_response(data)
            for data in response['data']
        ]
    )


def place_order_request__to__json_request(request: PlaceOrderRequest) -> dict:
    return {
        "orders": [
            {
                "acctId": order.account_id,
                "conid": order.con_id,
                "conidex": order.con_id_ex,
                "extOperator": EXT_OPERATOR,
                "secType": order.security_type,
                "cOID": order.customer_order_id,
                "parentId": order.parent_id,
                "orderType": order.order_type.value,
                "listingExchange": order.listing_exchange.value if order.listing_exchange else None,
                "isSingleGroup": order.is_single_group,
                "outsideRTH": order.outside_rth,
                "price": (
                    float(str(order.price))
                    if order.price is not None else None
                ),
                "auxPrice": order.auxPrice,
                "side": order.side.value,
                "ticker": order.ticker,
                "tif": order.time_in_force.value,
                "trailingAmt": order.trailing_amount,
                "trailingType": order.trailing_type.value if order.trailing_type else None,
                "referrer": order.referrer,
                "quantity": order.quantity,
                "cashQty": order.cash_quantity,
                "fxQty": order.fx_quantity,
                "useAdaptive": order.use_adaptive,
                "isCcyConv": order.is_ccy_conv,
                "allocationMethod": order.allocation_method,
                "strategy": order.strategy,
                "strategyParameters": order.strategy_parameters,
            }
            for order in request.orders
        ]
    }


def place_order_json_response__to__place_order_response(
    response: list[dict]
) -> list[Union[PlaceOrderResponse, PlaceOrderWithMessageResponse]]:
    order_responses: list[Union[PlaceOrderResponse,
                                PlaceOrderWithMessageResponse]] = []

    for order_response in response:
        if order_response.get('id'):
            order_responses.append(
                from_dict(
                    data_class=PlaceOrderWithMessageResponse,
                    data=order_response,
                    config=Config(
                        cast=[Enum]
                    )
                )
            )
        else:
            order_responses.append(
                from_dict(
                    data_class=PlaceOrderResponse,
                    data=order_response,
                    config=Config(
                        cast=[Enum]
                    )
                )
            )

    return order_responses


def _order_json_to_order_response(order: dict) -> GetOrderResponse:
    return GetOrderResponse(
        order_id=order['orderId'],
        con_id_ex=order.get('conidex'),
        con_id=order['conid'],
        description_one=order['description1'],
        listing_exchange=order['listingExchange'],
        currency=order['cashCcy'],
        account=order['acct'],
        security_type=order['secType'],
        order_description=order['orderDesc'],
        size_and_fills=order['sizeAndFills'],
        ticker=order['ticker'],
        remaining_quantity=Decimal(order['remainingQuantity']),
        filled_quantity=Decimal(order['filledQuantity']),
        company_name=order['companyName'],
        status=OrderStatus(order['status']),
        average_price=Decimal(order['price']),
        original_order_type=OrderType(order['origOrderType']),
        support_tax_opt=order['supportsTaxOpt'],
        last_execution_time=datetime.strptime(
            order['lastExecutionTime'], "%y%m%d%H%M%S").replace(tzinfo=UTC),
        last_execution_time_r=datetime.fromtimestamp(
            order['last_execution_time_r'] / 1000, tz=UTC),
        order_type=OrderType(order['orderType']),
        time_in_force=TimeInForce(order['timeInForce']),
        side=OrderSide(order['side']),
        order_reference=order['order_ref']
    )


def get_active_orders_json_response__to__get_active_orders_response(
    response: dict
) -> GetOrdersResponse:
    return GetOrdersResponse(
        orders=[
            _order_json_to_order_response(order) for order in response.get('orders', [])
        ]
    )
