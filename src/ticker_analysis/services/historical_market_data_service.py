from datetime import date, datetime
from typing import cast

from clients.ib_async.clients.base import HistoricalDataClient
from clients.ib_async.datatypes.historical_bars import (
    Contract, GetHistoricalBarsRequest, HistoricalBar)
from clients.ib_async.factory import IBAsyncClientFactory
from clients.ib_async.settings import TWS_HISTORICAL_DATA_CLIENT_ID
from common.services.datatypes.symbol_settings import SymbolSettings
from utils.datetime import NYSE_TIMEZONE, datetime_now_with_timezone


class HistoricalMarketDataService:
    def __init__(self) -> None:
        self._client = cast(
            HistoricalDataClient,
            IBAsyncClientFactory.get_client(
                HistoricalDataClient,
                client_id=TWS_HISTORICAL_DATA_CLIENT_ID,
            ),
        )

    def get_daily_historical_bars(
        self,
        symbol_settings: SymbolSettings,
    ) -> list[HistoricalBar]:

        today = datetime_now_with_timezone()

        request = GetHistoricalBarsRequest(
            contract=Contract(
                symbol=symbol_settings.symbol,
                exchange=symbol_settings.exchange.value,
                currency=symbol_settings.currency.value,
            ),
            end_datetime=datetime(
                today.year,
                today.month,
                today.day,
                16,
                0,
                tzinfo=NYSE_TIMEZONE,
            ),
            duration="1 Y",
            bar_size="1 day",
            what_to_show="TRADES",
            use_rth=True,
        )
        response = self._client.get_historical_bars(request=request)

        return response.bars
