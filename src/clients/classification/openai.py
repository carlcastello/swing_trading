import json
from time import monotonic
from typing import Optional

from django.conf import settings
from openai import APIConnectionError, APITimeoutError, OpenAI, RateLimitError

from fundamental_analysis.exceptions.classification_client import (
    ClassificationRefusedError,
    IncompleteClassificationError,
    RetryableClassificationClientError,
)
from fundamental_analysis.repositories.datatypes.classification_provider import (
    ClassificationProvider,
)

from .base import ClassificationClient
from .datatypes import (
    ClassificationClientRequest,
    ClassificationSubmissionMetadata,
    CompletedClassificationSubmission,
)


class OpenAIClassificationClient(ClassificationClient):
    provider = ClassificationProvider.OPENAI_API

    def __init__(self, client: Optional[OpenAI] = None) -> None:
        self.model_identifier = settings.OPENAI_MODEL
        if not self.model_identifier:
            raise ValueError("OPENAI_MODEL must be configured")
        self._client = client or OpenAI(
            timeout=settings.OPENAI_REQUEST_TIMEOUT,
            max_retries=0,
        )

    def submit(
        self,
        request: ClassificationClientRequest,
    ) -> CompletedClassificationSubmission:
        started_at = monotonic()
        try:
            response = self._client.responses.parse(
                model=self.model_identifier,
                instructions=request.prompt,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "input_text",
                                "text": json.dumps(
                                    request.payload,
                                    ensure_ascii=False,
                                    separators=(",", ":"),
                                    default=str,
                                ),
                            }
                        ],
                    }
                ],
                text_format=request.response_schema,
                max_output_tokens=settings.CLASSIFICATION_MAX_OUTPUT_TOKENS,
                store=False,
            )
        except (RateLimitError, APITimeoutError, APIConnectionError) as exc:
            raise RetryableClassificationClientError(str(exc)) from exc

        if response.status != "completed":
            details = getattr(response, "incomplete_details", None)
            reason = getattr(details, "reason", None)
            raise IncompleteClassificationError(reason or response.status)

        refusal = _find_refusal(response)
        if refusal:
            raise ClassificationRefusedError(refusal)
        if response.output_parsed is None:
            raise IncompleteClassificationError("No parsed structured output")

        usage = response.usage
        input_details = getattr(usage, "input_tokens_details", None)
        cached_tokens = getattr(input_details, "cached_tokens", 0)
        return CompletedClassificationSubmission(
            response=response.output_parsed,
            metadata=ClassificationSubmissionMetadata(
                response_id=response.id,
                model=response.model,
                input_tokens=getattr(usage, "input_tokens", 0),
                cached_input_tokens=cached_tokens or 0,
                output_tokens=getattr(usage, "output_tokens", 0),
                duration_ms=round((monotonic() - started_at) * 1000),
            ),
        )


def _find_refusal(response: object) -> Optional[str]:
    for item in getattr(response, "output", ()):
        for content in getattr(item, "content", ()):
            if getattr(content, "type", None) == "refusal":
                return getattr(content, "refusal", "Request refused")
    return None
