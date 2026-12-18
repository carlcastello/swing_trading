import re
from typing import Optional

from bs4 import BeautifulSoup


def sec_document_to_text(document: str) -> str:
    soup = BeautifulSoup(document, "html.parser")
    for element in soup(["script", "style"]):
        element.decompose()
    return "\n".join(
        line for line in soup.get_text("\n", strip=True).splitlines() if line.strip()
    )


def sec_submission_to_announcement_text(submission: str) -> Optional[str]:
    announcement_documents = []
    for document in re.findall(
        r"<DOCUMENT>(.*?)</DOCUMENT>", submission, flags=re.IGNORECASE | re.DOTALL
    ):
        document_type = re.search(
            r"<TYPE>\s*([^\r\n<]+)", document, flags=re.IGNORECASE
        )
        document_text = re.search(
            r"<TEXT>(.*?)</TEXT>", document, flags=re.IGNORECASE | re.DOTALL
        )
        if (
            document_type
            and document_type.group(1).strip().upper().startswith("EX-99")
            and document_text
        ):
            text = sec_document_to_text(document_text.group(1))
            if text:
                announcement_documents.append(text)

    if not announcement_documents:
        return None
    return "\n\n".join(announcement_documents)
