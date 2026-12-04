from typing import cast

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.utils.module_loading import import_string

from .clients.base import IBAsyncClient


class IBAsyncClientFactory:
    @classmethod
    def get_client(
        cls,
        expected_type: type,
        **client_kwargs: object,
    ) -> IBAsyncClient:
        client_path = settings.IB_ASYNC_CLIENT
        if not client_path:
            raise ImproperlyConfigured(
                "IB_ASYNC_CLIENT must explicitly reference an "
                "IBAsyncClient implementation."
            )

        client_class = import_string(client_path)
        if not isinstance(client_class, type) or not issubclass(
            client_class,
            expected_type,
        ):
            raise ImproperlyConfigured(
                f"IB_ASYNC_CLIENT '{client_path}' must reference a class "
                f"that inherits from {expected_type.__name__}."
            )

        return cast(IBAsyncClient, client_class(**client_kwargs))
