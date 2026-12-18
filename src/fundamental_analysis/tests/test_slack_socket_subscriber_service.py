from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, MagicMock, patch

from clients.slack.datatypes import SocketEvent


class SlackClassificationResponseSubscriberTest(IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        client_patcher = patch(
            "clients.classification.integration.slack.subscriber."
            "SlackSocketClient"
        )
        self.addCleanup(client_patcher.stop)
        client_class = client_patcher.start()
        self.client = client_class.return_value
        self.client.subscribe_events = AsyncMock()
        self.client.unsubscribe_events = MagicMock()

        slack_client_patcher = patch(
            "clients.classification.integration.slack.subscriber.SlackClient"
        )
        self.addCleanup(slack_client_patcher.stop)
        slack_client_class = slack_client_patcher.start()
        self.slack_client = slack_client_class.return_value
        self.slack_client.download_file.return_value = self._response_json().encode()

        channel_patcher = patch(
            "clients.classification.integration.slack.subscriber."
            "SLACK_CLASSIFICATION_CHANNEL_ID",
            "C_CLASSIFICATION",
        )
        self.addCleanup(channel_patcher.stop)
        channel_patcher.start()

        from clients.classification.integration.slack.subscriber import (
            SlackClassificationResponseSubscriber,
        )

        self.service = SlackClassificationResponseSubscriber()

    async def test_thread_reply_is_delivered(self) -> None:
        consumer = AsyncMock()
        await self.service.subscribe_to_replies(consumer)
        socket_callback = self.client.subscribe_events.await_args.args[0]
        event = self._message_event(
            thread_ts="100.1",
            ts="100.2",
            subtype="file_share",
            files=self._response_files(),
        )

        await socket_callback(event)

        consumer.assert_awaited_once()
        response = consumer.await_args.args[0]
        self.assertEqual("classification-1", response.request_id)

    async def test_plain_text_reply_is_ignored(self) -> None:
        consumer = AsyncMock()
        await self.service.subscribe_to_replies(consumer)
        socket_callback = self.client.subscribe_events.await_args.args[0]
        event = self._message_event(
            thread_ts="100.1",
            ts="100.2",
        )

        await socket_callback(event)

        consumer.assert_not_awaited()

    async def test_root_message_is_ignored(self) -> None:
        consumer = AsyncMock()
        await self.service.subscribe_to_replies(consumer)
        socket_callback = self.client.subscribe_events.await_args.args[0]

        await socket_callback(self._message_event(ts="100.1"))

        consumer.assert_not_awaited()

    async def test_reply_from_another_channel_is_ignored(self) -> None:
        consumer = AsyncMock()
        await self.service.subscribe_to_replies(consumer)
        socket_callback = self.client.subscribe_events.await_args.args[0]

        await socket_callback(
            self._message_event(
                thread_ts="100.1",
                ts="100.2",
                channel="C_OTHER",
            )
        )

        consumer.assert_not_awaited()

    async def test_bot_reply_is_ignored(self) -> None:
        consumer = AsyncMock()
        await self.service.subscribe_to_replies(consumer)
        socket_callback = self.client.subscribe_events.await_args.args[0]

        await socket_callback(
            self._message_event(
                thread_ts="100.1",
                ts="100.2",
                bot_id="B123",
            )
        )

        consumer.assert_not_awaited()

    async def test_message_change_is_ignored(self) -> None:
        consumer = AsyncMock()
        await self.service.subscribe_to_replies(consumer)
        socket_callback = self.client.subscribe_events.await_args.args[0]

        await socket_callback(
            self._message_event(
                thread_ts="100.1",
                ts="100.2",
                subtype="message_changed",
            )
        )

        consumer.assert_not_awaited()

    async def test_unsubscribe_removes_wrapped_callback(self) -> None:
        consumer = AsyncMock()
        await self.service.subscribe_to_replies(consumer)
        socket_callback = self.client.subscribe_events.await_args.args[0]

        self.service.unsubscribe_from_replies(consumer)

        self.client.unsubscribe_events.assert_called_once_with(socket_callback)

    async def test_classification_channel_is_required(self) -> None:
        from clients.classification.integration.slack.subscriber import (
            SlackClassificationResponseSubscriber,
        )

        with (
            patch(
                "clients.classification.integration.slack.subscriber."
                "SLACK_CLASSIFICATION_CHANNEL_ID",
                None,
            ),
            self.assertRaisesRegex(ValueError, "SLACK_CLASSIFICATION_CHANNEL_ID"),
        ):
            SlackClassificationResponseSubscriber()

    @classmethod
    def _message_event(
        cls,
        *,
        ts: str,
        thread_ts: str | None = None,
        subtype: str | None = None,
        bot_id: str | None = None,
        channel: str = "C_CLASSIFICATION",
        files=None,
    ) -> SocketEvent:
        message = {
            "type": "message",
            "ts": ts,
            "channel": channel,
            "text": cls._response_json(),
        }
        if thread_ts is not None:
            message["thread_ts"] = thread_ts
        if subtype is not None:
            message["subtype"] = subtype
        if bot_id is not None:
            message["bot_id"] = bot_id
        if files is not None:
            message["files"] = files
        return SocketEvent(
            request_type="events_api",
            envelope_id="envelope-1",
            payload={"event": message},
        )

    @staticmethod
    def _response_json() -> str:
        return """{
            "request_id": "classification-1",
            "announcement_id": "announcement-1",
            "ticker": "TEST",
            "company_name": "Test Company",
            "published_at": "2026-12-17T12:00:00Z",
            "historical_context_metadata": {
                "purpose": "NOVELTY_ONLY",
                "lookback_days": 365,
                "complete": true,
                "missing_summary_count": 0,
                "announcement_count": 0
            },
            "factual_summary": {
                "products": [], "drug_candidates": [],
                "clinical_trials": [], "indications": [],
                "material_developments": []
            },
            "classification": {
                "catalysts": ["C16"], "sentiment": "NEUTRAL",
                "novelty": "UNKNOWN", "durability": "UNKNOWN",
                "catalyst_reasoning": "Unknown",
                "sentiment_reasoning": "Unknown",
                "novelty_reasoning": "Unknown",
                "durability_reasoning": "Unknown",
                "durability_assessment": {
                    "materiality": "Unknown",
                    "evidence_strength": "Unknown",
                    "realization": "Unknown", "risk_reduction": "Unknown",
                    "commercial_impact": "Unknown",
                    "dependencies": "Unknown", "contradictions": "None"
                },
                "historical_references": [], "evidence": [], "limitations": []
            }
        }"""

    @staticmethod
    def _response_files() -> list[dict]:
        return [
            {
                "name": "classification-response.json",
                "mimetype": "application/json",
                "url_private_download": "https://slack.example/response.json",
            }
        ]
