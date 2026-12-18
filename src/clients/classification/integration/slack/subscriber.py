from collections.abc import Awaitable, Callable

from clients.slack.client import SlackClient
from clients.slack.datatypes import SocketEvent
from clients.slack.settings import SLACK_CLASSIFICATION_CHANNEL_ID
from clients.slack.socket_client import SlackSocketClient, SocketEventCallback
from fundamental_analysis.schemas import FullClassificationResponse

from .transformers import (
    SlackClassificationReplyTransformer,
    SlackClassificationResponseTransformer,
)

ClassificationResponseCallback = Callable[
    [FullClassificationResponse],
    Awaitable[None],
]


class SlackClassificationResponseSubscriber:
    """Subscribe to Slack replies and emit normalized classification responses."""

    def __init__(self) -> None:
        if not SLACK_CLASSIFICATION_CHANNEL_ID:
            raise ValueError(
                "SLACK_CLASSIFICATION_CHANNEL_ID is required for Slack replies"
            )
        self._classification_channel_id = SLACK_CLASSIFICATION_CHANNEL_ID
        self._client = SlackSocketClient()
        self._slack_client = SlackClient()
        self._reply_transformer = SlackClassificationReplyTransformer()
        self._response_transformer = SlackClassificationResponseTransformer()
        self._subscriptions: dict[
            ClassificationResponseCallback,
            SocketEventCallback,
        ] = {}

    async def subscribe_to_replies(
        self,
        consumer_callback: ClassificationResponseCallback,
    ) -> None:
        if consumer_callback in self._subscriptions:
            return

        async def reply_callback(event: SocketEvent) -> None:
            if self._is_reply_event(event):
                reply = self._reply_transformer.transform(event)
                response_file = self._slack_client.download_file(
                    url=reply.json_file_url,
                )
                response = self._response_transformer.transform(
                    response_file.decode("utf-8")
                )
                await consumer_callback(response)

        self._subscriptions[consumer_callback] = reply_callback
        try:
            await self._client.subscribe_events(reply_callback)
        except BaseException:
            self._subscriptions.pop(consumer_callback, None)
            raise

    def unsubscribe_from_replies(
        self,
        consumer_callback: ClassificationResponseCallback,
    ) -> None:
        reply_callback = self._subscriptions.pop(consumer_callback, None)
        if reply_callback is not None:
            self._client.unsubscribe_events(reply_callback)

    def _is_reply_event(self, event: SocketEvent) -> bool:
        if event.request_type != "events_api":
            return False

        message = event.payload.get("event")
        if not isinstance(message, dict) or message.get("type") != "message":
            return False
        if message.get("channel") != self._classification_channel_id:
            return False

        thread_timestamp = message.get("thread_ts")
        message_timestamp = message.get("ts")
        if not thread_timestamp or message_timestamp == thread_timestamp:
            return False
        if message.get("bot_id") or message.get("subtype") == "bot_message":
            return False
        return message.get("subtype") == "file_share"

    async def close(self) -> None:
        await self._client.close()

    async def is_operational(self) -> bool:
        return await self._client.is_operational()
