from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class Notification:
    text: str
    blocks: Optional[list] = None


@dataclass(frozen=True)
class SlackFile:
    filename: str
    content: bytes
    title: str


@dataclass(frozen=True)
class SocketEvent:
    request_type: str
    envelope_id: str | None
    payload: dict[str, Any]
