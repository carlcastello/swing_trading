from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional


@dataclass(frozen=True)
class SecSubmission:
    accession_number: str
    form: str
    filing_date: date
    report_date: Optional[date]
    accepted_at: datetime
    primary_document: str
    primary_document_description: str


@dataclass(frozen=True)
class SecAnnouncement:
    submission: SecSubmission
    document_body: str
    document_url: str
