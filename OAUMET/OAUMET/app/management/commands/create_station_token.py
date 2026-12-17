import hashlib
import secrets

from django.core.management.base import BaseCommand, CommandError

from app.models import Station


class Command(BaseCommand):
    help = "Create or rotate an API token for a station; plaintext is shown only once."

    def add_arguments(self, parser):
        parser.add_argument("station_code")

    def handle(self, *args, **options):
        try:
            station = Station.objects.get(code=options["station_code"])
        except Station.DoesNotExist as exc:
            raise CommandError("No station exists with that code.") from exc
        token = secrets.token_urlsafe(32)
        station.api_token_hash = hashlib.sha256(token.encode("utf-8")).hexdigest()
        station.save(update_fields=["api_token_hash"])
        self.stdout.write(self.style.SUCCESS(f"Token provisioned for {station.code}. Copy it now; it will not be shown again."))
        self.stdout.write(token)
