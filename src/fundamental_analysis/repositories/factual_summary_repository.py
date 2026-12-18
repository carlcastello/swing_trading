from uuid import UUID
from typing import Optional

from ..models import FactualSummary as FactualSummaryModel
from ..transformers import factual_summary_model_to_factual_summary
from .datatypes.factual_summary import FactualSummary, FactualSummaryInput


class FactualSummaryRepository:
    def get_factual_summary(
        self,
        announcement_id: UUID,
        version: str,
    ) -> Optional[FactualSummary]:
        model = FactualSummaryModel.objects.filter(
            announcement_id=announcement_id,
            version=version,
        ).first()
        return (
            factual_summary_model_to_factual_summary(model=model)
            if model
            else None
        )

    def factual_summary_exists(
        self,
        announcement_id: UUID,
        version: str,
    ) -> bool:
        return FactualSummaryModel.objects.filter(
            announcement_id=announcement_id,
            version=version,
        ).exists()

    def create_factual_summary_if_missing(
        self,
        factual_summary_input: FactualSummaryInput,
    ) -> tuple[FactualSummary, bool]:
        model, created = FactualSummaryModel.objects.get_or_create(
            announcement_id=factual_summary_input.announcement_id,
            version=factual_summary_input.version,
            defaults={
                "summary": factual_summary_input.summary,
                "source_classification_request_id": (
                    factual_summary_input.source_classification_request_id
                ),
            },
        )
        return factual_summary_model_to_factual_summary(model=model), created
