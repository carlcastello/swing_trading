
from typing import Optional

from clients.ib_async.datatypes.historical_bars import HistoricalBar
from common.services.datatypes.symbol_settings import SymbolSettings
from ticker_analysis.services.analysis.asymmetric_breakout_analysis import \
    AsymmetricBreakoutStrategyAnalysis

from .datatypes.analysis_results import AnalysisResults
from .datatypes.indicator import Indicator
from .datatypes.strategy_settings import (AsymmetricBreakoutStrategySetting,
                                          StragegySettings)


class AnalysisService:

    def __init__(self):
        self._abs_analysis = AsymmetricBreakoutStrategyAnalysis()

    def analyze_candles_on_strategy(
        self,
        symbol_settings: SymbolSettings,
        historical_bars: list[HistoricalBar],
        strategy: StragegySettings,
        indicator: Indicator,
    ) -> Optional[AnalysisResults]:
        if isinstance(strategy, AsymmetricBreakoutStrategySetting):
            return self._abs_analysis.calculate(
                historical_bars=historical_bars,
                indicator=indicator,
                strategy=strategy,
                symbol=symbol_settings.symbol,
            )
        raise ValueError(
            f"Unsupported strategy type: {type(strategy).__name__}")
