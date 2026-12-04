from typing import Optional

from clients.ib_async.datatypes.historical_bars import HistoricalBar

from ..datatypes.analysis_results import AnalysisResults, BreakoutDirection
from ..datatypes.indicator import AbsIndicator
from ..datatypes.strategy_settings import AsymmetricBreakoutStrategySetting


class AsymmetricBreakoutStrategyAnalysis:
    def calculate(
        self,
        historical_bars: list[HistoricalBar],
        indicator: AbsIndicator,
        strategy: AsymmetricBreakoutStrategySetting,
        symbol: str,
    ) -> Optional[AnalysisResults]:
        if len(historical_bars) <= strategy.breakout_period:
            raise ValueError(
                f"At least {strategy.breakout_period + 1} historical bars are required "
                "to determine a breakout"
            )

        current = historical_bars[-1]
        lookback = historical_bars[-(strategy.breakout_period + 1):-1]

        if current.close > max(bar.high for bar in lookback):
            direction = BreakoutDirection.BULLISH
        elif current.close < min(bar.low for bar in lookback):
            if indicator.sma_50.value <= indicator.sma_200.value:
                return None
            direction = BreakoutDirection.BEARISH
        else:
            return None

        return AnalysisResults(
            direction=direction,
            indicator=indicator,
            symbol=symbol,
        )
