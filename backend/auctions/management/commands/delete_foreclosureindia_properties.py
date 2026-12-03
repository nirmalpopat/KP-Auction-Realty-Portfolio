"""
Django Management Command: delete_foreclosureindia_properties

Safely and permanently deletes all properties originating from Foreclosure India
(source='foreclosureindia.com', source='ForeclosureIndia', or detail_url containing 'foreclosureindia'),
cascades related records (media, logs, posts), scrubs any secondary document references,
and performs a comprehensive verification before and after deletion.

Usage:
    python manage.py delete_foreclosureindia_properties            # Dry-run / Verification mode
    python manage.py delete_foreclosureindia_properties --confirm  # Executes deletion transactionally
"""

import logging
from django.core.management.base import BaseCommand
from django.db import transaction
from django.db.models import Q, Count
from auctions.models import Property, PropertyMedia, UserActivityLog, InstagramPost

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Verify and delete all properties originating from Foreclosure India and scrub remaining references."

    def add_arguments(self, parser):
        parser.add_argument(
            '--confirm',
            action='store_true',
            help='Execute the deletion transactionally. Without this flag, runs in safe dry-run inspection mode.',
        )
        parser.add_argument(
            '--verbose',
            action='store_true',
            help='Print detailed list of all auction IDs and titles marked for deletion.',
        )

    def handle(self, *args, **options):
        confirm = options['confirm']
        verbose = options['verbose']

        self.stdout.write("=" * 80)
        self.stdout.write(self.style.NOTICE("🔍 [Step 1] Inspecting Database for Foreclosure India Properties..."))

        total_db_props = Property.objects.count()

        # Query all Foreclosure India properties
        target_query = Property.objects.filter(
            Q(source__icontains='foreclosure') |
            Q(detail_url__icontains='foreclosureindia')
        )
        target_count = target_query.count()

        if target_count == 0:
            self.stdout.write(self.style.SUCCESS("✅ Zero Foreclosure India properties found in the database. Nothing to delete."))
            return

        # Breakdown by source
        source_breakdown = target_query.values('source').annotate(cnt=Count('id')).order_by('-cnt')
        self.stdout.write(f"\nFound {target_count} Foreclosure India properties out of {total_db_props} total properties in DB:")
        for s in source_breakdown:
            self.stdout.write(f"  • source='{s['source']}': {s['cnt']} properties")

        # Related objects inspection
        media_count = PropertyMedia.objects.filter(property__in=target_query).count()
        logs_count = UserActivityLog.objects.filter(property__in=target_query).count()
        insta_count = InstagramPost.objects.filter(property__in=target_query).count()

        self.stdout.write(f"\nCascaded related objects that will be deleted:")
        self.stdout.write(f"  • PropertyMedia records: {media_count}")
        self.stdout.write(f"  • UserActivityLog records: {logs_count}")
        self.stdout.write(f"  • InstagramPost records: {insta_count}")

        # Secondary document link references in non-target properties
        remaining_with_fi_docs = []
        for p in Property.objects.exclude(id__in=target_query.values_list('id', flat=True)):
            docs = p.auction_documents or []
            if any('foreclosureindia' in str(d).lower() for d in docs):
                remaining_with_fi_docs.append(p)
        self.stdout.write(f"  • Remaining properties with secondary ForeclosureIndia URLs in auction_documents: {len(remaining_with_fi_docs)}")

        # Print properties sample or full list
        target_props = list(target_query)
        sample_size = len(target_props) if verbose else min(10, len(target_props))
        self.stdout.write(f"\nProperties marked for deletion ({'Full List' if verbose else f'Sample of {sample_size}/{target_count}'}):")
        for idx, p in enumerate(target_props[:sample_size], start=1):
            price_display = f"₹{p.reserve_price:,.0f}" if p.reserve_price else (p.price_text or "N/A")
            self.stdout.write(f"  [{idx:03d}] ID: {p.auction_id} | Source: {p.source} | Price: {price_display} | Title: {p.title[:65]}")
        if not verbose and target_count > sample_size:
            self.stdout.write(f"  ... and {target_count - sample_size} more (run with --verbose to view all).")

        # Execution or Dry-Run exit
        if not confirm:
            self.stdout.write(self.style.WARNING(
                "\n⚠️  DRY-RUN MODE: No changes have been made to the database.\n"
                "To execute this deletion, re-run with --confirm:\n"
                "  python repo/backend/manage.py delete_foreclosureindia_properties --confirm"
            ))
            return

        self.stdout.write(self.style.NOTICE("\n🗑️  [Step 2] Executing deletion inside atomic transaction..."))
        with transaction.atomic():
            # 1. Scrub secondary foreclosureindia document URLs from remaining properties
            scrubbed_count = 0
            for p in remaining_with_fi_docs:
                clean_docs = [d for d in (p.auction_documents or []) if 'foreclosureindia' not in str(d).lower()]
                p.auction_documents = clean_docs
                p.save(update_fields=['auction_documents'])
                scrubbed_count += 1
            if scrubbed_count:
                self.stdout.write(f"  Cleaned secondary foreclosureindia document links on {scrubbed_count} properties.")

            # 2. Delete all target properties (Django will cascade delete PropertyMedia, UserActivityLog, InstagramPost)
            deleted_info = target_query.delete()
            self.stdout.write(f"  Deleted rows summary: {deleted_info}")

        # Post-Deletion Verification
        self.stdout.write(self.style.NOTICE("\n🔬 [Step 3] Running Post-Deletion Verification..."))
        post_check_count = Property.objects.filter(
            Q(source__icontains='foreclosure') |
            Q(detail_url__icontains='foreclosureindia')
        ).count()
        remaining_db_props = Property.objects.count()

        if post_check_count == 0:
            self.stdout.write(self.style.SUCCESS(
                f"✅ VERIFICATION PASSED: Exactly 0 Foreclosure India properties remain in the database!\n"
                f"  • Deleted Foreclosure India Properties: {target_count}\n"
                f"  • Remaining Active Properties in Catalog: {remaining_db_props}\n"
                f"  • Previous Total: {total_db_props} -> New Total: {remaining_db_props}"
            ))
        else:
            self.stdout.write(self.style.ERROR(
                f"❌ VERIFICATION FAILED: {post_check_count} Foreclosure India properties still detected!"
            ))
