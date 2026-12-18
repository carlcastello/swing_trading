import json
from dataclasses import dataclass

from clients.slack.datatypes import SocketEvent
from fundamental_analysis.schemas import FullClassificationResponse


@dataclass(frozen=True)
class SlackClassificationReply:
    json_file_url: str


class SlackClassificationReplyTransformer:
    """Locate the application JSON file attached to a Slack thread reply."""

    def transform(self, event: SocketEvent) -> SlackClassificationReply:
        message = event.payload.get("event")
        if not isinstance(message, dict):
            raise ValueError("Slack reply is missing its message payload")

        files = message.get("files")
        if not isinstance(files, list):
            raise ValueError("Slack reply must include a JSON file")

        for slack_file in files:
            if not isinstance(slack_file, dict):
                continue
            filename = slack_file.get("name")
            mimetype = slack_file.get("mimetype")
            if not (
                mimetype == "application/json"
                or isinstance(filename, str)
                and filename.casefold().endswith(".json")
            ):
                continue
            file_url = slack_file.get("url_private_download") or slack_file.get(
                "url_private"
            )
            if isinstance(file_url, str) and file_url:
                return SlackClassificationReply(json_file_url=file_url)

        raise ValueError("Slack reply must include a downloadable JSON file")


class SlackClassificationResponseTransformer:
    """Transform Slack JSON text into the shared classification response."""

    def transform(self, value: str) -> FullClassificationResponse:
        stripped = value.strip()
        if stripped.startswith("```") and stripped.endswith("```"):
            stripped = stripped[3:-3].strip()
            if stripped.lower().startswith("json"):
                stripped = stripped[4:].lstrip()

        decoded = json.loads(stripped)
        if not isinstance(decoded, dict):
            raise ValueError("Manual classification response must be a JSON object")
        return FullClassificationResponse.model_validate(decoded)
