from collections.abc import Iterable
from django.utils import timezone
from uuid import UUID

from ..repositories.classification_repository import ClassificationRepository
from ..repositories.datatypes.announcement import Announcement
from ..repositories.datatypes.announcement_classification import (
    AnnouncementClassification,
    AnnouncementClassificationInput,
)
from ..repositories.datatypes.factual_summary import FactualSummary


class AnnouncementClassificationService:
    """Reads and persists classification state for announcements."""

    def __init__(self) -> None:
        self.classification_repository = ClassificationRepository()

    def get_completed_announcement_ids(
        self,
        announcements: Iterable[Announcement],
    ) -> set[UUID]:
        return self.classification_repository.get_completed_announcement_ids(
            announcements=announcements,
        )

    def persist_announcement_classification(
        self,
        classification_request_id: UUID,
        factual_summary: FactualSummary,
        classification,
    ) -> AnnouncementClassification:
        return self.classification_repository.persist_announcement_classification(
            classification_input=AnnouncementClassificationInput(
                request_id=classification_request_id,
                factual_summary_id=factual_summary.id,
                catalysts=[item.value for item in classification.catalysts],
                sentiment=classification.sentiment.value,
                novelty=classification.novelty.value,
                durability=classification.durability.value,
                result=classification.model_dump(mode="json"),
                classified_at=timezone.now(),
            )
        )
