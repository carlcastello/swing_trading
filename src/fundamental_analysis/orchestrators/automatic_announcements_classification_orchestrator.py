from dataclasses import dataclass
from uuid import UUID

from django.db import transaction

from common.services.symbol_settings_service import SymbolSettingsService
from ..services.announcement_classification_service import \
    AnnouncementClassificationService
from ..services.announcement_service import \
    AnnouncementService
from ..services.classification_engine_service import \
    ClassificationEngineService
from ..services.factual_summary_service import \
    FactualSummaryService
from ..services.historical_context_service import \
    HistoricalContextService


@dataclass(frozen=True)
class OrchestrationResult:
    classification_request_ids: tuple[UUID, ...]

    @property
    def processed_count(self) -> int:
        return len(self.classification_request_ids)


class AutomaticAnnouncementsClassificationOrchestrator:
    """Coordinates context preparation, analysis, and persistence."""

    def __init__(self) -> None:
        self.historical_context_service = HistoricalContextService()
        self.symbol_settings_service = SymbolSettingsService()
        self.announcement_service = AnnouncementService()
        self.announcement_classification_service = AnnouncementClassificationService()
        self.classification_engine_service = ClassificationEngineService()
        self.factual_summary_service = FactualSummaryService()

    def handle_announcements_classification(
        self,
        symbol: str,
    ) -> OrchestrationResult:
        """Analyze a symbol's outstanding SEC announcements chronologically."""
        symbol_settings = self.symbol_settings_service.get_symbol_settings(
            symbol=symbol
        )
        if symbol_settings is None:
            raise ValueError(f"No symbol settings found for {symbol}")

        announcements = self.announcement_service.fetch_announcements_for_symbol(
            symbol_settings=symbol_settings
        )
        completed_announcement_ids = (
            self.announcement_classification_service.get_completed_announcement_ids(
                announcements=announcements,
            )
        )

        persisted_request_ids: list[UUID] = []
        for announcement in announcements:
            if announcement.id in completed_announcement_ids:
                continue

            historical_context = (
                self.historical_context_service.build_historical_context(
                    announcement=announcement
                )
            )
            engine_result = self.classification_engine_service.classify_announcement(
                announcement=announcement,
                historical_context=historical_context,
            )
            with transaction.atomic():
                factual_summary = self.factual_summary_service.persist_factual_summary(
                    announcement=announcement,
                    summary=engine_result.factual_summary.model_dump(
                        mode="json"),
                    classification_request_id=(
                        engine_result.classification_request_id
                    ),
                )
                self.announcement_classification_service.persist_announcement_classification(
                    classification_request_id=(
                        engine_result.classification_request_id
                    ),
                    factual_summary=factual_summary,
                    classification=engine_result.classification,
                )
            persisted_request_ids.append(
                engine_result.classification_request_id)

        return OrchestrationResult(
            classification_request_ids=tuple(persisted_request_ids),
        )
