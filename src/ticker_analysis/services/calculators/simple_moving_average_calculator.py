from decimal import Decimal

from clients.ib_async.datatypes.historical_bars import HistoricalBar

from .datatypes.simple_moving_average import SimpleMovingAverage


class SimpleMovingAverageCalculator:
    def calculate(
        self,
        historical_bars: list[HistoricalBar],
    ) -> SimpleMovingAverage:
        if not historical_bars:
            raise ValueError(
                "At least one historical bar is required to calculate an SMA"
            )

        return SimpleMovingAverage(
            n=len(historical_bars),
            value=sum(
                (Decimal(str(bar.close)) for bar in historical_bars),
                start=Decimal("0")
            ) / len(historical_bars),
        )
