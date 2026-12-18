import json
from unittest import TestCase

from clients.slack.datatypes import SocketEvent
from clients.classification.integration.slack.transformers import (
    SlackClassificationReplyTransformer,
    SlackClassificationResponseTransformer,
)


class SlackClassificationReplyTransformerTest(TestCase):
    def setUp(self) -> None:
        self.transformer = SlackClassificationReplyTransformer()

    def test_extracts_json_file_url(self) -> None:
        reply = self.transformer.transform(
            self._event(
                files=[
                    {
                        "name": "classification-response.json",
                        "mimetype": "application/json",
                        "url_private_download": "https://slack.example/response.json",
                    }
                ]
            )
        )

        self.assertEqual(
            "https://slack.example/response.json",
            reply.json_file_url,
        )

    def test_rejects_reply_without_json_file(self) -> None:
        with self.assertRaisesRegex(ValueError, "JSON file"):
            self.transformer.transform(self._event())

    @staticmethod
    def _event(
        *,
        files=None,
    ) -> SocketEvent:
        message: dict = {"type": "message"}
        if files is not None:
            message["files"] = files
        return SocketEvent(
            request_type="events_api",
            envelope_id="envelope-1",
            payload={"event": message},
        )


class SlackClassificationResponseTransformerTest(TestCase):
    def setUp(self) -> None:
        self.transformer = SlackClassificationResponseTransformer()

    def test_transforms_json_code_block(self) -> None:
        response = self._response()

        transformed = self.transformer.transform(
            f"```json\n{json.dumps(response)}\n```"
        )

        self.assertEqual("classification-1", transformed.request_id)

    def test_rejects_non_object_json(self) -> None:
        with self.assertRaisesRegex(ValueError, "JSON object"):
            self.transformer.transform("[]")

    @staticmethod
    def _response() -> dict:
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
                "material_developments": [],
            },
            "classification": {
                "catalysts": ["C16"],
                "sentiment": "NEUTRAL",
                "novelty": "UNKNOWN",
                "durability": "UNKNOWN",
                "catalyst_reasoning": "No material catalyst identified.",
                "sentiment_reasoning": "No directional evidence.",
                "novelty_reasoning": "Novelty cannot be established.",
                "durability_reasoning": "Durability cannot be established.",
                "durability_assessment": {
                    "materiality": "Unknown",
                    "evidence_strength": "Unknown",
                    "realization": "Unknown",
                    "risk_reduction": "Unknown",
                    "commercial_impact": "Unknown",
                    "dependencies": "Unknown",
                    "contradictions": "None",
                },
                "historical_references": [],
                "evidence": [],
                "limitations": [],
            },
        }
