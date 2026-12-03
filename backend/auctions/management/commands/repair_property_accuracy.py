"""
Generic DB repair driven by coordinate + image audits.

Safe actions only:
  - apply_building_pin  — set GPS from auto_matched curated building
  - clear_bogus_pin     — null out city-centre / locality-vetoed pins when no building match
  - refresh_photos      — re-run provenance + Street View recovery (via Property.save)

Examples:
    python manage.py repair_property_accuracy --dry-run
    python manage.py repair_property_accuracy
    python manage.py repair_property_accuracy --photos-only
    python manage.py repair_property_accuracy --coords-only
    python manage.py repair_property_accuracy --auction-id 151508 --auction-id 886497
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from auctions.models import Property
from auctions.property_repair import repair_queryset
from auctions.views import clear_catalog_cache


class Command(BaseCommand):
    help = "Repair property GPS + photos from audits (reusable; never invents locality pins)."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Plan only; do not save.")
        parser.add_argument("--coords-only", action="store_true", help="Only pin actions.")
        parser.add_argument("--photos-only", action="store_true", help="Only photo refresh.")
        parser.add_argument(
            "--auction-id",
            action="append",
            default=[],
            help="Only these auction IDs (repeatable).",
        )
        parser.add_argument("--limit", type=int, default=0, help="Max properties to change (0 = all).")
        parser.add_argument("--csv", type=str, default="", help="Write change log CSV.")
        parser.add_argument("--json", type=str, default="", help="Write change log JSON.")

    def handle(self, *args, **options):
        dry_run = bool(options["dry_run"])
        coords_only = bool(options["coords_only"])
        photos_only = bool(options["photos_only"])
        if coords_only and photos_only:
            self.stderr.write(self.style.ERROR("Use only one of --coords-only / --photos-only."))
            return

        coords = not photos_only
        photos = not coords_only

        auction_ids = [str(a) for a in (options["auction_id"] or [])]
        qs = Property.objects.all().order_by("auction_id")
        if auction_ids:
            qs = qs.filter(auction_id__in=auction_ids)

        results, summary = repair_queryset(
            qs,
            dry_run=dry_run,
            coords=coords,
            photos=photos,
            limit=int(options["limit"] or 0),
        )

        mode = "DRY-RUN" if dry_run else "APPLIED"
        self.stdout.write(self.style.NOTICE(
            f"[{mode}] scanned={summary['scanned']} changing={summary['changed']} "
            f"building_pin={summary['apply_building_pin']} "
            f"clear_pin={summary['clear_bogus_pin']} "
            f"photos={summary['refresh_photos']}"
        ))

        for r in results[:40]:
            style = self.style.WARNING if dry_run else self.style.SUCCESS
            self.stdout.write(style(
                f"#{r['auction_id']} actions={','.join(r.get('actions') or [])}"
            ))
            for reason in r.get("reasons") or []:
                self.stdout.write(f"    - {reason}")
            after = r.get("after") or {}
            before = r.get("before") or {}
            if not dry_run and after:
                if before.get("latitude") != after.get("latitude") or before.get("longitude") != after.get("longitude"):
                    self.stdout.write(
                        f"    pin {before.get('latitude')},{before.get('longitude')} "
                        f"→ {after.get('latitude')},{after.get('longitude')}"
                    )
                if before.get("photo_count") != after.get("photo_count") or before.get("image_match_type") != after.get("image_match_type"):
                    self.stdout.write(
                        f"    photos {before.get('photo_count')}→{after.get('photo_count')} "
                        f"match {before.get('image_match_type')}→{after.get('image_match_type')}"
                    )
        if len(results) > 40:
            self.stdout.write(f"    … {len(results) - 40} more")

        csv_path = (options.get("csv") or "").strip()
        if csv_path:
            path = Path(csv_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            fields = [
                "auction_id", "property_id", "title", "actions", "reasons",
                "coord_verdict", "image_verdict", "building_place",
                "building_lat", "building_lng", "before_lat", "before_lng",
                "after_lat", "after_lng", "before_photos", "after_photos",
                "before_match", "after_match",
            ]
            with path.open("w", newline="", encoding="utf-8") as fh:
                w = csv.DictWriter(fh, fieldnames=fields)
                w.writeheader()
                for r in results:
                    b, a = r.get("before") or {}, r.get("after") or {}
                    w.writerow({
                        "auction_id": r.get("auction_id"),
                        "property_id": r.get("property_id"),
                        "title": r.get("title"),
                        "actions": "|".join(r.get("actions") or []),
                        "reasons": " || ".join(r.get("reasons") or []),
                        "coord_verdict": r.get("coord_verdict"),
                        "image_verdict": r.get("image_verdict"),
                        "building_place": r.get("building_place"),
                        "building_lat": r.get("building_lat"),
                        "building_lng": r.get("building_lng"),
                        "before_lat": b.get("latitude"),
                        "before_lng": b.get("longitude"),
                        "after_lat": a.get("latitude"),
                        "after_lng": a.get("longitude"),
                        "before_photos": b.get("photo_count"),
                        "after_photos": a.get("photo_count"),
                        "before_match": b.get("image_match_type"),
                        "after_match": a.get("image_match_type"),
                    })
            self.stdout.write(self.style.SUCCESS(f"Wrote CSV {path.resolve()}"))

        json_path = (options.get("json") or "").strip()
        if json_path:
            path = Path(json_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps({"summary": summary, "rows": results}, indent=2, default=str),
                encoding="utf-8",
            )
            self.stdout.write(self.style.SUCCESS(f"Wrote JSON {path.resolve()}"))

        if not dry_run and results:
            clear_catalog_cache()
            self.stdout.write(self.style.SUCCESS("Catalog cache cleared."))

        self.stdout.write(self.style.SUCCESS(
            "Done. Re-check with: "
            "python manage.py audit_no_photo_coordinates && "
            "python manage.py audit_property_images"
        ))
