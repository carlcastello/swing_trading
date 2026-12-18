from unittest import TestCase
from unittest.mock import MagicMock, patch

from ..client import SlackClient
from ..datatypes import SlackFile


class SlackClientTest(TestCase):
    def test_upload_files_uses_slack_sdk_batch_upload(self) -> None:
        web_client = MagicMock()
        files = [
            SlackFile(
                filename="prompt.txt",
                content=b"Classify this announcement",
                title="Classification prompt",
            ),
            SlackFile(
                filename="request.json",
                content=b'{"symbol": "SPY"}',
                title="Classification request",
            ),
        ]

        with (
            patch("clients.slack.client.SLACK_BOT_TOKEN", "xoxb-test"),
            patch(
                "clients.slack.client.WebClient",
                return_value=web_client,
            ) as web_client_class,
        ):
            client = SlackClient()
            client.upload_files(
                channel_id="C123",
                files=files,
                initial_comment="Classification requested",
            )

        web_client_class.assert_called_once_with(token="xoxb-test")
        web_client.files_upload_v2.assert_called_once_with(
            channel="C123",
            file_uploads=[
                {
                    "filename": "prompt.txt",
                    "content": b"Classify this announcement",
                    "title": "Classification prompt",
                },
                {
                    "filename": "request.json",
                    "content": b'{"symbol": "SPY"}',
                    "title": "Classification request",
                },
            ],
            initial_comment="Classification requested",
        )

    def test_upload_files_requires_bot_token(self) -> None:
        with (
            patch("clients.slack.client.SLACK_BOT_TOKEN", None),
            self.assertRaisesRegex(ValueError, "SLACK_BOT_TOKEN"),
        ):
            client = SlackClient()
            client.upload_files(
                channel_id="C123",
                files=[SlackFile("file.txt", b"content", "File")],
                initial_comment="Upload",
            )

    def test_upload_files_requires_at_least_one_file(self) -> None:
        with (
            patch("clients.slack.client.SLACK_BOT_TOKEN", "xoxb-test"),
            self.assertRaisesRegex(ValueError, "At least one"),
        ):
            client = SlackClient()
            client.upload_files(
                channel_id="C123",
                files=[],
                initial_comment="Upload",
            )

    @patch("clients.slack.client.requests.get")
    def test_download_file_uses_bot_authentication(self, get: MagicMock) -> None:
        response = get.return_value
        response.content = b'{"request_id": "classification-1"}'

        with patch("clients.slack.client.SLACK_BOT_TOKEN", "xoxb-test"):
            content = SlackClient().download_file(
                "https://files.slack.com/files-pri/example.json"
            )

        get.assert_called_once_with(
            "https://files.slack.com/files-pri/example.json",
            headers={"Authorization": "Bearer xoxb-test"},
            timeout=30,
        )
        response.raise_for_status.assert_called_once_with()
        self.assertEqual(b'{"request_id": "classification-1"}', content)

    @patch("clients.slack.client.requests.get")
    def test_download_file_normalizes_workspace_redirect_url(
        self,
        get: MagicMock,
    ) -> None:
        response = get.return_value
        response.content = b"{}"
        workspace_url = (
            "https://workspace.slack.com/"
            "?redir=%2Ffiles-pri%2FT123-F123%2Fdownload%2Fresponse.json"
        )

        with patch("clients.slack.client.SLACK_BOT_TOKEN", "xoxb-test"):
            SlackClient().download_file(workspace_url)

        get.assert_called_once_with(
            "https://files.slack.com/files-pri/"
            "T123-F123/download/response.json",
            headers={"Authorization": "Bearer xoxb-test"},
            timeout=30,
        )
