import hashlib
import json
from dataclasses import dataclass
from datetime import timedelta
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from django.conf import settings  # type: ignore[import-untyped]
from django.db import transaction  # type: ignore[import-untyped]
from django.utils import timezone  # type: ignore[import-untyped]

from clients.classification import (
    ClassificationClient,
    ClassificationClientFactory,
    ClassificationClientRequest,
    PendingClassificationSubmission,
)
from clients.classification.datatypes import ClassificationSubmissionMetadata
from common.services.symbol_settings_service import SymbolSettingsService
from ..exceptions.classification_validation import \
    ClassificationValidationError
from ..repositories.datatypes.classification_provider import \
    ClassificationProvider
from ..repositories.datatypes.processing_status import \
    ProcessingStatus

from ..models import ClassificationRequest
from ..repositories.datatypes.announcement import Announcement
from ..schemas import (ClassificationRequestPayload, CurrentAnnouncement,
                       FullClassificationResponse)
from .datatypes.classification_engine import ClassificationEngineResult
from .datatypes.historical_context import HistoricalContextResult
from .datatypes.manual_classification import (
    ManualClassificationDispatchResult,
    ValidatedManualClassification,
)
from ..transformers import announcement_model_to_announcement
from ..validation import ClassificationResponseValidator


@dataclass(frozen=True)
class _PreparedClassificationRequest:
    request: ClassificationRequest
    payload: dict
    created: bool


class _ClassificationRequestFactory:
    def __init__(self) -> None:
        self.symbol_settings_service = SymbolSettingsService()

    def prepare(
        self,
        announcement: Announcement,
        historical_context: HistoricalContextResult,
        model_identifier: str,
        provider: ClassificationProvider = ClassificationProvider.OPENAI_API,
    ) -> _PreparedClassificationRequest:
        symbol_settings = self.symbol_settings_service.get_symbol_settings(
            symbol=announcement.ticker
        )
        if symbol_settings is None:
            raise ValueError(
                f"No symbol settings found for {announcement.ticker}"
            )
        payload = ClassificationRequestPayload(
            request_id=f"classification-{uuid4()}",
            prompt_version=settings.CLASSIFICATION_PROMPT_VERSION,
            schema_version=settings.CLASSIFICATION_SCHEMA_VERSION,
            current_announcement=CurrentAnnouncement(
                announcement_id=announcement.announcement_id,
                cik=announcement.cik,
                ticker=announcement.ticker,
                company_name=symbol_settings.company_name,
                published_at=announcement.published_at,
                title=announcement.title,
                document_body=announcement.document_body,
            ),
            historical_context=historical_context.context,
        )
        payload_data = payload.model_dump(mode="json")
        request, created = ClassificationRequest.objects.get_or_create(
            announcement_id=announcement.id,
            model_identifier=model_identifier,
            prompt_version=settings.CLASSIFICATION_PROMPT_VERSION,
            schema_version=settings.CLASSIFICATION_SCHEMA_VERSION,
            input_hash=self._hash(payload_data["current_announcement"]),
            historical_context_hash=self._hash(
                payload_data["historical_context"]),
            defaults={
                "request_id": payload.request_id,
                "provider": provider.name,
                "factual_summary_version": settings.FACTUAL_SUMMARY_VERSION,
                "historical_window_start": announcement.published_at
                - timedelta(days=settings.NOVELTY_LOOKBACK_DAYS),
                "historical_window_end": announcement.published_at,
                "historical_announcement_count": historical_context.announcement_count,
                "historical_summary_count": len(
                    historical_context.context.announcements
                ),
                "missing_summary_count": (
                    historical_context.context.missing_summary_count
                ),
                "historical_context_complete": historical_context.context.complete,
                "request_payload": payload_data,
            },
        )
        return _PreparedClassificationRequest(request, payload_data, created)

    @staticmethod
    def _hash(value: dict) -> str:
        encoded = json.dumps(
            value, sort_keys=True, separators=(",", ":"), default=str
        ).encode()
        return hashlib.sha256(encoded).hexdigest()


class _ClassificationRequestAuditManager:
    def start_request(
        self,
        request: ClassificationRequest,
        provider: ClassificationProvider | None = None,
    ) -> ClassificationRequest:
        update_fields = [
            "status",
            "started_at",
            "attempt_count",
            "error_details",
            "updated_at",
        ]
        if provider is not None:
            request.provider = provider.name
            update_fields.append("provider")
        request.status = ProcessingStatus.PROCESSING.name
        request.started_at = timezone.now()
        request.attempt_count += 1
        request.error_details = {}
        request.save(update_fields=update_fields)
        return request

    @staticmethod
    def complete_request(
        request: ClassificationRequest,
        metadata: ClassificationSubmissionMetadata,
        cost: Decimal,
    ) -> None:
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
    def fail_request(request: ClassificationRequest, exc: Exception) -> None:
        request.status = ProcessingStatus.FAILED.name
        request.error_details = {
            "type": type(exc).__name__,
            "message": str(exc),
        }
        request.save(update_fields=("status", "error_details", "updated_at"))


class _ClassificationSubmissionExecutor:
    """Submit work through any configured external classification client."""

    def __init__(self, audit_manager: _ClassificationRequestAuditManager) -> None:
        self.audit_manager = audit_manager
        self.validator = ClassificationResponseValidator()

    def submit(
        self,
        client: ClassificationClient,
        announcement: Announcement,
        historical_context: HistoricalContextResult,
        prepared: _PreparedClassificationRequest,
    ) -> ClassificationEngineResult | ManualClassificationDispatchResult:
        request = prepared.request
        if (
            client.provider is ClassificationProvider.MANUAL_CHATGPT
            and not prepared.created
            and request.status
            == ProcessingStatus.AWAITING_MANUAL_CLASSIFICATION.name
        ):
            return ManualClassificationDispatchResult(
                classification_request_id=request.id,
                dispatched=False,
            )

        self.audit_manager.start_request(request, provider=client.provider)
        try:
            submission = client.submit(
                ClassificationClientRequest(
                    request_id=request.request_id,
                    symbol=announcement.ticker,
                    prompt=_classification_prompt(),
                    payload=prepared.payload,
                    response_schema=FullClassificationResponse,
                )
            )
            if isinstance(submission, PendingClassificationSubmission):
                request.status = (
                    ProcessingStatus.AWAITING_MANUAL_CLASSIFICATION.name
                )
                request.save(update_fields=("status", "updated_at"))
                return ManualClassificationDispatchResult(
                    classification_request_id=request.id,
                    dispatched=True,
                )

            response = self.validator.validate(
                response=submission.response,
                announcement=announcement,
                current_announcement=ClassificationRequestPayload.model_validate(
                    prepared.payload
                ).current_announcement,
                historical_context=historical_context.context,
            )
            self.audit_manager.complete_request(
                request=request,
                metadata=submission.metadata,
                cost=self._actual_cost(submission.metadata),
            )
        except Exception as exc:
            self.audit_manager.fail_request(request=request, exc=exc)
            raise

        return ClassificationEngineResult(
            factual_summary=response.factual_summary,
            classification=response.classification,
            classification_request_id=request.pk,
        )

    @staticmethod
    def _actual_cost(metadata: ClassificationSubmissionMetadata) -> Decimal:
        pricing = settings.OPENAI_MODEL_PRICING.get(metadata.model, {})
        input_price = Decimal(str(pricing.get("input_per_million", "10")))
        cached_price = Decimal(
            str(pricing.get("cached_input_per_million", input_price))
        )
        output_price = Decimal(str(pricing.get("output_per_million", "30")))
        uncached = max(
            0,
            metadata.input_tokens - metadata.cached_input_tokens,
        )
        return (
            Decimal(uncached) * input_price
            + Decimal(metadata.cached_input_tokens) * cached_price
            + Decimal(metadata.output_tokens) * output_price
        ) / Decimal(1_000_000)


class ClassificationEngineService:
    """Submit classifications without depending on a specific provider."""

    def __init__(self) -> None:
        self.request_factory = _ClassificationRequestFactory()
        self.submission_executor = _ClassificationSubmissionExecutor(
            _ClassificationRequestAuditManager()
        )

    def classify_announcement(
        self,
        announcement: Announcement,
        historical_context: HistoricalContextResult,
    ) -> ClassificationEngineResult:
        client = ClassificationClientFactory.get_client(
            ClassificationProvider.OPENAI_API
        )
        prepared = self.request_factory.prepare(
            announcement=announcement,
            historical_context=historical_context,
            model_identifier=client.model_identifier,
            provider=client.provider,
        )
        result = self.submission_executor.submit(
            client=client,
            announcement=announcement,
            historical_context=historical_context,
            prepared=prepared,
        )
        if not isinstance(result, ClassificationEngineResult):
            raise TypeError("OpenAI classification unexpectedly remained pending")
        return result

    def dispatch_announcement_for_manual_classification(
        self,
        announcement: Announcement,
        historical_context: HistoricalContextResult,
    ) -> ManualClassificationDispatchResult:
        client = ClassificationClientFactory.get_client(
            ClassificationProvider.MANUAL_CHATGPT
        )
        prepared = self.request_factory.prepare(
            announcement=announcement,
            historical_context=historical_context,
            model_identifier=client.model_identifier,
            provider=client.provider,
        )
        result = self.submission_executor.submit(
            client=client,
            announcement=announcement,
            historical_context=historical_context,
            prepared=prepared,
        )
        if not isinstance(result, ManualClassificationDispatchResult):
            raise TypeError("Manual classification unexpectedly completed inline")
        return result

    def validate_manual_classification(
        self,
        response: FullClassificationResponse,
    ) -> ValidatedManualClassification:
        request = (
            ClassificationRequest.objects.select_for_update()
            .select_related("announcement")
            .get(request_id=response.request_id)
        )
        if request.provider != ClassificationProvider.MANUAL_CHATGPT.name:
            raise ClassificationValidationError(
                "Classification request is not a manual Slack request"
            )
        if (
            request.status
            != ProcessingStatus.AWAITING_MANUAL_CLASSIFICATION.name
        ):
            raise ClassificationValidationError(
                "Classification request is not awaiting a manual response"
            )

        request_payload = ClassificationRequestPayload.model_validate(
            request.request_payload
        )
        validated = ClassificationResponseValidator().validate(
            response=response,
            announcement=request.announcement,
            current_announcement=request_payload.current_announcement,
            historical_context=request_payload.historical_context,
        )
        return ValidatedManualClassification(
            announcement=announcement_model_to_announcement(
                model=request.announcement
            ),
            factual_summary=validated.factual_summary,
            classification=validated.classification,
            classification_request_id=request.pk,
            factual_summary_version=request.factual_summary_version,
        )

    @staticmethod
    def mark_manual_classification_completed(
        classification_request_id,
    ) -> None:
        updated = ClassificationRequest.objects.filter(
            pk=classification_request_id,
            provider=ClassificationProvider.MANUAL_CHATGPT.name,
            status=ProcessingStatus.AWAITING_MANUAL_CLASSIFICATION.name,
        ).update(
            status=ProcessingStatus.COMPLETED.name,
            completed_at=timezone.now(),
            error_details={},
            updated_at=timezone.now(),
        )
        if updated != 1:
            raise ClassificationValidationError(
                "Manual classification request could not be completed"
            )


def _classification_prompt() -> str:
    return (
        Path(__file__).parent.parent / "prompts" / "classification_v1.txt"
    ).read_text()
