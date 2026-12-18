from datetime import datetime
from enum import StrEnum
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class Catalyst(StrEnum):
    REGULATORY_APPROVAL = "C01"
    REGULATORY_PROGRESS = "C02"
    CLINICAL_EFFICACY = "C03"
    CLINICAL_SAFETY = "C04"
    CLINICAL_DEVELOPMENT = "C05"
    PRECLINICAL_RESEARCH = "C06"
    COMMERCIAL_PERFORMANCE = "C07"
    STRATEGIC_PARTNERSHIP = "C08"
    ACQUISITION = "C09"
    FINANCIAL_PERFORMANCE = "C10"
    FINANCING = "C11"
    INTELLECTUAL_PROPERTY = "C12"
    MANUFACTURING = "C13"
    REIMBURSEMENT = "C14"
    CORPORATE_RESTRUCTURING = "C15"
    OTHER = "C16"


class Sentiment(StrEnum):
    POSITIVE = "POSITIVE"
    NEGATIVE = "NEGATIVE"
    NEUTRAL = "NEUTRAL"
    MIXED = "MIXED"
    UNCERTAIN = "UNCERTAIN"


class Novelty(StrEnum):
    NEW = "NEW"
    UPDATED = "UPDATED"
    REPEATED = "REPEATED"
    UNKNOWN = "UNKNOWN"


class Durability(StrEnum):
    HIGH = "HIGH"
    MODERATE = "MODERATE"
    LOW = "LOW"
    CONTRADICTORY = "CONTRADICTORY"
    UNKNOWN = "UNKNOWN"
    NOT_APPLICABLE = "NOT_APPLICABLE"


class DevelopmentStatus(StrEnum):
    REALIZED = "REALIZED"
    EXPECTED = "EXPECTED"
    ONGOING = "ONGOING"
    TERMINATED = "TERMINATED"
    UNKNOWN = "UNKNOWN"


class MaterialDevelopment(StrictModel):
    subject: str
    development_type: str
    factual_statement: str
    development_status: DevelopmentStatus
    source_announcement_id: str
    supporting_quotation: str


class FactualSummary(StrictModel):
    products: list[str]
    drug_candidates: list[str]
    clinical_trials: list[str]
    indications: list[str]
    material_developments: list[MaterialDevelopment]


class Evidence(StrictModel):
    claim: str
    source_announcement_id: str
    supporting_quotation: str


class DurabilityAssessment(StrictModel):
    materiality: str
    evidence_strength: str
    realization: str
    risk_reduction: str
    commercial_impact: str
    dependencies: str
    contradictions: str


class SemanticClassification(StrictModel):
    catalysts: Annotated[list[Catalyst], Field(min_length=1)]
    sentiment: Sentiment
    novelty: Novelty
    durability: Durability
    catalyst_reasoning: str
    sentiment_reasoning: str
    novelty_reasoning: str
    durability_reasoning: str
    durability_assessment: DurabilityAssessment
    historical_references: list[str]
    evidence: list[Evidence]
    limitations: list[str]


class HistoricalContextMetadata(StrictModel):
    purpose: Literal["NOVELTY_ONLY"] = "NOVELTY_ONLY"
    lookback_days: int
    complete: bool
    missing_summary_count: int
    announcement_count: int


class FullClassificationResponse(StrictModel):
    request_id: str
    announcement_id: str
    ticker: str
    company_name: str
    published_at: datetime
    historical_context_metadata: HistoricalContextMetadata
    factual_summary: FactualSummary
    classification: SemanticClassification


class CurrentAnnouncement(StrictModel):
    announcement_id: str
    cik: str
    ticker: str
    company_name: str
    published_at: datetime
    title: str
    document_body: str


class HistoricalAnnouncement(StrictModel):
    announcement_id: str
    published_at: datetime
    factual_summary: FactualSummary


class HistoricalContext(StrictModel):
    purpose: Literal["NOVELTY_ONLY"] = "NOVELTY_ONLY"
    lookback_days: int
    complete: bool
    missing_summary_count: int
    announcements: list[HistoricalAnnouncement]


class ClassificationRequestPayload(StrictModel):
    request_id: str
    prompt_version: str
    schema_version: str
    current_announcement: CurrentAnnouncement
    historical_context: HistoricalContext
