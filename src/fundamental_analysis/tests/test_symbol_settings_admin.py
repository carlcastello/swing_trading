from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class SymbolSettingsQueueAdminTests(TestCase):
    def setUp(self) -> None:
        self.user = get_user_model().objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="password",
        )
        self.client.force_login(self.user)
        self.url = reverse("symbol-settings-queue")

    def test_displays_configured_symbol_settings_and_select_all(self) -> None:
        response = self.client.get(self.url)

        self.assertEqual(200, response.status_code)
        self.assertContains(response, "AARD")
        self.assertContains(response, 'id="select-all-symbols"')

    def test_admin_index_links_to_queue_page(self) -> None:
        response = self.client.get(reverse("admin:index"))

        self.assertContains(response, self.url)

    @patch(
        "fundamental_analysis.admin."
        "classify_company_announcements_manually_task.delay"
    )
    def test_queues_manual_classification_for_selected_symbols(
        self,
        delay,
    ) -> None:
        response = self.client.post(
            self.url,
            {"symbols": ["AARD"], "action": "manual"},
        )

        self.assertRedirects(response, self.url)
        delay.assert_called_once_with(symbol="AARD")

    @patch(
        "fundamental_analysis.admin.classify_company_announcements_task.delay"
    )
    def test_queues_automatic_classification_for_selected_symbols(
        self,
        delay,
    ) -> None:
        response = self.client.post(
            self.url,
            {"symbols": ["AARD"], "action": "automatic"},
        )

        self.assertRedirects(response, self.url)
        delay.assert_called_once_with(symbol="AARD")

    def test_requires_at_least_one_selected_symbol(self) -> None:
        response = self.client.post(self.url, {"action": "manual"})

        self.assertEqual(200, response.status_code)
        self.assertContains(response, "Select at least one symbol setting.")
