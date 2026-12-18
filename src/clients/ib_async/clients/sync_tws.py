import time
from datetime import date, datetime
from datetime import time as datetime_time
from threading import Lock
from typing import Iterable, Optional, Union

from ib_async import IB, Stock

from ..datatypes.historical_bars import (GetHistoricalBarsRequest,
                                         GetHistoricalBarsResponse,
                                         HistoricalBar)
from ..settings import TWS_HISTORICAL_DATA_TIMEOUT, TWS_HOST, TWS_PORT
from .base import HistoricalDataClient


class SyncTwsClient(HistoricalDataClient):
    HISTORICAL_REQUEST_DELAY_SECONDS = 5.0
    _request_lock = Lock()

    def __init__(
        self,
        client_id: int,
    ) -> None:
        self._client_id = client_id
        self._client = IB()
        self._last_request_completed_at: Optional[float] = None

    def connect(self) -> None:
        if self._client.isConnected():
            return

        self._client.connect(
            host=TWS_HOST,
            port=TWS_PORT,
            clientId=self._client_id,
        )

    def ensure_connected(self) -> None:
        if not self._client.isConnected():
            self.connect()

    def get_historical_bars(
        self,
        request: GetHistoricalBarsRequest,
    ) -> GetHistoricalBarsResponse:
        if self._last_request_completed_at is not None:
            elapsed = time.monotonic() - self._last_request_completed_at
            remaining_delay = self.HISTORICAL_REQUEST_DELAY_SECONDS - elapsed
            if remaining_delay > 0:
                time.sleep(remaining_delay)

        with self._request_lock:
            try:
                self.ensure_connected()
                bars = self._client.reqHistoricalData(
                    contract=Stock(
                        symbol=request.contract.symbol,
                        exchange=request.contract.exchange,
                        currency=request.contract.currency,
                    ),
                    endDateTime=request.end_datetime.strftime(
                        "%Y%m%d %H:%M:%S US/Eastern"
                    ),
                    durationStr=request.duration,
                    barSizeSetting=request.bar_size,
                    whatToShow=request.what_to_show,
                    useRTH=request.use_rth,
                    formatDate=2,
                    keepUpToDate=False,
                    chartOptions=[],
                    timeout=TWS_HISTORICAL_DATA_TIMEOUT,
                )
            finally:
                if self._client.isConnected():
                    self._client.disconnect()

        self._last_request_completed_at = time.monotonic()

        return GetHistoricalBarsResponse(
            contract=request.contract,
            bars=self._to_bars(bars),
        )

    @staticmethod
    def _to_bars(historical_bars: Iterable) -> list[HistoricalBar]:
        def to_datetime(value: Union[date, datetime]) -> datetime:
            if isinstance(value, datetime):
                return value
            return datetime.combine(value, datetime_time.min)

        return [
            HistoricalBar(
                timestamp=to_datetime(historical_bar.date),
                open=historical_bar.open,
                high=historical_bar.high,
                low=historical_bar.low,
                close=historical_bar.close,
                volume=historical_bar.volume,
            )
            for historical_bar in historical_bars
        ]
