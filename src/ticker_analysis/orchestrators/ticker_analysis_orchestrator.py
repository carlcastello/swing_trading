from typing import Optional

from clients.ib_async.datatypes.historical_bars import HistoricalBar
from common.services.symbol_settings_service import SymbolSettingsService

from ..services.analysis_service import AnalysisService
from ..services.communication_service import CommunicationService
from ..services.datatypes.analysis_results import AnalysisResults
from ..services.historical_market_data_service import \
    HistoricalMarketDataService
from ..services.indicator_service import IndicatorService
from ..services.strategy_settings_service import StrategySettingsService


class TickerAnalysisOrchestrator:
    def __init__(
        self,
    ) -> None:
        self._symbol_settings_service = SymbolSettingsService()
        self._strategy_settings_service = StrategySettingsService()
        self._indicator_service = IndicatorService()
        self._analysis_service = AnalysisService()
        self._historical_bars_service = HistoricalMarketDataService()
        self._communication_service = CommunicationService()

    def analyze(
        self,
        symbol: str,
        historical_bars: list[HistoricalBar],
    ) -> Optional[AnalysisResults]:
        symbol_settings = self._symbol_settings_service.get_symbol_settings(
            symbol=symbol
        )
        if symbol_settings is None:
            raise ValueError(f"No symbol settings found for symbol: {symbol}")

        historical_bars = self._historical_bars_service.get_daily_historical_bars(
            symbol_settings=symbol_settings
        )

        strategy = (
            self._strategy_settings_service
            .get_strategy_setting_by_symbol_settings_id(
                symbol_settings_id=symbol_settings.id
            )
        )

        indicator = self._indicator_service.calculate(
            historical_bars=historical_bars,
            strategy=strategy,
        )

        results = self._analysis_service.analyze_candles_on_strategy(
            symbol_settings=symbol_settings,
            historical_bars=historical_bars,
            strategy=strategy,
            indicator=indicator,
        )

        if results is not None:
            self._communication_service.notify_on_analysis_results(results)

        return results
