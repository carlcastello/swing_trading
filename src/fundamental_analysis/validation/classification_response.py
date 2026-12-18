from ..exceptions.classification_validation import ClassificationValidationError
from ..repositories.datatypes.announcement import Announcement
from ..schemas import (
    CurrentAnnouncement,
    FullClassificationResponse,
    HistoricalContext,
)


class ClassificationResponseValidator:
    """Validate a classification response against its source material."""

    def validate(
        self,
        response: FullClassificationResponse,
        announcement: Announcement,
        current_announcement: CurrentAnnouncement,
        historical_context: HistoricalContext,
    ) -> FullClassificationResponse:
        if response.announcement_id != announcement.announcement_id:
            raise ClassificationValidationError(
                "Response announcement_id does not match request"
            )
        if response.ticker.casefold() != current_announcement.ticker.casefold():
            raise ClassificationValidationError(
                "Response ticker does not match request"
            )
        if response.company_name != current_announcement.company_name:
            raise ClassificationValidationError(
                "Response company_name does not match request"
            )
        if response.published_at != current_announcement.published_at:
            raise ClassificationValidationError(
                "Response published_at does not match request"
            )

        metadata = response.historical_context_metadata
        if (
            metadata.purpose != historical_context.purpose
            or metadata.lookback_days != historical_context.lookback_days
            or metadata.complete != historical_context.complete
            or metadata.missing_summary_count
            != historical_context.missing_summary_count
            or metadata.announcement_count
            != len(historical_context.announcements)
        ):
            raise ClassificationValidationError(
                "Response historical_context_metadata does not match request"
            )

        historical_announcement_ids = {
            item.announcement_id for item in historical_context.announcements
        }

        available_announcement_ids = historical_announcement_ids | {
            announcement.announcement_id
        }
        for development in response.factual_summary.material_developments:
            if development.source_announcement_id != announcement.announcement_id:
                raise ClassificationValidationError(
                    "Factual summary cited a different announcement"
                )
            self._require_quote(
                quote=development.supporting_quotation,
                document=announcement.document_body,
            )

        unknown_historical_ids = (
            set(response.classification.historical_references)
            - historical_announcement_ids
        )
        if unknown_historical_ids:
            raise ClassificationValidationError(
                f"Unsupported historical references: {unknown_historical_ids}"
            )
        for evidence in response.classification.evidence:
            if evidence.source_announcement_id not in available_announcement_ids:
                raise ClassificationValidationError(
                    "Evidence references an unavailable source"
                )
            if evidence.source_announcement_id == announcement.announcement_id:
                self._require_quote(
                    quote=evidence.supporting_quotation,
                    document=announcement.document_body,
                )
        return response

    @staticmethod
    def _require_quote(quote: str, document: str) -> None:
        normalized_quote = " ".join(quote.split())
        normalized_document = " ".join(document.split())
        if not normalized_quote or normalized_quote not in normalized_document:
            raise ClassificationValidationError(
                "Supporting quotation is absent from source"
            )
