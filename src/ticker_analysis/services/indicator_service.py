from clients.ib_async.datatypes.historical_bars import HistoricalBar

from .calculators.simple_moving_average_calculator import \
    SimpleMovingAverageCalculator
from .calculators.true_range_calculator import TrueRangeCalculator
from .datatypes.indicator import AbsIndicator, Indicator
from .datatypes.strategy_settings import AsymmetricBreakoutStrategySetting


class IndicatorService:
    def __init__(self):
        self._true_range_calculator = TrueRangeCalculator()
        self._sma_calculator = SimpleMovingAverageCalculator()

    def calculate(
        self,
        historical_bars: list[HistoricalBar],
        strategy: AsymmetricBreakoutStrategySetting,
    ) -> Indicator:
        required = strategy.sma_regime.slow_period
        if len(historical_bars) < required:
            raise ValueError(
                f"At least {required} historical bars are required to calculate indicators"
            )

        fast_period = strategy.sma_regime.fast_period
        slow_period = strategy.sma_regime.slow_period
        atr_period = min(strategy.breakout_period, len(historical_bars))
        return AbsIndicator(
            true_range=self._true_range_calculator.calculate(
                historical_bars=historical_bars[-atr_period:]
            ),
            sma_50=self._sma_calculator.calculate(
                historical_bars=historical_bars[-fast_period:]
            ),
            sma_200=self._sma_calculator.calculate(
                historical_bars=historical_bars[-slow_period:]
            ),
        )
