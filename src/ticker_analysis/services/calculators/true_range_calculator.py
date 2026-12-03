from decimal import Decimal

from clients.interactive_broker.datatypes.place_orders import Candle

from .datatypes.true_range import TrueRange


class TrueRangeCalculator:

    def calculate(self, candles: list[Candle]) -> TrueRange:
        return TrueRange(
            actual=Decimal('0.00'),
            average=Decimal('0.00'),
        )
