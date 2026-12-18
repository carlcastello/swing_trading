from uuid import uuid4

from django.db import models

from .repositories.datatypes.classification_provider import (
    ClassificationProvider,
)
from .repositories.datatypes.processing_status import (
    ProcessingStatus,
)


CLASSIFICATION_PROVIDER_CHOICES = [
    (provider.name, provider.value) for provider in ClassificationProvider
]
PROCESSING_STATUS_CHOICES = [
    (status.name, status.value) for status in ProcessingStatus
]


class UUIDTimestampedModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Announcement(UUIDTimestampedModel):
    announcement_id = models.CharField(max_length=128, unique=True)
    cik = models.CharField(max_length=20, db_index=True)
    ticker = models.CharField(max_length=16, db_index=True)
    form = models.CharField(max_length=20, default="8-K")
    title = models.CharField(max_length=500, blank=True)
    document_date = models.DateField(null=True, blank=True)
    published_at = models.DateTimeField(db_index=True)
    document_body = models.TextField()
    source_metadata = models.JSONField(default=dict)
    content_hash = models.CharField(max_length=64, db_index=True)

    class Meta:
        ordering = ("published_at", "announcement_id")
        constraints = [
            models.UniqueConstraint(
                fields=("cik", "published_at", "content_hash"),
                name="unique_company_announcement_content",
            )
        ]


class FactualSummary(UUIDTimestampedModel):
    announcement = models.ForeignKey(
        Announcement, on_delete=models.CASCADE, related_name="factual_summaries"
    )
    version = models.CharField(max_length=32)
    summary = models.JSONField()
    source_classification_request = models.ForeignKey(
        "ClassificationRequest", null=True, blank=True, on_delete=models.PROTECT
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("announcement", "version"), name="unique_factual_summary_version"
            )
        ]


class ClassificationRequest(UUIDTimestampedModel):
    request_id = models.CharField(max_length=128, unique=True)
    announcement = models.ForeignKey(
        Announcement, on_delete=models.CASCADE, related_name="classification_requests"
    )
    provider = models.CharField(
        max_length=32,
        choices=CLASSIFICATION_PROVIDER_CHOICES,
        default=ClassificationProvider.OPENAI_API.name,
    )
    status = models.CharField(
        max_length=40,
        choices=PROCESSING_STATUS_CHOICES,
        default=ProcessingStatus.PENDING.name,
    )
    model_identifier = models.CharField(max_length=128, blank=True)
    prompt_version = models.CharField(max_length=32)
    schema_version = models.CharField(max_length=32)
    factual_summary_version = models.CharField(max_length=32)
    input_hash = models.CharField(max_length=64)
    historical_context_hash = models.CharField(max_length=64)
    historical_window_start = models.DateTimeField(null=True)
    historical_window_end = models.DateTimeField(null=True)
    historical_announcement_count = models.PositiveIntegerField(default=0)
    historical_summary_count = models.PositiveIntegerField(default=0)
    missing_summary_count = models.PositiveIntegerField(default=0)
    historical_context_complete = models.BooleanField(default=True)
    request_payload = models.JSONField()
    api_response_id = models.CharField(max_length=128, blank=True)
    input_tokens = models.PositiveIntegerField(default=0)
    cached_input_tokens = models.PositiveIntegerField(default=0)
    output_tokens = models.PositiveIntegerField(default=0)
    estimated_cost_usd = models.DecimalField(max_digits=12, decimal_places=6, default=0)
    processing_duration_ms = models.PositiveIntegerField(default=0)
    attempt_count = models.PositiveIntegerField(default=0)
    error_details = models.JSONField(default=dict)
    started_at = models.DateTimeField(null=True)
    completed_at = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=("announcement", "model_identifier", "prompt_version", "schema_version", "input_hash", "historical_context_hash"),
                name="unique_identical_classification_request",
            )
        ]


class AnnouncementClassification(UUIDTimestampedModel):
    request = models.OneToOneField(
        ClassificationRequest, on_delete=models.PROTECT, related_name="classification"
    )
    factual_summary = models.ForeignKey(
        FactualSummary, on_delete=models.PROTECT, related_name="classifications"
    )
    catalysts = models.JSONField()
    sentiment = models.CharField(max_length=16)
    novelty = models.CharField(max_length=16)
    durability = models.CharField(max_length=24)
    result = models.JSONField()
    classified_at = models.DateTimeField(auto_now_add=True)
