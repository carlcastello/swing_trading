from django.core.management.base import BaseCommand, CommandError

from ...orchestrators import AutomaticAnnouncementsClassificationOrchestrator


class Command(BaseCommand):
    help = "Dispatch automatic classification for a symbol's announcements"

    def add_arguments(self, parser):
        parser.add_argument("--symbol", required=True)

    def handle(self, *args, **options):
        orchestrator = AutomaticAnnouncementsClassificationOrchestrator()
        try:
            result = orchestrator.handle_announcements_classification(
                symbol=options["symbol"]
            )
        except ValueError as exc:
            raise CommandError(str(exc)) from exc
        self.stdout.write(
            self.style.SUCCESS(
                f"Completed {result.processed_count} classifications"
            )
        )
