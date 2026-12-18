from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, MagicMock, patch


class SlackSocketSubscriptionWorkerTest(IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        subscriber_patcher = patch(
            "fundamental_analysis.orchestrators."
            "slack_socket_subscription_worker."
            "SlackClassificationResponseSubscriber"
        )
        engine_patcher = patch(
            "fundamental_analysis.orchestrators."
            "slack_socket_subscription_worker.ClassificationEngineService"
        )
        self.addCleanup(subscriber_patcher.stop)
        self.addCleanup(engine_patcher.stop)
        self.subscriber = subscriber_patcher.start().return_value
        self.subscriber.subscribe_to_replies = AsyncMock()
        self.classification_engine = engine_patcher.start().return_value

        from fundamental_analysis.orchestrators.slack_socket_subscription_worker import (
            SlackSocketSubscriptionWorker,
        )

        self.worker = SlackSocketSubscriptionWorker()

    async def test_run_registers_orchestrator_callback(self) -> None:
        await self.worker.run()

        callback = self.subscriber.subscribe_to_replies.await_args.kwargs[
            "consumer_callback"
        ]
        self.assertEqual(self.worker._handle_response, callback)

    @patch(
        "fundamental_analysis.orchestrators.slack_socket_subscription_worker."
        "sync_to_async"
    )
    async def test_inline_json_reply_is_imported(self, sync_bridge: MagicMock) -> None:
        response = MagicMock(request_id="classification-1")
        import_manual = AsyncMock()
        sync_bridge.return_value = import_manual

        await self.worker._handle_response(response)

        import_manual.assert_awaited_once_with(
            response=response,
        )

