from clients.interactive_broker.datatypes.place_orders import Candle

from .datatypes.simple_moving_average import SimpleMovingAverage


class SimpleMovingAverageCalculator:
    def __init__(self):
        pass

    def calculate(self, candles: list[Candle]) -> SimpleMovingAverage:
        return SimpleMovingAverage(n=len(candles), value=0.0)
