from dataclasses import dataclass
from typing import Optional


@dataclass
class Notification:
    text: str
    blocks: Optional[list] = None
