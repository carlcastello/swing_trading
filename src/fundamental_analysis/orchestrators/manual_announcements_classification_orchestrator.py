from dataclasses import dataclass
from uuid import UUID

from common.services.symbol_settings_service import SymbolSettingsService
from ..services.announcement_classification_service import (
    AnnouncementClassificationService,
)
from ..services.announcement_service import AnnouncementService
from ..services.classification_engine_service import (
    ClassificationEngineService,
)
from ..services.historical_context_service import (
    HistoricalContextService,
)


@dataclass(frozen=True)
class ManualClassificationOrchestrationResult:
    classification_request_ids: tuple[UUID, ...]
    dispatched_count: int


class ManualAnnouncementsClassificationOrchestrator:
    def __init__(self) -> None:
        self.symbol_settings_service = SymbolSettingsService()
        self.announcement_service = AnnouncementService()
        self.announcement_classification_service = AnnouncementClassificationService()
        self.historical_context_service = HistoricalContextService()
        self.classification_engine_service = ClassificationEngineService()

    def handle_manual_announcements_classification(
        self,
        symbol: str,
    ) -> ManualClassificationOrchestrationResult:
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
                announcements=announcements
            )
        )
        request_ids: list[UUID] = []
        dispatched_count = 0
        for announcement in announcements:
            if announcement.id in completed_announcement_ids:
                continue
            historical_context = (
                self.historical_context_service.build_historical_context(
                    announcement=announcement
                )
            )
            dispatch_result = (
                self.classification_engine_service
                .dispatch_announcement_for_manual_classification(
                    announcement=announcement,
                    historical_context=historical_context,
                )
            )
            request_ids.append(dispatch_result.classification_request_id)
            dispatched_count += int(dispatch_result.dispatched)

        return ManualClassificationOrchestrationResult(
            classification_request_ids=tuple(request_ids),
            dispatched_count=dispatched_count,
        )
