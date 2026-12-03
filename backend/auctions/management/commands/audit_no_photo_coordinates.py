"""
Audit every property with no photos and report whether its map pin looks trustworthy.

Does NOT invent new pins. Flags:
  FAIL  — missing/fallback/outside AUDA / locality veto / far from curated building
  WARN  — approximate source, near-miss vs building, resolve≠row, recoverable Street View
  OK    — pin agrees with listing text and no curated-building contradiction

Examples:
    python manage.py audit_no_photo_coordinates
    python manage.py audit_no_photo_coordinates --verdict FAIL
    python manage.py audit_no_photo_coordinates --csv reports/no_photo_coords.csv
    python manage.py audit_no_photo_coordinates --json reports/no_photo_coords.json
    python manage.py audit_no_photo_coordinates --auction-id 3756168
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

from django.core.management.base import BaseCommand

from auctions.location_audit import audit_no_photo_coordinates, audit_property_coordinates, property_has_no_photos
from auctions.models import Property


class Command(BaseCommand):
    help = "Audit coordinates for properties that have no photos (distrust stored accuracy labels)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--verdict",
            choices=["FAIL", "WARN", "OK", "ALL"],
            default="ALL",
            help="Only print rows with this verdict (default ALL).",
        )
        parser.add_argument(
            "--csv",
            type=str,
            default="",
            help="Write full audit table to this CSV path.",
        )
        parser.add_argument(
            "--json",
            type=str,
            default="",
            help="Write full audit JSON (rows + summary) to this path.",
        )
        parser.add_argument(
            "--auction-id",
            action="append",
            default=[],
            help="Only these auction IDs (repeatable). Still must have no photos unless --include-with-photos.",
        )
        parser.add_argument(
            "--include-with-photos",
            action="store_true",
            help="Also audit properties that already have photos (full catalog pin check).",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=0,
            help="Max rows to print to stdout (0 = print all matching verdict).",
        )
        parser.add_argument(
            "--show-ok",
            action="store_true",
            help="Include OK rows in stdout (still always written to --csv/--json).",
        )

    def handle(self, *args, **options):
        auction_ids = [str(a) for a in (options["auction_id"] or [])]
        qs = Property.objects.all().order_by("auction_id")
        if auction_ids:
            qs = qs.filter(auction_id__in=auction_ids)

        if options["include_with_photos"]:
            rows = [audit_property_coordinates(p) for p in qs.iterator(chunk_size=100)]
            order = {"FAIL": 0, "WARN": 1, "OK": 2}
            rows.sort(key=lambda r: (order.get(r["verdict"], 9), -(r.get("dist_to_building_m") or 0), r["auction_id"]))
            summary = {
                "checked": len(rows),
                "fail": sum(1 for r in rows if r["verdict"] == "FAIL"),
                "warn": sum(1 for r in rows if r["verdict"] == "WARN"),
                "ok": sum(1 for r in rows if r["verdict"] == "OK"),
            }
            flag_counts = {}
            for r in rows:
                for f in r["flags"]:
                    flag_counts[f] = flag_counts.get(f, 0) + 1
            summary["flags"] = flag_counts
        else:
            # Pre-filter in Python via shared helper (photos is JSONField — empty-list filter is flaky across DBs).
            if auction_ids:
                candidates = list(qs)
                rows = [
                    audit_property_coordinates(p)
                    for p in candidates
                    if property_has_no_photos(p)
                ]
                order = {"FAIL": 0, "WARN": 1, "OK": 2}
                rows.sort(
                    key=lambda r: (order.get(r["verdict"], 9), -(r.get("dist_to_building_m") or 0), r["auction_id"])
                )
                summary = {
                    "checked": len(rows),
                    "fail": sum(1 for r in rows if r["verdict"] == "FAIL"),
                    "warn": sum(1 for r in rows if r["verdict"] == "WARN"),
                    "ok": sum(1 for r in rows if r["verdict"] == "OK"),
                }
                flag_counts = {}
                for r in rows:
                    for f in r["flags"]:
                        flag_counts[f] = flag_counts.get(f, 0) + 1
                summary["flags"] = flag_counts
            else:
                rows, summary = audit_no_photo_coordinates(qs)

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
            f"No-photo coordinate audit: checked={summary['checked']} "
            f"FAIL={summary['fail']} WARN={summary['warn']} OK={summary['ok']}"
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
            dist = r.get("dist_to_building_m")
            dist_s = f" distBuilding={dist:.0f}m" if dist is not None else ""
            self.stdout.write(style(
                f"[{r['verdict']}] #{r['auction_id']} {r['row_lat']},{r['row_lng']} "
                f"src={r['location_source']}{dist_s} flags={','.join(r['flags']) or '-'}"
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
                "image_match_type", "location_source",
                "row_lat", "row_lng", "sourced_lat", "sourced_lng", "sourced_portal",
                "resolved_lat", "resolved_lng",
                "building_place", "building_lat", "building_lng", "dist_to_building_m",
                "auto_matched", "flags", "notes", "detail_url",
            ]
            with path.open("w", newline="", encoding="utf-8") as fh:
                writer = csv.DictWriter(fh, fieldnames=fieldnames)
                writer.writeheader()
                for r in rows:
                    writer.writerow({
                        **{k: r.get(k) for k in fieldnames if k not in ("flags", "notes")},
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
                f"{summary['fail']} FAIL — pins are wrong or untrustworthy; do not treat as verified GPS."
            ))
        elif summary["warn"]:
            self.stdout.write(self.style.WARNING(
                f"{summary['warn']} WARN — review approximate pins / recoverable Street View."
            ))
        else:
            self.stdout.write(self.style.SUCCESS("All checked no-photo properties look OK under current rules."))
