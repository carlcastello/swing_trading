
from datetime import datetime
from typing import Optional, Union, cast

import requests
# Disable SSL Warnings
import urllib3

from utils.collections import remove_empty_lists, remove_none

from .datatypes.get_order import GetOrdersResponse
from .datatypes.place_orders import (MarketDataHistoryRequest,
                                     MarketDataHistoryResponse,
                                     MarketDataSnapshotRequest,
                                     MarketDataSnapshotResponse,
                                     PlaceOrderRequest, PlaceOrderResponse,
                                     PlaceOrderWithMessageResponse)
from .exceptions import IBKRClientException
from .settings import IBKR_TRADING_ACCOUNT, IBKR_WEBCLIENT_API_URL
from .transformers import (
    get_active_orders_json_response__to__get_active_orders_response,
    market_data_history_json_response__to__market_data_history_response,
    market_data_snapshot_json_response__to__market_data_snapshot_respose,
    place_order_json_response__to__place_order_response,
    place_order_request__to__json_request)

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class IBKRWebClient:
    def __init__(self):
        pass

    def _get(self, url: str, params: Optional[dict] = None) -> dict:
        response = requests.get(
            url=url,
            params=params,
            verify=False
        )
        response.raise_for_status()
        return cast(dict, response.json())

    def _post(self, url: str, params: Optional[dict] = None, body: Optional[dict] = None) -> Union[dict, list[dict]]:
        response = requests.post(
            url=url,
            params=params,
            json=remove_none(remove_empty_lists(body)),
            verify=False
        )
        response.raise_for_status()
        return cast(Union[dict, list[dict]], response.json())

    def _delete(self, url: str, params: Optional[dict] = None) -> dict:
        response = requests.delete(
            url=url,
            params=params,
            verify=False
        )
        response.raise_for_status()
        return cast(dict, response.json())

    def get_maket_data_snapshot(self, request: MarketDataSnapshotRequest) -> list[MarketDataSnapshotResponse]:
        response = self._get(
            url=f"{IBKR_WEBCLIENT_API_URL}/iserver/marketdata/snapshot",
            params={
                'conids': request.con_ids,
                'fields': request.fields,
            }
        )

        return [
            market_data_snapshot_json_response__to__market_data_snapshot_respose(
                response
            ) for response in response
        ]

    def get_historical_data(self, request: MarketDataHistoryRequest) -> MarketDataHistoryResponse:
        response = self._get(
            url=f"{IBKR_WEBCLIENT_API_URL}/iserver/marketdata/history/",
            params={
                "conid": request.con_id,
                "period": request.period.value,
                "bar": request.bar.value,
                "outsideRth": request.outside_rth,
                "barType": request.bar_type.value
            }
        )
        return market_data_history_json_response__to__market_data_history_response(response)

    def place_orders(self, request: PlaceOrderRequest) -> list[Union[PlaceOrderResponse, PlaceOrderWithMessageResponse]]:
        response = self._post(
            url=f'{IBKR_WEBCLIENT_API_URL}/iserver/account/{IBKR_TRADING_ACCOUNT}/orders/',
            body=place_order_request__to__json_request(request=request)
        )

        if isinstance(response, dict) and response.get('error'):
            raise IBKRClientException(response.get('error'))

        return place_order_json_response__to__place_order_response(response=cast(list[dict], response))

    def get_orders(self) -> GetOrdersResponse:
        response = self._get(
            url=f'{IBKR_WEBCLIENT_API_URL}/iserver/account/orders/'
        )
        return get_active_orders_json_response__to__get_active_orders_response(response=response)

    def cancel_open_order(self, order_id: str) -> None:
        self._delete(
            url=f'{IBKR_WEBCLIENT_API_URL}/iserver/account/{IBKR_TRADING_ACCOUNT}/orders/{order_id}/'
        )
        return None

    def get_active_trial_datetime(self, move_current: bool = False) -> datetime:
        response = self._get(
            url=f"{IBKR_WEBCLIENT_API_URL}/trials/record/current_datetime",
            params={
                "move_current": move_current
            }
        )

        return datetime.fromisoformat(response['current'])

    def tickle(self) -> dict:
        return cast(
            dict,
            self._post(url=f"{IBKR_WEBCLIENT_API_URL}/tickle")
        )
