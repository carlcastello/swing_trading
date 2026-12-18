from unittest import TestCase

from common.services.datatypes.symbol_settings import (
    Currency,
    Exchange,
    SecurityType,
)
from common.services.constants import SYMBOL_SETTINGS
from common.services.symbol_settings_service import SymbolSettingsService


class SymbolSettingsServiceTest(TestCase):
    def test_contains_every_sec_fundamentals_symbol(self):
        self.assertEqual(38, len(SYMBOL_SETTINGS))
        self.assertEqual(
            38,
            len({setting.symbol for setting in SYMBOL_SETTINGS}),
        )

    def test_returns_aard_settings(self):
        settings = SymbolSettingsService().get_symbol_settings("aard")

        self.assertIsNotNone(settings)
        self.assertEqual(settings.symbol, "AARD")
        self.assertEqual(settings.company_name, "Aardvark Therapeutics, Inc.")
        self.assertIsNone(settings.contract_id)
        self.assertEqual(settings.security_type, SecurityType.STOCK)
        self.assertEqual(settings.exchange, Exchange.SMART)
        self.assertEqual(settings.currency, Currency.USD)
        self.assertEqual(settings.sec_id, "0001774857")

    def test_returns_another_dataset_symbol(self):
        settings = SymbolSettingsService().get_symbol_settings("zyme")

        self.assertIsNotNone(settings)
        self.assertEqual(settings.symbol, "ZYME")
        self.assertEqual(settings.sec_id, "0001937653")
