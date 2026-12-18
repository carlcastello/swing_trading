from datetime import UTC, datetime

from django.test import TestCase  # type: ignore[import-untyped]
from django.utils import timezone  # type: ignore[import-untyped]

from ..models import (
    Announcement,
    AnnouncementClassification,
    ClassificationRequest,
    FactualSummary,
)
from ..repositories.datatypes.classification_provider import (
    ClassificationProvider,
)
from ..repositories.datatypes.processing_status import (
    ProcessingStatus,
)
from ..schemas import FullClassificationResponse
from ..services.classification_engine_service import (
    ClassificationEngineService,
)
from ..services.announcement_classification_service import (
    AnnouncementClassificationService,
)
from ..services.factual_summary_service import (
    FactualSummaryService,
)
from ..orchestrators.slack_socket_subscription_worker import (
    SlackSocketSubscriptionWorker,
)


class ManualClassificationCompletionTest(TestCase):
    def test_completion_persists_summary_and_classification(self) -> None:
        announcement = Announcement.objects.create(
            announcement_id="announcement-1",
            cik="0000001",
            ticker="TEST",
            title="Material update",
            published_at=datetime(2026, 12, 17, 12, tzinfo=UTC),
            document_body="The company received regulatory approval today.",
            content_hash="a" * 64,
        )
        request = ClassificationRequest.objects.create(
            request_id="classification-1",
            announcement=announcement,
            provider=ClassificationProvider.MANUAL_CHATGPT.name,
            status=ProcessingStatus.AWAITING_MANUAL_CLASSIFICATION.name,
            model_identifier="manual-chatgpt-slack",
            prompt_version="1.0",
            schema_version="1.0",
            factual_summary_version="1.0",
            input_hash="b" * 64,
            historical_context_hash="c" * 64,
            request_payload={
                "request_id": "classification-1",
                "prompt_version": "1.0",
                "schema_version": "1.0",
                "current_announcement": {
                    "announcement_id": "announcement-1",
                    "cik": "0000001",
                    "ticker": "TEST",
                    "company_name": "Test Company",
                    "published_at": "2026-12-17T12:00:00Z",
                    "title": "Material update",
                    "document_body": (
                        "The company received regulatory approval today."
                    ),
                },
                "historical_context": {
                    "purpose": "NOVELTY_ONLY",
                    "lookback_days": 365,
                    "complete": True,
                    "missing_summary_count": 0,
                    "announcements": [],
                },
            },
        )

        worker = SlackSocketSubscriptionWorker.__new__(
            SlackSocketSubscriptionWorker
        )
        worker._classification_engine_service = ClassificationEngineService()
        worker._factual_summary_service = FactualSummaryService()
        worker._announcement_classification_service = (
            AnnouncementClassificationService()
        )

        worker._persist_classification_response(
            response=FullClassificationResponse.model_validate(self._response())
        )

        request.refresh_from_db()
        summary = FactualSummary.objects.get(announcement=announcement)
        classification = AnnouncementClassification.objects.get(request=request)
        self.assertEqual(ProcessingStatus.COMPLETED.name, request.status)
        self.assertIsNotNone(request.completed_at)
        self.assertEqual(request.pk, summary.source_classification_request_id)
        self.assertEqual(summary.pk, classification.factual_summary_id)
        self.assertEqual(["C02"], classification.catalysts)

    @staticmethod
    def _response() -> dict:
        quotation = "The company received regulatory approval today."
        return {
            "request_id": "classification-1",
            "announcement_id": "announcement-1",
            "ticker": "TEST",
            "company_name": "Test Company",
            "published_at": "2026-12-17T12:00:00Z",
            "historical_context_metadata": {
                "purpose": "NOVELTY_ONLY",
                "lookback_days": 365,
                "complete": True,
                "missing_summary_count": 0,
                "announcement_count": 0,
            },
            "factual_summary": {
                "products": [],
                "drug_candidates": [],
                "clinical_trials": [],
                "indications": [],
                "material_developments": [
                    {
                        "subject": "Regulatory approval",
                        "development_type": "approval",
                        "factual_statement": "The company received approval.",
                        "development_status": "REALIZED",
                        "source_announcement_id": "announcement-1",
                        "supporting_quotation": quotation,
                    }
                ],
            },
            "classification": {
                "catalysts": ["C02"],
                "sentiment": "POSITIVE",
                "novelty": "NEW",
                "durability": "HIGH",
                "catalyst_reasoning": "Approval is a material catalyst.",
                "sentiment_reasoning": "Approval is positive.",
                "novelty_reasoning": "This is newly announced.",
                "durability_reasoning": "Approval has lasting impact.",
                "durability_assessment": {
                    "materiality": "High",
                    "evidence_strength": "High",
                    "realization": "Realized",
                    "risk_reduction": "Substantial",
                    "commercial_impact": "Positive",
                    "dependencies": "Launch execution",
                    "contradictions": "None",
                },
                "historical_references": [],
                "evidence": [
                    {
                        "claim": "Approval received",
                        "source_announcement_id": "announcement-1",
                        "supporting_quotation": quotation,
                    }
                ],
                "limitations": [],
            },
        }
