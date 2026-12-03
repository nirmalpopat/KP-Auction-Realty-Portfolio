"""
Audit every property's photos against a fresh provenance evaluation.

Does NOT trust stored image_match_type / has_verified_photo / image_accuracy_score.
Re-runs evaluate_photo_provenance_and_accuracy and flags mismatches, vetoed URLs,
false "verified" claims, and recoverable Street View still missing from photos[].

Examples:
    python manage.py audit_property_images
    python manage.py audit_property_images --verdict FAIL
    python manage.py audit_property_images --no-photo-only
    python manage.py audit_property_images --csv reports/image_audit.csv --json reports/image_audit.json
    python manage.py audit_property_images --auction-id 3756168
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from auctions.image_audit import audit_all_property_images, audit_property_images
from auctions.location_audit import property_has_no_photos
from auctions.models import Property


class Command(BaseCommand):
    help = "Audit property images/photos without trusting stored accuracy labels."

    def add_arguments(self, parser):
        parser.add_argument(
            "--verdict",
            choices=["FAIL", "WARN", "OK", "ALL"],
            default="ALL",
            help="Only print rows with this verdict (default ALL).",
        )
        parser.add_argument("--csv", type=str, default="", help="Write full audit CSV.")
        parser.add_argument("--json", type=str, default="", help="Write full audit JSON.")
        parser.add_argument(
            "--auction-id",
            action="append",
            default=[],
            help="Only these auction IDs (repeatable).",
        )
        parser.add_argument(
            "--no-photo-only",
            action="store_true",
            help="Only properties that currently have no photos.",
        )
        parser.add_argument(
            "--with-photo-only",
            action="store_true",
            help="Only properties that currently have photos.",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=0,
            help="Max rows to print to stdout (0 = all matching).",
        )
        parser.add_argument(
            "--show-ok",
            action="store_true",
            help="Include OK rows in stdout (always included in --csv/--json).",
        )

    def handle(self, *args, **options):
        auction_ids = [str(a) for a in (options["auction_id"] or [])]
        qs = Property.objects.all().order_by("auction_id")
        if auction_ids:
            qs = qs.filter(auction_id__in=auction_ids)

        if options["no_photo_only"] or options["with_photo_only"]:
            props = list(qs)
            if options["no_photo_only"]:
                props = [p for p in props if property_has_no_photos(p)]
            if options["with_photo_only"]:
                props = [p for p in props if not property_has_no_photos(p)]
            rows = [audit_property_images(p) for p in props]
            order = {"FAIL": 0, "WARN": 1, "OK": 2}
            rows.sort(key=lambda r: (order.get(r["verdict"], 9), r["auction_id"]))
            summary = {
                "checked": len(rows),
                "fail": sum(1 for r in rows if r["verdict"] == "FAIL"),
                "warn": sum(1 for r in rows if r["verdict"] == "WARN"),
                "ok": sum(1 for r in rows if r["verdict"] == "OK"),
                "with_stored_photos": sum(1 for r in rows if r["stored_photo_count"] > 0),
                "without_stored_photos": sum(1 for r in rows if r["stored_photo_count"] == 0),
            }
            flag_counts = {}
            for r in rows:
                for f in r["flags"]:
                    flag_counts[f] = flag_counts.get(f, 0) + 1
            summary["flags"] = flag_counts
        else:
            rows, summary = audit_all_property_images(qs)

        verdict_filter = options["verdict"]
        show_ok = options["show_ok"] or verdict_filter == "OK"
        printable = rows
        if verdict_filter != "ALL":
            printable = [r for r in rows if r["verdict"] == verdict_filter]
        elif not show_ok:
            printable = [r for r in rows if r["verdict"] != "OK"]

        limit = int(options["limit"] or 0)
        if limit > 0:
            printable = printable[:limit]

        self.stdout.write(self.style.NOTICE(
            f"Image audit: checked={summary['checked']} "
            f"FAIL={summary['fail']} WARN={summary['warn']} OK={summary['ok']} "
            f"(with_photos={summary.get('with_stored_photos', '?')} "
            f"no_photos={summary.get('without_stored_photos', '?')})"
        ))
        flags = summary.get("flags") or {}
        if flags:
            self.stdout.write("Flag counts:")
            for name, n in sorted(flags.items(), key=lambda kv: (-kv[1], kv[0])):
                self.stdout.write(f"  {name}: {n}")

        for r in printable:
            style = self.style.ERROR if r["verdict"] == "FAIL" else (
                self.style.WARNING if r["verdict"] == "WARN" else self.style.SUCCESS
            )
            self.stdout.write(style(
                f"[{r['verdict']}] #{r['auction_id']} stored={r['stored_match_type'] or '-'} "
                f"fresh={r['fresh_match_type'] or '-'} "
                f"photos={r['stored_photo_count']}→{r['fresh_photo_count']} "
                f"flags={','.join(r['flags']) or '-'}"
            ))
            self.stdout.write(f"    {r['title']}")
            for note in r.get("notes") or []:
                self.stdout.write(f"    - {note}")

        csv_path = (options.get("csv") or "").strip()
        if csv_path:
            path = Path(csv_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            fieldnames = [
                "verdict", "auction_id", "property_id", "source", "title",
                "stored_match_type", "fresh_match_type",
                "stored_score", "fresh_score",
                "stored_verified", "fresh_verified",
                "stored_photo_count", "fresh_photo_count", "rejected_count",
                "rejected_reasons", "auto_matched", "auto_matched_place",
                "flags", "notes", "detail_url",
                "sample_stored_photo", "sample_fresh_photo",
            ]
            with path.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=fieldnames)
                writer.writeheader()
                for r in rows:
                    writer.writerow({
                        **{k: r.get(k) for k in fieldnames if k not in ("flags", "notes", "rejected_reasons")},
                        "rejected_reasons": "|".join(r.get("rejected_reasons") or []),
                        "flags": "|".join(r.get("flags") or []),
                        "notes": " || ".join(r.get("notes") or []),
                    })
            self.stdout.write(self.style.SUCCESS(f"Wrote CSV {path.resolve()} ({len(rows)} rows)"))

        json_path = (options.get("json") or "").strip()
        if json_path:
            path = Path(json_path)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(
                json.dumps({"summary": summary, "rows": rows}, indent=2, default=str),
                encoding="utf-8",
            )
            self.stdout.write(self.style.SUCCESS(f"Wrote JSON {path.resolve()}"))

        if summary["fail"]:
            self.stdout.write(self.style.ERROR(
                f"{summary['fail']} FAIL — do not trust these photo / verified labels."
            ))
        elif summary["warn"]:
            self.stdout.write(self.style.WARNING(
                f"{summary['warn']} WARN — stale labels or recoverable Street View."
            ))
        else:
            self.stdout.write(self.style.SUCCESS("All checked image rows look OK under fresh provenance."))
