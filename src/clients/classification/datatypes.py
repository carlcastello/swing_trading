from dataclasses import dataclass

from fundamental_analysis.schemas import FullClassificationResponse


@dataclass(frozen=True)
class ClassificationClientRequest:
    request_id: str
    symbol: str
    prompt: str
    payload: dict
    response_schema: type[FullClassificationResponse]


@dataclass(frozen=True)
class ClassificationSubmissionMetadata:
    response_id: str
    model: str
    input_tokens: int
    cached_input_tokens: int
    output_tokens: int
    duration_ms: int


@dataclass(frozen=True)
class CompletedClassificationSubmission:
    response: FullClassificationResponse
    metadata: ClassificationSubmissionMetadata


@dataclass(frozen=True)
class PendingClassificationSubmission:
    external_reference: str | None = None


ClassificationSubmission = (
    CompletedClassificationSubmission | PendingClassificationSubmission
)
