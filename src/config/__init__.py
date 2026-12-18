try:
    from .celery import app as celery_app
except ImportError:  # Django remains usable before optional workers are installed.
    celery_app = None

__all__ = ("celery_app",)
