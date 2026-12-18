import asyncio
import signal

from django.core.management.base import BaseCommand  # type: ignore[import-untyped]

from ...orchestrators.slack_socket_subscription_worker import (
    SlackSocketSubscriptionWorker,
)


class Command(BaseCommand):
    help = "Starts the Slack Socket Mode event subscriber"

    def handle(self, *args, **options):
        try:
            asyncio.run(self.run())
        except (KeyboardInterrupt, asyncio.CancelledError):
            pass

    async def run(self) -> None:
        loop = asyncio.get_running_loop()
        task = asyncio.current_task()
        if task is None:
            raise RuntimeError("Slack subscriber requires an asyncio task")
        loop.add_signal_handler(signal.SIGTERM, task.cancel)
        worker = SlackSocketSubscriptionWorker()
        try:
            await worker.run()
            await asyncio.Event().wait()
        finally:
            await worker.close()
            loop.remove_signal_handler(signal.SIGTERM)
