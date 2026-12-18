from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from slack_sdk.socket_mode.request import SocketModeRequest

from ..datatypes import SocketEvent


class SlackSocketClientTest(IsolatedAsyncioTestCase):
    def setUp(self) -> None:
        self.socket_client_patcher = patch(
            "clients.slack.socket_client.SocketModeClient"
        )
        self.web_client_patcher = patch(
            "clients.slack.socket_client.AsyncWebClient"
        )
        socket_client_class = self.socket_client_patcher.start()
        self.web_client_patcher.start()
        self.native_client = socket_client_class.return_value
        self.native_client.connect = AsyncMock()
        self.native_client.disconnect = AsyncMock()
        self.native_client.is_connected = AsyncMock()
        self.native_client.send_socket_mode_response = AsyncMock()
        self.native_client.socket_mode_request_listeners = []

        self.token_patchers = (
            patch("clients.slack.socket_client.SLACK_APP_TOKEN", "xapp-test"),
            patch("clients.slack.socket_client.SLACK_BOT_TOKEN", "xoxb-test"),
        )
        for token_patcher in self.token_patchers:
            token_patcher.start()

    def tearDown(self) -> None:
        for token_patcher in self.token_patchers:
            token_patcher.stop()
        self.web_client_patcher.stop()
        self.socket_client_patcher.stop()

    async def test_subscribe_connects_once_and_deduplicates_callback(self) -> None:
        from clients.slack.socket_client import SlackSocketClient

        client = SlackSocketClient()
        callback = AsyncMock()
        self.native_client.is_connected.side_effect = [False, True]

        await client.subscribe_events(callback)
        await client.subscribe_events(callback)

        self.native_client.connect.assert_awaited_once()
        self.assertEqual(1, len(client._callbacks))

    async def test_request_is_acknowledged_before_dispatch(self) -> None:
        from clients.slack.socket_client import SlackSocketClient

        client = SlackSocketClient()
        callback = AsyncMock()
        self.native_client.is_connected.return_value = False
        await client.subscribe_events(callback)
        request = SocketModeRequest(
            envelope_id="envelope-1",
            type="events_api",
            payload={"event": {"type": "app_mention"}},
        )

        await client._on_request(self.native_client, request)

        self.native_client.send_socket_mode_response.assert_awaited_once()
        callback.assert_awaited_once_with(
            SocketEvent(
                request_type="events_api",
                envelope_id="envelope-1",
                payload={"event": {"type": "app_mention"}},
            )
        )

    async def test_close_disconnects_connected_client(self) -> None:
        from clients.slack.socket_client import SlackSocketClient

        client = SlackSocketClient()
        self.native_client.is_connected.side_effect = [False, True, False]
        await client.subscribe_events(AsyncMock())

        await client.close()

        self.native_client.disconnect.assert_awaited_once()
        self.assertFalse(await client.is_operational())

    async def test_unsubscribe_stops_callback_dispatch(self) -> None:
        from clients.slack.socket_client import SlackSocketClient

        client = SlackSocketClient()
        callback = AsyncMock()
        self.native_client.is_connected.return_value = False
        await client.subscribe_events(callback)
        client.unsubscribe_events(callback)
        request = SocketModeRequest(
            envelope_id="envelope-2",
            type="events_api",
            payload={"event": {"type": "message"}},
        )

        await client._on_request(self.native_client, request)

        callback.assert_not_awaited()

    async def test_failed_connection_removes_callback(self) -> None:
        from clients.slack.socket_client import SlackSocketClient

        client = SlackSocketClient()
        callback = AsyncMock()
        self.native_client.is_connected.return_value = False
        self.native_client.connect.side_effect = ConnectionError("unavailable")

        with self.assertRaises(ConnectionError):
            await client.subscribe_events(callback)

        self.assertNotIn(callback, client._callbacks)
