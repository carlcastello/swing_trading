from abc import ABC, abstractmethod

from fundamental_analysis.repositories.datatypes.classification_provider import (
    ClassificationProvider,
)

from .datatypes import ClassificationClientRequest, ClassificationSubmission


class ClassificationClient(ABC):
    """External provider capable of accepting a classification request."""

    provider: ClassificationProvider
    model_identifier: str

    @abstractmethod
    def submit(
        self,
        request: ClassificationClientRequest,
    ) -> ClassificationSubmission:
        raise NotImplementedError
