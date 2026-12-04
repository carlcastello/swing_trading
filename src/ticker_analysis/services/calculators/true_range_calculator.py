from decimal import Decimal

from clients.ib_async.datatypes.historical_bars import HistoricalBar

from .datatypes.avarage_true_range import AverageTrueRange


class TrueRangeCalculator:

    def calculate(
        self,
        historical_bars: list[HistoricalBar],
    ) -> AverageTrueRange:
        if not historical_bars:
            raise ValueError(
                "At least one historical bar is required to calculate true range")

        true_ranges: list[Decimal] = []
        for index, historical_bar in enumerate(historical_bars):
            high = Decimal(str(historical_bar.high))
            low = Decimal(str(historical_bar.low))
            ranges = [high - low]
            if index > 0:
                previous_close = Decimal(
                    str(historical_bars[index - 1].close)
                )
                ranges.extend((
                    abs(high - previous_close),
                    abs(low - previous_close),
                ))
            true_ranges.append(max(ranges))

        return AverageTrueRange(
            period=len(historical_bars),
            true_range=true_ranges[-1],
            average_true_range=(
                sum(true_ranges, start=Decimal("0")) / len(true_ranges)
            ),
        )
