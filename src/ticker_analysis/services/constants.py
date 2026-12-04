
from .datatypes.strategy_settings import (AsymmetricBreakoutStrategySetting,
                                          SMARegimeConfig)

STRATEGY_SETTINGS: list[AsymmetricBreakoutStrategySetting] = [
    AsymmetricBreakoutStrategySetting(
        symbol_settings_id="spy-symbol-settings-uuid",
        breakout_period=20,
        holding_period=10,
        sma_regime=SMARegimeConfig(fast_period=50, slow_period=200),
        circuit_breaker=None,
    )
]
