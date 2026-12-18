import json

from clients.slack.client import SlackClient
from clients.slack.datatypes import SlackFile
from clients.slack.settings import SLACK_CLASSIFICATION_CHANNEL_ID
from fundamental_analysis.repositories.datatypes.classification_provider import (
    ClassificationProvider,
)

from ...base import ClassificationClient
from ...datatypes import (
    ClassificationClientRequest,
    PendingClassificationSubmission,
)


class SlackClassificationClient(ClassificationClient):
    provider = ClassificationProvider.MANUAL_CHATGPT
    model_identifier = "manual-chatgpt-slack"

    def __init__(self, slack_client: SlackClient | None = None) -> None:
        self._slack_client = slack_client or SlackClient()

    def submit(
        self,
        request: ClassificationClientRequest,
    ) -> PendingClassificationSubmission:
        self._slack_client.upload_files(
            channel_id=SLACK_CLASSIFICATION_CHANNEL_ID or "",
            files=[
                SlackFile(
                    filename="prompt.txt",
                    content=self._manual_prompt(request).encode(),
                    title="Classification prompt",
                ),
                SlackFile(
                    filename=f"{request.request_id}-request.json",
                    content=self._json_bytes(request.payload),
                    title=f"{request.symbol} classification request",
                ),
                SlackFile(
                    filename="response_schema.json",
                    content=self._json_bytes(
                        request.response_schema.model_json_schema()
                    ),
                    title="Expected response schema",
                ),
            ],
            initial_comment=(
                f"Manual classification requested for {request.symbol}. "
                f"Request ID: `{request.request_id}`. "
                "Reply in this thread with the complete schema-valid response "
                f"attached as `{request.request_id}-response.json`."
            ),
        )
        return PendingClassificationSubmission()

    @staticmethod
    def _json_bytes(value: dict) -> bytes:
        return json.dumps(value, indent=2, ensure_ascii=False).encode()

    @staticmethod
    def _manual_prompt(request: ClassificationClientRequest) -> str:
        return "\n\n".join(
            [
                request.prompt,
                (
                    "Manual Slack output requirements:\n"
                    "Create a JSON file named "
                    f"`{request.request_id}-response.json` containing the complete "
                    "response that validates against response_schema.json. Do not "
                    "omit any schema fields from the JSON file."
                ),
            ]
        )
