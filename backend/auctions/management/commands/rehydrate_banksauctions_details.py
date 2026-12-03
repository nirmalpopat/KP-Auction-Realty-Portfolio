"""
Repair existing banksauctions.com rows from their live detail pages.

Catalog cards often store slug titles ("Sarfaesi In Gandhinagar") without society/GPS.
This command re-fetches each listing's detail HTML and applies address, society, borrower,
and the portal Google Maps pin — the same truth path the scraper should use going forward.

Examples:
    python manage.py rehydrate_banksauctions_details --dry-run
    python manage.py rehydrate_banksauctions_details --only-needs-fix --limit 20
    python manage.py rehydrate_banksauctions_details --auction-id 5409381
    python manage.py rehydrate_banksauctions_details --only-needs-fix
"""
from __future__ import annotations

from django.core.management.base import BaseCommand

from auctions.banksauctions_detail import (
    apply_banksauctions_detail_to_property,
    banksauctions_detail_url_candidates,
    parse_banksauctions_detail_html,
    property_needs_banksauctions_rehydrate,
)
from auctions.daily_scraper import StealthHttpClient
from auctions.models import Property
from auctions.views import clear_catalog_cache


class Command(BaseCommand):
    help = "Rehydrate banksauctions listings from detail pages (address, society, portal GPS)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Fetch and report without saving.")
        parser.add_argument("--limit", type=int, default=0, help="Max properties to process (0 = all).")
        parser.add_argument("--auction-id", action="append", default=[], help="Only these auction IDs (repeatable).")
        parser.add_argument(
            "--only-needs-fix",
            action="store_true",
            help="Skip rows that already have a portal pin and a non-shallow title/address.",
        )
        parser.add_argument(
            "--force",
            action="store_true",
            help="Re-fetch even when the row looks complete (still only banksauctions source).",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        limit = int(options["limit"] or 0)
        only_needs = options["only_needs_fix"]
        force = options["force"]
        auction_ids = [str(a) for a in (options["auction_id"] or [])]

        qs = Property.objects.filter(source__icontains="banksauction").order_by("id")
        if auction_ids:
            qs = qs.filter(auction_id__in=auction_ids)

        props = list(qs)
        if only_needs and not force:
            props = [p for p in props if property_needs_banksauctions_rehydrate(p)]
        if limit > 0:
            props = props[:limit]

        self.stdout.write(
            self.style.NOTICE(
                f"BanksAuctions rehydrate: {len(props)} row(s)"
                f"{' [DRY-RUN]' if dry_run else ''}…"
            )
        )
        if not props:
            self.stdout.write(self.style.SUCCESS("Nothing to do."))
            return

        client = StealthHttpClient(min_delay=1.0, max_delay=2.0)
        scanned = updated = failed = skipped = 0

        for prop in props:
            scanned += 1
            urls = banksauctions_detail_url_candidates(prop)
            if not urls:
                failed += 1
                self.stdout.write(self.style.WARNING(f"  #{prop.auction_id}: no detail URL"))
                continue
            resp = None
            url = urls[0]
            last_code = None
            try:
                for url in urls:
                    resp = client.request("GET", url)
                    last_code = getattr(resp, "status_code", None) if resp else None
                    if resp and last_code == 200:
                        break
                    resp = None
            except Exception as exc:
                failed += 1
                self.stdout.write(self.style.ERROR(f"  #{prop.auction_id}: request error {exc}"))
                continue
            if not resp:
                failed += 1
                self.stdout.write(
                    self.style.ERROR(f"  #{prop.auction_id}: HTTP {last_code} for {urls[-1]}")
                )
                continue

            detail = parse_banksauctions_detail_html(resp.text or "")
            if not detail:
                skipped += 1
                self.stdout.write(self.style.WARNING(f"  #{prop.auction_id}: no detail fields parsed"))
                continue

            changed = apply_banksauctions_detail_to_property(prop, detail)
            if not changed:
                skipped += 1
                self.stdout.write(f"  #{prop.auction_id}: already up to date")
                continue

            pin = detail.get("latitude"), detail.get("longitude")
            self.stdout.write(
                f"  #{prop.auction_id}: {', '.join(changed)}"
                f" | title={prop.title!r}"
                f" | pin={pin}"
            )
            if not dry_run:
                model_fields = {
                    "title",
                    "description",
                    "city",
                    "sub_district",
                    "borrower",
                    "latitude",
                    "longitude",
                    "ai_due_diligence",
                }
                update_fields = sorted(model_fields.intersection(changed))
                # projectName / sourcedLocation live inside ai_due_diligence JSON
                if changed and "ai_due_diligence" not in update_fields:
                    update_fields.append("ai_due_diligence")
                prop.save(update_fields=update_fields)
            updated += 1

        if not dry_run and updated:
            try:
                clear_catalog_cache()
            except Exception:
                pass

        self.stdout.write(
            self.style.SUCCESS(
                f"Done. scanned={scanned} updated={updated} skipped={skipped} failed={failed}"
                f"{' (dry-run, not saved)' if dry_run else ''}"
            )
        )
