from datetime import datetime
from django.core.management.base import BaseCommand

from auctions.instagram.auction_completion import (
    IST,
    parse_auction_datetime,
    process_completed_auction_posts,
)


class Command(BaseCommand):
    help = (
        "Marks published Instagram posts whose auction date/time has ended as "
        "'Auction Completed' (status=COMPLETED in DB + official completion update on Instagram)."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Preview expired posts without modifying the database or calling Instagram API.",
        )
        parser.add_argument(
            "--skip-instagram",
            action="store_true",
            help="Update Django database status/captions only without calling Meta Graph API.",
        )
        parser.add_argument(
            "--as-of",
            type=str,
            default=None,
            help="Override current IST date/time for testing (e.g. '2026-11-26' or '2026-11-20 18:00').",
        )
        parser.add_argument(
            "--limit",
            type=int,
            default=None,
            help="Maximum number of expired posts to process in this run.",
        )
        parser.add_argument(
            "--delay",
            type=float,
            default=2.0,
            help="Delay in seconds between live Instagram API calls (default: 2.0).",
        )

    def handle(self, *args, **options):
        now_ist = None
        if options.get("as_of"):
            parsed, _ = parse_auction_datetime(options["as_of"])
            if parsed is None:
                self.stderr.write(self.style.ERROR(f"Could not parse --as-of value: {options['as_of']}"))
                return
            now_ist = parsed
        else:
            now_ist = datetime.now(IST)

        dry_run = bool(options.get("dry_run"))
        skip_instagram = bool(options.get("skip_instagram"))
        limit = options.get("limit")
        delay_sec = float(options.get("delay", 2.0))

        mode_label = "DRY RUN" if dry_run else ("DB ONLY" if skip_instagram else "LIVE")
        self.stdout.write(
            self.style.NOTICE(
                f"[{mode_label}] Checking published Instagram posts for completed auctions (as of {now_ist.strftime('%Y-%m-%d %H:%M:%S %Z')})..."
            )
        )

        summary = process_completed_auction_posts(
            now_ist=now_ist,
            dry_run=dry_run,
            skip_instagram=skip_instagram,
            limit=limit,
            delay_sec=delay_sec,
        )

        for item in summary["items"]:
            prefix = "[WOULD COMPLETE]" if dry_run else "[COMPLETED]"
            ig_note = f" | IG comment={item['ig_comment_id']}" if item.get("ig_comment_id") else ""
            self.stdout.write(
                f"  {prefix} id={item['id']} {item['property_code']} "
                f"(ended: {item['auction_end_date']}){ig_note}"
            )

        if summary["errors"]:
            self.stderr.write(self.style.WARNING("\nWarnings / Instagram API errors:"))
            for err in summary["errors"]:
                self.stderr.write(f"  - {err}")

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone: checked={summary['checked']}, expired={summary['expired']}, "
                f"updated_db={summary['updated_db']}, updated_instagram={summary['updated_instagram']}, "
                f"upcoming={summary['skipped_upcoming']}, unparseable={summary['skipped_unparseable']}"
            )
        )
