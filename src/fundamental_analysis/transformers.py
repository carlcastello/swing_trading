from .repositories.datatypes.announcement import Announcement
from .repositories.datatypes.announcement_classification import (
    AnnouncementClassification,
)
from .repositories.datatypes.factual_summary import FactualSummary


def announcement_model_to_announcement(model) -> Announcement:
    return Announcement(
        id=model.id,
        announcement_id=model.announcement_id,
        cik=model.cik,
        ticker=model.ticker,
        form=model.form,
        title=model.title,
        document_date=model.document_date,
        published_at=model.published_at,
        document_body=model.document_body,
        source_metadata=model.source_metadata,
        content_hash=model.content_hash,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def factual_summary_model_to_factual_summary(model) -> FactualSummary:
    return FactualSummary(
        id=model.id,
        announcement_id=model.announcement_id,
        version=model.version,
        summary=model.summary,
        source_classification_request_id=model.source_classification_request_id,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )


def announcement_classification_model_to_announcement_classification(
    model,
) -> AnnouncementClassification:
    return AnnouncementClassification(
        id=model.id,
        request_id=model.request_id,
        factual_summary_id=model.factual_summary_id,
        catalysts=model.catalysts,
        sentiment=model.sentiment,
        novelty=model.novelty,
        durability=model.durability,
        result=model.result,
        classified_at=model.classified_at,
        created_at=model.created_at,
        updated_at=model.updated_at,
    )
