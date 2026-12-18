from dataclasses import dataclass
from datetime import datetime
from typing import Optional
from uuid import UUID


@dataclass(frozen=True)
class FactualSummaryInput:
    announcement_id: UUID
    version: str
    summary: dict
    source_classification_request_id: Optional[UUID]


@dataclass(frozen=True)
class FactualSummary(FactualSummaryInput):
    id: UUID
    created_at: datetime
    updated_at: datetime
