from django.core.management.base import BaseCommand

from ...orchestrators.manual_announcements_classification_orchestrator import (
    ManualAnnouncementsClassificationOrchestrator,
)


class Command(BaseCommand):
    help = "Dispatch manual classification for a symbol's outstanding announcements"

    def add_arguments(self, parser):
        parser.add_argument("--symbol", required=True)

    def handle(self, *args, **options):
        result = (
            ManualAnnouncementsClassificationOrchestrator()
            .handle_manual_announcements_classification(symbol=options["symbol"])
        )
        self.stdout.write(
            self.style.SUCCESS(
                f"Dispatched {result.dispatched_count} manual classification requests"
            )
        )
