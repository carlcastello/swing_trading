from datetime import timedelta

from django.conf import settings

from ..repositories.announcement_repository import (
    AnnouncementRepository,
)
from ..repositories.datatypes.announcement import Announcement
from ..schemas import HistoricalAnnouncement, HistoricalContext
from .datatypes.historical_context import (
    HistoricalContextResult,
)
from .factual_summary_service import FactualSummaryService


class HistoricalContextService:
    def __init__(self) -> None:
        self.factual_summary_service = FactualSummaryService()
        self.announcement_repository = AnnouncementRepository()

    def build_historical_context(
        self,
        announcement: Announcement,
    ) -> HistoricalContextResult:
        start = announcement.published_at - timedelta(
            days=settings.NOVELTY_LOOKBACK_DAYS
        )
        prior_announcements = list(
            self.announcement_repository.find_published_between(
                cik=announcement.cik,
                start=start,
                end=announcement.published_at,
            )
        )
        historical_announcements: list[HistoricalAnnouncement] = []
        missing_summary_count = 0
        for prior_announcement in prior_announcements:
            factual_summary = self.factual_summary_service.get_factual_summary(
                announcement=prior_announcement
            )
            if factual_summary is None:
                missing_summary_count += 1
                continue
            historical_announcements.append(
                HistoricalAnnouncement(
                    announcement_id=prior_announcement.announcement_id,
                    published_at=prior_announcement.published_at,
                    factual_summary=factual_summary.summary,
                )
            )
        return HistoricalContextResult(
            context=HistoricalContext(
                lookback_days=settings.NOVELTY_LOOKBACK_DAYS,
                complete=missing_summary_count == 0,
                missing_summary_count=missing_summary_count,
                announcements=historical_announcements,
            ),
            announcement_count=len(prior_announcements),
        )
