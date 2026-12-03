from django.core.management.base import BaseCommand

from auctions.free_photo_enricher import run_missing_photo_enrichment_batch


class Command(BaseCommand):
    help = (
        "Enriches photo-less properties using 100% free, zero-API-key verified sources: "
        "free Google Street View facade panoramas (<=50m, exact compass bearing) and "
        "free Esri World Imagery aerial satellite parcel views."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview matches without modifying the database.",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=None,
            help="Maximum number of photo-less properties to inspect in this run.",
        )
        parser.add_argument(
            "--no-satellite",
            action="store_true",
            help="Only attach Street View building facades (skip Esri aerial satellite fallback).",
        )
        parser.add_argument(
            "--delay",
            type=float,
            default=0.15,
            help="Polite delay in seconds between network lookups (default: 0.15).",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Re-check properties even if they were checked within the last 7 days.",
        )

    def handle(self, *args, **options):
        dry_run = bool(options.get("dry_run"))
        limit = options.get("limit")
        include_satellite = not bool(options.get("no_satellite"))
        delay = float(options.get("delay", 0.15))
        force = bool(options.get("force"))
        cooldown_hours = 0.0 if (force or dry_run) else 168.0

        mode = "DRY RUN" if dry_run else "LIVE"
        tag = "[WOULD ADD]" if dry_run else "[ADDED]"
        self.stdout.write(
            self.style.NOTICE(
                f"[{mode}] Running free photo enrichment "
                f"(satellite={'ON' if include_satellite else 'OFF'}, force={'ON' if force else 'OFF'})..."
            )
        )

        def _log_enriched(idx, total, prop, res):
            self.stdout.write(
                f"  {tag} ({idx}/{total}) {prop.property_id} | {res['method']} | {prop.title[:58]}"
            )

        summary = run_missing_photo_enrichment_batch(
            limit=limit,
            include_satellite=include_satellite,
            dry_run=dry_run,
            delay=delay,
            cooldown_hours=cooldown_hours,
            on_enriched=_log_enriched,
        )

        if summary.get("busy"):
            self.stdout.write(self.style.WARNING("Another photo enrichment batch is already running."))
            return

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone: inspected={summary['inspected']}, added={summary['added']} "
                f"(streetview={summary['streetview']}, satellite={summary['satellite']}), "
                f"skipped={summary['skipped']}, centroids_guarded={summary['centroidsGuarded']}"
            )
        )
