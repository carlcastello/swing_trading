from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from clients.classification import CompletedClassificationSubmission
from ...models import ClassificationRequest


@dataclass(frozen=True)
class ClassificationGenerationResult:
    request: ClassificationRequest
    response: Optional[object]
    submission: Optional[CompletedClassificationSubmission]
    cost: Decimal
