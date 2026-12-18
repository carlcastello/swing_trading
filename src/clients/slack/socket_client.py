import asyncio
import logging
from collections.abc import Awaitable, Callable

from slack_sdk.socket_mode.aiohttp import SocketModeClient
from slack_sdk.socket_mode.async_client import AsyncBaseSocketModeClient
from slack_sdk.socket_mode.request import SocketModeRequest
from slack_sdk.socket_mode.response import SocketModeResponse
from slack_sdk.web.async_client import AsyncWebClient

from .datatypes import SocketEvent
from .settings import SLACK_APP_TOKEN, SLACK_BOT_TOKEN

logger = logging.getLogger(__name__)

SocketEventCallback = Callable[[SocketEvent], Awaitable[None]]


class SlackSocketClient:
    """Persistent Slack Socket Mode transport adapter."""

    def __init__(self) -> None:
        if not SLACK_APP_TOKEN:
            raise ValueError("SLACK_APP_TOKEN is required for Slack Socket Mode")
        if not SLACK_BOT_TOKEN:
            raise ValueError("SLACK_BOT_TOKEN is required for Slack Socket Mode")

        self._connect_lock = asyncio.Lock()
        self._callbacks: set[SocketEventCallback] = set()
        self._web_client = AsyncWebClient(token=SLACK_BOT_TOKEN)
        self._client = SocketModeClient(
            app_token=SLACK_APP_TOKEN,
            web_client=self._web_client,
        )
        self._client.socket_mode_request_listeners.append(self._on_request)

    async def connect(self) -> None:
        async with self._connect_lock:
            if await self._client.is_connected():
                return
            await self._client.connect()
            logger.info("Connected to Slack Socket Mode")

    async def subscribe_events(
        self,
        callback_function: SocketEventCallback,
    ) -> None:
        self._callbacks.add(callback_function)
        try:
            await self.connect()
        except BaseException:
            self._callbacks.discard(callback_function)
            raise

    def unsubscribe_events(
        self,
        callback_function: SocketEventCallback,
    ) -> None:
        self._callbacks.discard(callback_function)

    async def _on_request(
        self,
        client: AsyncBaseSocketModeClient,
        request: SocketModeRequest,
    ) -> None:
        # Slack retries unacknowledged envelopes, so acknowledge before handing
        # the event to application callbacks.
        if request.envelope_id:
            await client.send_socket_mode_response(
                SocketModeResponse(envelope_id=request.envelope_id)
            )

        event = SocketEvent(
            request_type=request.type,
            envelope_id=request.envelope_id,
            payload=request.payload or {},
        )
        results = await asyncio.gather(
            *(callback(event) for callback in tuple(self._callbacks)),
            return_exceptions=True,
        )
        for result in results:
            if isinstance(result, BaseException):
                logger.error(
                    "Slack Socket Mode event callback failed",
                    exc_info=(type(result), result, result.__traceback__),
                )

    async def close(self) -> None:
        if await self._client.is_connected():
            await self._client.disconnect()
            logger.info("Disconnected from Slack Socket Mode")

    async def is_operational(self) -> bool:
        return await self._client.is_connected()
