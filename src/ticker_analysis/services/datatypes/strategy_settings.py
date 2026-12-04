from dataclasses import dataclass
from decimal import Decimal
from typing import Optional


@dataclass
class StragegySettings:
    pass


@dataclass
class SMARegimeConfig:
    fast_period: int = 50
    slow_period: int = 200


@dataclass
class CircuitBreakerConfig:
    lookback_period: int
    disable_threshold: Decimal
    enable_threshold: Decimal


@dataclass
class AsymmetricBreakoutStrategySetting(StragegySettings):
    symbol_settings_id: str
    breakout_period: int
    holding_period: int
    sma_regime: SMARegimeConfig
    circuit_breaker: Optional[CircuitBreakerConfig]
