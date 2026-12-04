
from typing import Union

from ..exceptions import InvalidSymbolSettingsIdError
from .constants import STRATEGY_SETTINGS
from .datatypes.strategy_settings import AsymmetricBreakoutStrategySetting


class StrategySettingsService:

    def get_strategy_setting_by_symbol_settings_id(
        self,
        symbol_settings_id: str
    ) -> Union[AsymmetricBreakoutStrategySetting]:

        strategy_settings = [
            setting for setting in STRATEGY_SETTINGS
            if setting.symbol_settings_id == symbol_settings_id
        ]

        if not strategy_settings or len(strategy_settings) == 0:
            raise InvalidSymbolSettingsIdError(
                f"No strategy setting found for symbol_settings_id: {symbol_settings_id}"
            )

        return strategy_settings[0]
