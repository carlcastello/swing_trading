from hashlib import sha256
from typing import Optional

from clients.sec import SecClient
from common.services.datatypes.symbol_settings import SymbolSettings

from ..repositories.announcement_repository import AnnouncementRepository
from ..repositories.datatypes.announcement import (
    Announcement,
    AnnouncementInput,
)


class AnnouncementService:
    """Application boundary for retrieving and preparing announcements."""

    announcement_forms = frozenset({"8-K", "8-K/A"})

    def __init__(self) -> None:
        self.announcement_repository = AnnouncementRepository()
        self._sec_client: Optional[SecClient] = None

    @property
    def sec_client(self) -> SecClient:
        if self._sec_client is None:
            self._sec_client = SecClient()
        return self._sec_client

    def fetch_announcements_for_symbol(
        self,
        symbol_settings: SymbolSettings,
    ) -> list[Announcement]:
        """Synchronize and return the company's most recent SEC announcement."""
        if not symbol_settings.sec_id:
            raise ValueError(
                f"Symbol {symbol_settings.symbol} does not have an SEC identifier"
            )

        cik = symbol_settings.sec_id.strip().zfill(10)
        saved_announcement = (
            self.announcement_repository.find_most_recent_for_company(cik=cik)
        )
        submissions = self.sec_client.fetch_recent_submissions(cik=cik)
        latest_submission = next(
            (
                submission
                for submission in submissions
                if submission.form in self.announcement_forms
            ),
            None,
        )

        if latest_submission is None:
            return [saved_announcement] if saved_announcement else []
        if saved_announcement and (
            saved_announcement.announcement_id == latest_submission.accession_number
            or saved_announcement.published_at >= latest_submission.accepted_at
        ):
            return [saved_announcement]

        sec_announcement = self.sec_client.fetch_announcement(
            cik=cik,
            submission=latest_submission,
        )
        document_body = sec_announcement.document_body
        announcement = self.announcement_repository.save_announcement(
            announcement=AnnouncementInput(
                announcement_id=latest_submission.accession_number,
                cik=cik,
                ticker=symbol_settings.symbol.upper(),
                form=latest_submission.form,
                title=(
                    latest_submission.primary_document_description
                    or f"{latest_submission.form} filing"
                ),
                document_date=latest_submission.report_date,
                published_at=latest_submission.accepted_at,
                document_body=document_body,
                source_metadata={
                    "filing_date": latest_submission.filing_date.isoformat(),
                    "primary_document": latest_submission.primary_document,
                    "source_url": sec_announcement.document_url,
                },
                content_hash=sha256(document_body.encode("utf-8")).hexdigest(),
            )
        )
        return [announcement]
