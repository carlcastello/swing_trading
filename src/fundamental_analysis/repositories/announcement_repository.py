from datetime import datetime
from typing import Optional
from uuid import UUID

from common.services.datatypes.symbol_settings import SymbolSettings

from ..models import Announcement as AnnouncementModel
from ..transformers import announcement_model_to_announcement
from .datatypes.announcement import Announcement, AnnouncementInput


class AnnouncementRepository:
    def save_announcement(self, announcement: AnnouncementInput) -> Announcement:
        model, _ = AnnouncementModel.objects.get_or_create(
            announcement_id=announcement.announcement_id,
            defaults={
                "cik": announcement.cik,
                "ticker": announcement.ticker,
                "form": announcement.form,
                "title": announcement.title,
                "document_date": announcement.document_date,
                "published_at": announcement.published_at,
                "document_body": announcement.document_body,
                "source_metadata": announcement.source_metadata,
                "content_hash": announcement.content_hash,
            },
        )
        return announcement_model_to_announcement(model=model)

    def get_announcement(self, announcement_id: UUID) -> Announcement:
        return announcement_model_to_announcement(
            model=AnnouncementModel.objects.get(id=announcement_id)
        )

    def get_announcement_by_external_id(self, external_id: str) -> Announcement:
        return announcement_model_to_announcement(
            model=AnnouncementModel.objects.get(announcement_id=external_id)
        )

    def find_for_symbol(self, settings: SymbolSettings) -> list[Announcement]:
        if not settings.sec_id:
            raise ValueError(
                f"Symbol {settings.symbol} does not have an SEC identifier"
            )
        sec_id = settings.sec_id.strip()
        if sec_id.isdigit():
            sec_id = sec_id.zfill(10)
        models = AnnouncementModel.objects.filter(
            cik=sec_id,
            ticker__iexact=settings.symbol,
        ).order_by("published_at", "announcement_id")
        return [
            announcement_model_to_announcement(model=model)
            for model in models
        ]

    def find_published_between(
        self,
        cik: str,
        start: datetime,
        end: datetime,
    ) -> list[Announcement]:
        models = AnnouncementModel.objects.filter(
            cik=cik,
            published_at__gte=start,
            published_at__lt=end,
        ).order_by("published_at", "announcement_id")
        return [
            announcement_model_to_announcement(model=model)
            for model in models
        ]

    def find_for_company(self, cik: str) -> list[Announcement]:
        models = AnnouncementModel.objects.filter(cik=cik).order_by(
            "published_at", "announcement_id"
        )
        return [
            announcement_model_to_announcement(model=model)
            for model in models
        ]

    def find_most_recent_for_company(self, cik: str) -> Optional[Announcement]:
        model = AnnouncementModel.objects.filter(cik=cik).order_by(
            "-published_at", "-announcement_id"
        ).first()
        if model is None:
            return None
        return announcement_model_to_announcement(model=model)
