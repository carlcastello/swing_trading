from django.conf import settings

from .datatypes.announcement import Announcement
from .datatypes.announcement_classification import (
    AnnouncementClassification,
    AnnouncementClassificationInput,
)
from .datatypes.processing_status import ProcessingStatus
from ..models import (
    AnnouncementClassification as AnnouncementClassificationModel,
    ClassificationRequest as ClassificationRequestModel,
)
from ..transformers import (
    announcement_classification_model_to_announcement_classification,
)


class ClassificationRepository:
    def get_completed_announcement_ids(
        self,
        announcements: list[Announcement],
    ) -> set:
        return set(
            ClassificationRequestModel.objects.filter(
                announcement_id__in=[announcement.id for announcement in announcements],
                status=ProcessingStatus.COMPLETED.name,
                prompt_version=settings.CLASSIFICATION_PROMPT_VERSION,
                schema_version=settings.CLASSIFICATION_SCHEMA_VERSION,
                factual_summary_version=settings.FACTUAL_SUMMARY_VERSION,
            ).values_list("announcement_id", flat=True)
        )

    def persist_announcement_classification(
        self,
        classification_input: AnnouncementClassificationInput,
    ) -> AnnouncementClassification:
        model, _ = AnnouncementClassificationModel.objects.update_or_create(
            request_id=classification_input.request_id,
            defaults={
                "factual_summary_id": classification_input.factual_summary_id,
                "catalysts": classification_input.catalysts,
                "sentiment": classification_input.sentiment,
                "novelty": classification_input.novelty,
                "durability": classification_input.durability,
                "result": classification_input.result,
            },
        )
        return announcement_classification_model_to_announcement_classification(
            model=model
        )
