from .datatypes.symbol_settings import (Currency, Exchange, SecurityType,
                                        SymbolSettings)

SYMBOL_SETTINGS = [
    SymbolSettings(
        id="spy-symbol-settings-uuid",
        symbol="SPY",
        contract_id=756733,
        security_type=SecurityType.STOCK,
        exchange=Exchange.SMART,
        currency=Currency.USD
    )
]
