from .constants import SYMBOL_SETTINGS


class SymbolSettingsService:

    def get_symbol_settings(self, symbol: str):
        for setting in SYMBOL_SETTINGS:
            if setting.symbol == symbol:
                return setting
        return None
