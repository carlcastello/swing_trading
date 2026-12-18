from celery import shared_task
from uuid import UUID
from django.conf import settings
from django.core.cache import cache

from .exceptions.classification_client import RetryableClassificationClientError
from .models import Announcement
from .repositories.datatypes.processing_status import ProcessingStatus
from .orchestrators import AutomaticAnnouncementsClassificationOrchestrator
from .orchestrators.manual_announcements_classification_orchestrator import (
    ManualAnnouncementsClassificationOrchestrator,
)
from .services.core import ClassificationService, recover_abandoned_requests


@shared_task(
    autoretry_for=(RetryableClassificationClientError,),
    retry_backoff=True,
    retry_jitter=True,
    max_retries=settings.OPENAI_MAX_RETRIES,
)
def classify_announcement_task(announcement_id: str) -> UUID:
    return ClassificationService().classify_announcement(
        announcement_id=announcement_id
    ).pk


@shared_task
def classify_company_announcements_task(symbol: str) -> list[UUID]:
    lock_key = f"fundamental-classification-company:{symbol.casefold()}"
    if not cache.add(key=lock_key, value="locked", timeout=3600):
        raise RuntimeError(f"Company {symbol} is already being classified")
    try:
        result = (
            AutomaticAnnouncementsClassificationOrchestrator()
            .handle_announcements_classification(symbol=symbol)
        )
        return list(result.classification_request_ids)
    finally:
        cache.delete(key=lock_key)


@shared_task
def classify_company_announcements_manually_task(symbol: str) -> list[UUID]:
    lock_key = f"fundamental-manual-classification-company:{symbol.casefold()}"
    if not cache.add(key=lock_key, value="locked", timeout=3600):
        raise RuntimeError(
            f"Company {symbol} is already being manually classified"
        )
    try:
        result = (
            ManualAnnouncementsClassificationOrchestrator()
            .handle_manual_announcements_classification(symbol=symbol)
        )
        return list(result.classification_request_ids)
    finally:
        cache.delete(key=lock_key)


@shared_task
def retry_failed_classifications_task() -> int:
    recovered = recover_abandoned_requests()
    failed = list(
        Announcement.objects.filter(
            classification_requests__status=ProcessingStatus.FAILED.name
        ).values_list("announcement_id", flat=True).distinct()
    )
    for announcement_id in failed:
        classify_announcement_task.delay(announcement_id=announcement_id)
    return recovered + len(failed)
