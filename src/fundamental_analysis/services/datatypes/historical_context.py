from dataclasses import dataclass

from ...schemas import HistoricalContext


@dataclass(frozen=True)
class HistoricalContextResult:
    context: HistoricalContext
    announcement_count: int
