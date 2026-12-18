from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional
from uuid import UUID


@dataclass(frozen=True)
class AnnouncementInput:
    announcement_id: str
    cik: str
    ticker: str
    form: str
    title: str
    document_date: Optional[date]
    published_at: datetime
    document_body: str
    source_metadata: dict
    content_hash: str


@dataclass(frozen=True)
class Announcement(AnnouncementInput):
    id: UUID
    created_at: datetime
    updated_at: datetime
