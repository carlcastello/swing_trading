from datetime import date, datetime, time
from typing import Iterable, Union

from ib_async import Stock

from .datatypes.contract import Contract
from .datatypes.historical_bars import (GetHistoricalBarsRequest,
                                        GetHistoricalBarsResponse,
                                        HistoricalBar)


def contract__to__stock(contract: Contract) -> Stock:
    return Stock(
        symbol=contract.symbol,
        exchange=contract.exchange.value,
        currency=contract.currency.value,
    )


def historical_bars__to__response(
    request: GetHistoricalBarsRequest,
    bars: Iterable,
) -> GetHistoricalBarsResponse:
    def _to_datetime(value: Union[date, datetime]) -> datetime:
        if isinstance(value, datetime):
            return value

        return datetime.combine(value, time.min)

    return GetHistoricalBarsResponse(
        contract=request.contract,
        bars=[
            HistoricalBar(
                timestamp=_to_datetime(historical_bar.date),
                open=historical_bar.open,
                high=historical_bar.high,
                low=historical_bar.low,
                close=historical_bar.close,
                volume=historical_bar.volume,
            )
            for historical_bar in bars
        ],
    )
