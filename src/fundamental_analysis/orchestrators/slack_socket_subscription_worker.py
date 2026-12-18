import logging
from typing import cast

from asgiref.sync import sync_to_async
from django.db import transaction  # type: ignore[import-untyped]

from clients.classification import SlackClassificationResponseSubscriber

from ..schemas import FullClassificationResponse
from ..services.announcement_classification_service import \
    AnnouncementClassificationService
from ..services.classification_engine_service import \
    ClassificationEngineService
from ..services.factual_summary_service import \
    FactualSummaryService
logger = logging.getLogger(__name__)


class SlackSocketSubscriptionWorker:
    def __init__(self) -> None:
        self._subscriber = SlackClassificationResponseSubscriber()
        self._classification_engine_service = ClassificationEngineService()
        self._factual_summary_service = FactualSummaryService()
        self._announcement_classification_service = (
            AnnouncementClassificationService()
        )

    async def run(self) -> None:
        await self._subscriber.subscribe_to_replies(
            consumer_callback=self._handle_response,
        )

    async def _handle_response(
        self,
        response: FullClassificationResponse,
    ) -> None:
        request_id = response.request_id

        await sync_to_async(
            self._persist_classification_response,
            thread_sensitive=True,
        )(
            response=response,
        )
        logger.info(
            "Imported manual classification response for request %s",
            request_id,
        )

    def _persist_classification_response(
        self,
        response: FullClassificationResponse,
    ) -> None:
        with transaction.atomic():
            validated = (
                self._classification_engine_service
                .validate_manual_classification(response=response)
            )
            factual_summary = (
                self._factual_summary_service.persist_factual_summary(
                    announcement=validated.announcement,
                    version=validated.factual_summary_version,
                    summary=validated.factual_summary.model_dump(mode="json"),
                    classification_request_id=(
                        validated.classification_request_id
                    ),
                )
            )

            self._announcement_classification_service \
                .persist_announcement_classification(
                    classification_request_id=(
                        validated.classification_request_id
                    ),
                    factual_summary=factual_summary,
                    classification=validated.classification,
                )

            self._classification_engine_service \
                .mark_manual_classification_completed(
                    validated.classification_request_id
                )

    async def close(self) -> None:
        await self._subscriber.close()

    async def is_operational(self) -> bool:
        return cast(
            bool,
            await self._subscriber.is_operational(),
        )
