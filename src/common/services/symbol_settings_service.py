from typing import Optional

from .constants import SYMBOL_SETTINGS
from .datatypes.symbol_settings import SymbolSettings


class SymbolSettingsService:

    def get_symbol_settings(self, symbol: str) -> Optional[SymbolSettings]:
        for setting in SYMBOL_SETTINGS:
            if setting.symbol.casefold() == symbol.casefold():
                return setting
        return None
