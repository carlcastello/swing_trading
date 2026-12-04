from abc import ABC, abstractmethod

from ..datatypes.historical_bars import (GetHistoricalBarsRequest,
                                         GetHistoricalBarsResponse)


class IBAsyncClient(ABC):
    """Base type for selectable local, synchronous, and asynchronous clients."""


class HistoricalDataClient(IBAsyncClient):
    @abstractmethod
    def get_historical_bars(
        self,
        request: GetHistoricalBarsRequest,
    ) -> GetHistoricalBarsResponse:
        raise NotImplementedError
