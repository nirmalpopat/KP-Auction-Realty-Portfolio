"""
Django management command to execute the automated daily auction scraping and ingestion job.
Supports sources: all, bankeauctions, baanknet, findauction, eauctionsindia, banksauctions, hecta,
bankauctiondeals, auctiontiger, bidbazaar, xpertauction.
"""

from django.core.management.base import BaseCommand
from auctions.daily_scraper import SOURCE_CHOICES, run_daily_scraping


class Command(BaseCommand):
    help = "Run the automated multi-portal daily auction scraping, deduplication, and accuracy verification job."

    def add_arguments(self, parser):
        parser.add_argument(
            '--source',
            type=str,
            default='all',
            choices=SOURCE_CHOICES,
            help='Specify the portal to scrape (default: all)',
        )
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Simulate scraping and evaluation without committing changes to disk or database',
        )
        parser.add_argument(
            '--limit',
            type=int,
            default=None,
            help='Max properties to ingest per source (e.g. --limit 1 for a smoke run)',
        )

    def handle(self, *args, **options):
        source = options['source']
        dry_run = options['dry_run']
        limit = options['limit']

        self.stdout.write(self.style.NOTICE(f"Triggering daily scraping job: source={source}, dry_run={dry_run}, limit={limit}"))
        result = run_daily_scraping(dry_run=dry_run, source=source, max_per_source=limit)

        for portal, stats in sorted((result.get('sourceStats') or {}).items()):
            self.stdout.write(
                f"  {portal}: scanned={stats['scanned']} netNew={stats['netNew']} enriched={stats['enriched']}"
            )

        if result.get('status') == 'SUCCESS':
            self.stdout.write(self.style.SUCCESS(
                f"Successfully completed daily scraper job {result.get('runId')}! "
                f"Enriched: {result.get('enrichedProperties')}, "
                f"Net New: {result.get('netNewProperties')}, "
                f"Total Catalog: {result.get('finalTotal')}"
            ))
        else:
            self.stdout.write(self.style.WARNING(
                f"Scraper job completed with status: {result.get('status')}. "
                f"Enriched: {result.get('enrichedProperties')}, "
                f"Net New: {result.get('netNewProperties')}"
            ))
