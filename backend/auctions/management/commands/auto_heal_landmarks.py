"""
Django Management Command: auto_heal_landmarks
==============================================
Runs the Landmark Auto-Healer across properties in the catalog.
Detects complex-in-society patterns, catches locality drift, and auto-corrects
coordinates, Street View 360 metadata, and verified scheme photos.

Usage:
    python manage.py auto_heal_landmarks
    python manage.py auto_heal_landmarks --dry-run
    python manage.py auto_heal_landmarks --auction-id=926325
"""
from django.core.management.base import BaseCommand
from auctions.landmark_auto_healer import auto_heal_catalog_batch, auto_heal_property_landmark_and_gis
from auctions.models import Property


class Command(BaseCommand):
    help = "Autonomously detects complex-in-society patterns and auto-corrects coordinates, 360 studio, and photos."

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Simulate pattern detection and self-healing without saving updates.',
        )
        parser.add_argument(
            '--auction-id',
            type=str,
            default='',
            help='Run auto-healing on a specific auction_id only.',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        target_aid = options['auction_id'].strip()

        if dry_run:
            self.stdout.write(self.style.WARNING("Running in DRY-RUN mode (no database writes)..."))

        if target_aid:
            try:
                prop = Property.objects.get(auction_id=target_aid)
                res = auto_heal_property_landmark_and_gis(prop, dry_run=dry_run)
                self.stdout.write(self.style.SUCCESS(
                    f"Result for #{target_aid}: Healed={res['healed']}, "
                    f"Landmark='{res['detectedLandmark']}', Actions={res['actions']}"
                ))
            except Property.DoesNotExist:
                self.stdout.write(self.style.ERROR(f"Property with auction_id={target_aid} not found."))
            return

        self.stdout.write("Scanning property catalog for complex-in-society patterns and locality drift...")
        stats = auto_heal_catalog_batch(dry_run=dry_run)

        self.stdout.write(self.style.SUCCESS(
            f"Finished! Scanned: {stats['scannedCount']} properties | "
            f"Auto-healed: {stats['healedCount']} properties."
        ))

        for rec in stats['records']:
            self.stdout.write(
                f"  - #{rec['auctionId']}: Landmark='{rec['detectedLandmark']}' -> {rec['actions']}"
            )
