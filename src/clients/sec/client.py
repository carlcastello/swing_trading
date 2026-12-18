from datetime import date, datetime
from typing import Optional

import requests

from .datatypes import SecAnnouncement, SecSubmission
from .settings import SEC_REQUEST_TIMEOUT_SECONDS, SEC_USER_AGENT
from .transformers import (
    sec_document_to_text,
    sec_submission_to_announcement_text,
)


class SecClient:
    submissions_url = "https://data.sec.gov/submissions/CIK{cik}.json"
    archive_document_url = (
        "https://www.sec.gov/Archives/edgar/data/{cik}/{accession}/{document}"
    )
    complete_submission_url = "https://www.sec.gov/Archives/edgar/data/" + (
        "{cik}/{accession}/{accession_number}.txt"
    )

    def __init__(self) -> None:
        if not SEC_USER_AGENT:
            raise ValueError(
                "SEC_USER_AGENT must be configured with an application name and "
                "contact email"
            )
        self._session = requests.Session()
        self._session.headers.update(
            {
                "User-Agent": SEC_USER_AGENT,
                "Accept-Encoding": "gzip, deflate",
            }
        )

    def fetch_recent_submissions(self, cik: str) -> list[SecSubmission]:
        normalized_cik = self._normalize_cik(cik)
        response = self._session.get(
            self.submissions_url.format(cik=normalized_cik),
            timeout=SEC_REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        recent = response.json()["filings"]["recent"]

        submissions = [
            SecSubmission(
                accession_number=accession_number,
                form=recent["form"][index],
                filing_date=date.fromisoformat(recent["filingDate"][index]),
                report_date=self._optional_date(recent["reportDate"][index]),
                accepted_at=self._parse_datetime(
                    recent["acceptanceDateTime"][index]
                ),
                primary_document=recent["primaryDocument"][index],
                primary_document_description=recent[
                    "primaryDocDescription"
                ][index],
            )
            for index, accession_number in enumerate(recent["accessionNumber"])
        ]
        return sorted(submissions, key=lambda item: item.accepted_at, reverse=True)

    def fetch_announcement(
        self,
        cik: str,
        submission: SecSubmission,
    ) -> SecAnnouncement:
        normalized_cik = self._normalize_cik(cik)
        accession = submission.accession_number.replace("-", "")
        complete_submission_url = self.complete_submission_url.format(
            cik=int(normalized_cik),
            accession=accession,
            accession_number=submission.accession_number,
        )
        response = self._session.get(
            complete_submission_url,
            timeout=SEC_REQUEST_TIMEOUT_SECONDS,
        )
        response.raise_for_status()
        document_body = sec_submission_to_announcement_text(response.text)
        document_url = complete_submission_url

        if document_body is None:
            document_url = self.archive_document_url.format(
                cik=int(normalized_cik),
                accession=accession,
                document=submission.primary_document,
            )
            response = self._session.get(
                document_url,
                timeout=SEC_REQUEST_TIMEOUT_SECONDS,
            )
            response.raise_for_status()
            document_body = sec_document_to_text(response.text)

        return SecAnnouncement(
            submission=submission,
            document_body=document_body,
            document_url=document_url,
        )

    @staticmethod
    def _normalize_cik(cik: str) -> str:
        normalized_cik = cik.strip()
        if not normalized_cik.isdigit():
            raise ValueError("An SEC CIK must contain only digits")
        return normalized_cik.zfill(10)

    @staticmethod
    def _optional_date(value: str) -> Optional[date]:
        return date.fromisoformat(value) if value else None

    @staticmethod
    def _parse_datetime(value: str) -> datetime:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
