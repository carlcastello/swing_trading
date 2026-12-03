from dataclasses import asdict
from typing import Optional, Union

import requests

from utils.collections import remove_empty_lists, remove_none

from .datatypes import Notification
from .settings import SLACK_WEBHOOK_URL


class SlackClient:

    def _send_message(self, body: Optional[dict] = None) -> None:
        response = requests.post(
            SLACK_WEBHOOK_URL,
            json=remove_none(remove_empty_lists(body)),
            timeout=15,
        )
        response.raise_for_status()

    def send_notification(self, notification: Notification) -> None:
        self._send_message(asdict(notification))
