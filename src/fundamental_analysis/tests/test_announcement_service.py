from datetime import date, datetime, timezone
from types import SimpleNamespace
from unittest import TestCase

from clients.sec import SecAnnouncement, SecSubmission
from common.services.datatypes.symbol_settings import SymbolSettings
from fundamental_analysis.services.announcement_service import AnnouncementService


class FakeAnnouncementRepository:
    def __init__(self, most_recent=None):
        self.most_recent = most_recent
        self.saved = None

    def find_most_recent_for_company(self, cik):
        return self.most_recent

    def save_announcement(self, announcement):
        self.saved = announcement
        return announcement


class FakeSecClient:
    def __init__(self, submissions, announcement=None):
        self.submissions = submissions
        self.announcement = announcement
        self.download_count = 0

    def fetch_recent_submissions(self, cik):
        return self.submissions

    def fetch_announcement(self, cik, submission):
        self.download_count += 1
        return self.announcement


class AnnouncementServiceTest(TestCase):
    def setUp(self):
        self.settings = SymbolSettings(
            id="test",
            symbol="TEST",
            company_name="Test Company",
            contract_id=1,
            security_type=None,
            exchange=None,
            currency=None,
            sec_id="1234",
        )
        self.submission = SecSubmission(
            accession_number="0000001234-26-000001",
            form="8-K",
            filing_date=date(2026, 12, 17),
            report_date=date(2026, 12, 16),
            accepted_at=datetime(2026, 12, 17, 12, tzinfo=timezone.utc),
            primary_document="announcement.htm",
            primary_document_description="Current report",
        )

    @staticmethod
    def build_service(repository, sec_client):
        service = AnnouncementService()
        service.announcement_repository = repository
        service._sec_client = sec_client
        return service

    def test_returns_saved_announcement_without_downloading_matching_submission(self):
        saved = SimpleNamespace(
            announcement_id=self.submission.accession_number,
            published_at=self.submission.accepted_at,
        )
        repository = FakeAnnouncementRepository(most_recent=saved)
        sec_client = FakeSecClient(submissions=[self.submission])

        result = self.build_service(
            repository, sec_client
        ).fetch_announcements_for_symbol(self.settings)

        self.assertEqual(result, [saved])
        self.assertEqual(sec_client.download_count, 0)
        self.assertIsNone(repository.saved)

    def test_downloads_and_saves_a_newer_announcement(self):
        repository = FakeAnnouncementRepository()
        sec_announcement = SecAnnouncement(
            submission=self.submission,
            document_body="New announcement",
            document_url="https://www.sec.gov/example.htm",
        )
        sec_client = FakeSecClient(
            submissions=[self.submission],
            announcement=sec_announcement,
        )

        result = self.build_service(
            repository, sec_client
        ).fetch_announcements_for_symbol(self.settings)

        self.assertEqual(result, [repository.saved])
        self.assertEqual(sec_client.download_count, 1)
        self.assertEqual(repository.saved.announcement_id, self.submission.accession_number)
        self.assertEqual(repository.saved.cik, "0000001234")
        self.assertEqual(repository.saved.document_body, "New announcement")

    def test_ignores_non_announcement_forms(self):
        quarterly_report = SecSubmission(
            accession_number="0000001234-26-000002",
            form="10-Q",
            filing_date=date(2026, 12, 17),
            report_date=date(2026, 12, 16),
            accepted_at=datetime(2026, 12, 17, 13, tzinfo=timezone.utc),
            primary_document="quarterly-report.htm",
            primary_document_description="Quarterly report",
        )
        repository = FakeAnnouncementRepository()
        sec_client = FakeSecClient(submissions=[quarterly_report])

        result = self.build_service(
            repository, sec_client
        ).fetch_announcements_for_symbol(self.settings)

        self.assertEqual(result, [])
        self.assertEqual(sec_client.download_count, 0)
