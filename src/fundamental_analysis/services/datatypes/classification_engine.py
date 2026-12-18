from dataclasses import dataclass
from uuid import UUID

from ...schemas import FactualSummary, SemanticClassification


@dataclass(frozen=True)
class ClassificationEngineResult:
    factual_summary: FactualSummary
    classification: SemanticClassification
    classification_request_id: UUID
