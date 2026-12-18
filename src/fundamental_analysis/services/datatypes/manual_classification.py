from dataclasses import dataclass
from uuid import UUID

from ...repositories.datatypes.announcement import Announcement
from ...schemas import FactualSummary, SemanticClassification


@dataclass(frozen=True)
class ManualClassificationDispatchResult:
    classification_request_id: UUID
    dispatched: bool


@dataclass(frozen=True)
class ValidatedManualClassification:
    announcement: Announcement
    factual_summary: FactualSummary
    classification: SemanticClassification
    classification_request_id: UUID
    factual_summary_version: str
