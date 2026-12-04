import datetime
from django.core.management.base import BaseCommand
from verification.models import VehicleRecord


class Command(BaseCommand):
    help = "Seeds the database with a few dummy vehicle records for testing."

    def handle(self, *args, **options):
        today = datetime.date.today()

        records = [
            dict(
                plate_number="ABC123XY",
                owner_name="Adaeze Okafor",
                license_number="LIC-000123",
                vehicle_make="Toyota",
                vehicle_model="Camry",
                registration_expiry=today + datetime.timedelta(days=200),
                license_expiry=today + datetime.timedelta(days=100),
            ),
            dict(
                plate_number="XYZ987LK",
                owner_name="Emeka Nwosu",
                license_number="LIC-000456",
                vehicle_make="Honda",
                vehicle_model="Accord",
                registration_expiry=today - datetime.timedelta(days=30),
                license_expiry=today + datetime.timedelta(days=50),
            ),
            dict(
                plate_number="LAG456BJ",
                owner_name="Chidinma Eze",
                license_number="LIC-000789",
                vehicle_make="Kia",
                vehicle_model="Rio",
                registration_expiry=today + datetime.timedelta(days=10),
                license_expiry=today - datetime.timedelta(days=15),
            ),
        ]

        created = 0
        for rec in records:
            _, was_created = VehicleRecord.objects.get_or_create(
                plate_number=rec["plate_number"], defaults=rec
            )
            created += int(was_created)

        self.stdout.write(self.style.SUCCESS(f"Done. {created} new record(s) created."))
