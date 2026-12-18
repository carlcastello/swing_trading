from dataclasses import asdict
from typing import Optional
from urllib.parse import parse_qs, urljoin, urlparse

import requests
from slack_sdk import WebClient

from utils.collections import remove_empty_lists, remove_none

from .datatypes import Notification, SlackFile
from .settings import SLACK_BOT_TOKEN, SLACK_WEBHOOK_URL


class SlackClient:
    max_download_bytes = 1_000_000

    def __init__(self) -> None:
        self._web_client = WebClient(token=SLACK_BOT_TOKEN)

    def _send_message(self, body: Optional[dict] = None) -> None:
        if not SLACK_WEBHOOK_URL:
            raise ValueError("SLACK_WEBHOOK_URL must be configured")
        response = requests.post(
            SLACK_WEBHOOK_URL,
            json=remove_none(remove_empty_lists(body)),
            timeout=15,
        )
        response.raise_for_status()

    def send_notification(self, notification: Notification) -> None:
        self._send_message(asdict(notification))

    def upload_files(
        self,
        channel_id: str,
        files: list[SlackFile],
        initial_comment: str,
    ) -> None:
        if not SLACK_BOT_TOKEN:
            raise ValueError("SLACK_BOT_TOKEN must be configured")
        if not channel_id:
            raise ValueError("A Slack channel ID must be configured")
        if not files:
            raise ValueError("At least one Slack file must be provided")

        self._web_client.files_upload_v2(
            channel=channel_id,
            file_uploads=[
                {
                    "filename": slack_file.filename,
                    "content": slack_file.content,
                    "title": slack_file.title,
                }
                for slack_file in files
            ],
            initial_comment=initial_comment,
        )

    def download_file(self, url: str) -> bytes:
        if not SLACK_BOT_TOKEN:
            raise ValueError("SLACK_BOT_TOKEN must be configured")
        download_url = self._normalize_file_download_url(url)
        response = requests.get(
            download_url,
            headers={"Authorization": f"Bearer {SLACK_BOT_TOKEN}"},
            timeout=30,
        )
        response.raise_for_status()
        content = response.content
        if len(content) > self.max_download_bytes:
            raise ValueError("Slack file exceeds the maximum response size")
        return content

    @staticmethod
    def _normalize_file_download_url(url: str) -> str:
        parsed_url = urlparse(url)
        redirect_paths = parse_qs(parsed_url.query).get("redir", [])
        if (
            parsed_url.hostname
            and parsed_url.hostname.endswith(".slack.com")
            and redirect_paths
            and redirect_paths[0].startswith("/files-pri/")
        ):
            return urljoin("https://files.slack.com", redirect_paths[0])
        return url
