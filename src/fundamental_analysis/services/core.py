import hashlib
import json
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from typing import Optional
from uuid import uuid4

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from clients.classification import (
    ClassificationClientFactory,
    ClassificationClientRequest,
    CompletedClassificationSubmission,
)
from common.services.symbol_settings_service import SymbolSettingsService
from ..exceptions.classification_validation import (
    ClassificationValidationError,
)
from ..repositories.datatypes.classification_provider import (
    ClassificationProvider,
)
from ..repositories.datatypes.processing_status import (
    ProcessingStatus,
)

from ..models import (
    Announcement,
    ClassificationRequest,
)
from ..repositories.announcement_repository import AnnouncementRepository
from ..transformers import announcement_model_to_announcement
from ..schemas import (
    ClassificationRequestPayload, CurrentAnnouncement, FullClassificationResponse,
)
from .factual_summary_service import FactualSummaryService
from .announcement_classification_service import AnnouncementClassificationService
from .historical_context_service import (
    HistoricalContextService,
)
from .datatypes.classification_generation import ClassificationGenerationResult
from .datatypes.historical_context import HistoricalContextResult
from ..validation import ClassificationResponseValidator

class ClassificationService:
    def __init__(self) -> None:
        self.classification_client = ClassificationClientFactory.get_client(
            ClassificationProvider.OPENAI_API
        )
        self.classification_response_validator = ClassificationResponseValidator()
        self.historical_context_service = HistoricalContextService()

    def classify_announcement(
        self,
        announcement_id: str,
    ) -> ClassificationRequest:
        generated = self.generate_announcement_classification(
            announcement_id=announcement_id
        )
        if generated.response is not None and generated.submission is not None:
            self._persist_success(
                request=generated.request,
                response=generated.response,
                submission=generated.submission,
                cost=generated.cost,
            )
        return generated.request

    def generate_announcement_classification(
        self,
        announcement_id: str,
        historical_context: Optional[HistoricalContextResult] = None,
    ) -> ClassificationGenerationResult:
        announcement = AnnouncementRepository().get_announcement_by_external_id(
            external_id=announcement_id
        )
        if not announcement.published_at or not announcement.document_body:
            raise ClassificationValidationError("Publication metadata and document body are required")
        historical = (
            historical_context
            or self.historical_context_service.build_historical_context(
                announcement=announcement
            )
        )
        payload = self._payload(
            announcement=announcement,
            history=historical.context,
        )
        payload_data = payload.model_dump(mode="json")
        input_hash = _hash(value=payload_data["current_announcement"])
        history_hash = _hash(value=payload_data["historical_context"])
        request, created = ClassificationRequest.objects.get_or_create(
            announcement_id=announcement.id,
            model_identifier=settings.OPENAI_MODEL,
            prompt_version=settings.CLASSIFICATION_PROMPT_VERSION,
            schema_version=settings.CLASSIFICATION_SCHEMA_VERSION,
            input_hash=input_hash,
            historical_context_hash=history_hash,
            defaults={
                "request_id": payload.request_id,
                "factual_summary_version": settings.FACTUAL_SUMMARY_VERSION,
                "historical_window_start": announcement.published_at - timedelta(days=settings.NOVELTY_LOOKBACK_DAYS),
                "historical_window_end": announcement.published_at,
                "historical_announcement_count": historical.announcement_count,
                "historical_summary_count": len(historical.context.announcements),
                "missing_summary_count": historical.context.missing_summary_count,
                "historical_context_complete": historical.context.complete,
                "request_payload": payload_data,
            },
        )
        if not created and request.status == ProcessingStatus.COMPLETED.name:
            return ClassificationGenerationResult(
                request=request,
                response=None,
                submission=None,
                cost=Decimal(0),
            )
        request.status = ProcessingStatus.PROCESSING.name
        request.started_at = timezone.now()
        request.attempt_count += 1
        request.save(update_fields=("status", "started_at", "attempt_count", "updated_at"))
        try:
            submission = self.classification_client.submit(
                ClassificationClientRequest(
                    request_id=request.request_id,
                    symbol=announcement.ticker,
                    prompt=self._prompt(),
                    payload=payload_data,
                    response_schema=FullClassificationResponse,
                )
            )
            if not isinstance(submission, CompletedClassificationSubmission):
                raise TypeError("OpenAI classification unexpectedly remained pending")
            validated = self.classification_response_validator.validate(
                response=submission.response,
                announcement=announcement,
                current_announcement=payload.current_announcement,
                historical_context=historical.context,
            )
            actual = self._actual_cost(submission=submission)
        except Exception as exc:
            request.status = ProcessingStatus.FAILED.name
            request.error_details = {"type": type(exc).__name__, "message": str(exc)}
            request.save(update_fields=("status", "error_details", "updated_at"))
            raise
        return ClassificationGenerationResult(
            request=request,
            response=validated,
            submission=submission,
            cost=actual,
        )

    def _persist_success(self, request, response, submission, cost):
        with transaction.atomic():
            self._write_domain_records(request=request, response=response)
            metadata = submission.metadata
            request.status = ProcessingStatus.COMPLETED.name
            request.api_response_id = metadata.response_id
            request.input_tokens = metadata.input_tokens
            request.cached_input_tokens = metadata.cached_input_tokens
            request.output_tokens = metadata.output_tokens
            request.estimated_cost_usd = cost
            request.processing_duration_ms = metadata.duration_ms
            request.completed_at = timezone.now()
            request.error_details = {}
            request.save()

    @staticmethod
    def _write_domain_records(request, response):
        response_factual_summary = getattr(response, "factual_summary", None)
        if response_factual_summary is not None:
            factual_summary = FactualSummaryService().persist_factual_summary(
                announcement=announcement_model_to_announcement(
                    model=request.announcement
                ),
                version=request.factual_summary_version,
                summary=response_factual_summary.model_dump(mode="json"),
                classification_request_id=request.pk,
            )
        else:
            factual_summary = FactualSummaryService().get_factual_summary(
                announcement=announcement_model_to_announcement(
                    model=request.announcement
                ),
                version=request.factual_summary_version,
            )
        classification = getattr(response, "classification", None)
        if classification is not None:
            if factual_summary is None:
                raise ClassificationValidationError(
                    "A factual summary must exist before classification"
                )
            AnnouncementClassificationService().persist_announcement_classification(
                classification_request_id=request.pk,
                factual_summary=factual_summary,
                classification=classification,
            )

    @staticmethod
    def _payload(announcement, history):
        symbol_settings = SymbolSettingsService().get_symbol_settings(
            symbol=announcement.ticker
        )
        if symbol_settings is None:
            raise ValueError(
                f"No symbol settings found for {announcement.ticker}"
            )
        return ClassificationRequestPayload(
            request_id=f"classification-{uuid4()}",
            prompt_version=settings.CLASSIFICATION_PROMPT_VERSION,
            schema_version=settings.CLASSIFICATION_SCHEMA_VERSION,
            current_announcement=CurrentAnnouncement(
                announcement_id=announcement.announcement_id, cik=announcement.cik,
                ticker=announcement.ticker,
                company_name=symbol_settings.company_name,
                published_at=announcement.published_at,
                title=announcement.title, document_body=announcement.document_body,
            ),
            historical_context=history,
        )

    @staticmethod
    def _prompt():
        return (
            Path(__file__).parent.parent / "prompts" / "classification_v1.txt"
        ).read_text()

    @staticmethod
    def _actual_cost(submission: CompletedClassificationSubmission):
        metadata = submission.metadata
        pricing = settings.OPENAI_MODEL_PRICING.get(metadata.model, {})
        input_price = Decimal(str(pricing.get("input_per_million", "10")))
        cached_price = Decimal(str(pricing.get("cached_input_per_million", input_price)))
        output_price = Decimal(str(pricing.get("output_per_million", "30")))
        uncached = max(0, metadata.input_tokens - metadata.cached_input_tokens)
        return (Decimal(uncached) * input_price + Decimal(metadata.cached_input_tokens) * cached_price + Decimal(metadata.output_tokens) * output_price) / Decimal(1_000_000)


def recover_abandoned_requests() -> int:
    cutoff = timezone.now() - timedelta(seconds=settings.CLASSIFICATION_PROCESSING_TIMEOUT_SECONDS)
    return ClassificationRequest.objects.filter(status=ProcessingStatus.PROCESSING.name, started_at__lt=cutoff).update(
        status=ProcessingStatus.FAILED.name,
        error_details={"type": "AbandonedRequest", "message": "Processing lease expired"},
    )


def _hash(value) -> str:
    encoded = json.dumps(
        obj=value,
        sort_keys=True,
        separators=(",", ":"),
        default=str,
    ).encode()
    return hashlib.sha256(encoded).hexdigest()
