from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class AnnouncementClassificationInput:
    request_id: UUID
    factual_summary_id: UUID
    catalysts: list[str]
    sentiment: str
    novelty: str
    durability: str
    result: dict
    classified_at: datetime


@dataclass(frozen=True)
class AnnouncementClassification(AnnouncementClassificationInput):
    id: UUID
    created_at: datetime
    updated_at: datetime
