from django.conf import settings

from typing import Optional
from uuid import UUID

from ..repositories.datatypes.announcement import Announcement
from ..repositories.datatypes.factual_summary import (
    FactualSummary,
    FactualSummaryInput,
)
from ..repositories.factual_summary_repository import FactualSummaryRepository


class FactualSummaryService:
    """Provides version-aware access to stored factual summaries."""

    def __init__(self) -> None:
        self.factual_summary_repository = FactualSummaryRepository()

    @property
    def current_version(self) -> str:
        return settings.FACTUAL_SUMMARY_VERSION

    def get_factual_summary(
        self,
        announcement: Announcement,
        version: Optional[str] = None,
    ) -> Optional[FactualSummary]:
        return self.factual_summary_repository.get_factual_summary(
            announcement_id=announcement.id,
            version=version or self.current_version,
        )

    def factual_summary_exists(
        self,
        announcement: Announcement,
        version: Optional[str] = None,
    ) -> bool:
        return self.factual_summary_repository.factual_summary_exists(
            announcement_id=announcement.id,
            version=version or self.current_version,
        )

    def persist_factual_summary(
        self,
        announcement: Announcement,
        summary: dict,
        classification_request_id: UUID,
        version: Optional[str] = None,
    ) -> FactualSummary:
        summary_version = version or self.current_version
        record, created = self.factual_summary_repository.create_factual_summary_if_missing(
            factual_summary_input=FactualSummaryInput(
                announcement_id=announcement.id,
                version=summary_version,
                summary=summary,
                source_classification_request_id=classification_request_id,
            )
        )
        if not created and record.summary != summary:
            raise ValueError(
                "A different factual summary already exists for this specification version"
            )
        return record
