from django.core.exceptions import ImproperlyConfigured

from fundamental_analysis.repositories.datatypes.classification_provider import (
    ClassificationProvider,
)

from .base import ClassificationClient
from .openai import OpenAIClassificationClient
from .integration.slack import SlackClassificationClient


class ClassificationClientFactory:
    """Create and cache the client configured for each provider."""

    _clients: dict[ClassificationProvider, ClassificationClient] = {}

    @classmethod
    def get_client(
        cls,
        provider: ClassificationProvider,
    ) -> ClassificationClient:
        if provider not in cls._clients:
            client_class = {
                ClassificationProvider.OPENAI_API: OpenAIClassificationClient,
                ClassificationProvider.MANUAL_CHATGPT: SlackClassificationClient,
            }.get(provider)
            if client_class is None:
                raise ImproperlyConfigured(
                    f"No classification client configured for {provider.name}"
                )
            cls._clients[provider] = client_class()
        return cls._clients[provider]

    @classmethod
    def reset_clients(cls) -> None:
        cls._clients = {}
