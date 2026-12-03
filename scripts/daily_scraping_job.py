#!/usr/bin/env python3
"""
BankAuction.AI — Standalone Daily Scraping Job Runner
Can be executed directly via cron, Windows Task Scheduler, or CLI:
    python repo/scripts/daily_scraping_job.py [--source all|bankeauctions|baanknet|findauction|eauctionsindia] [--dry-run]
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / 'backend'

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')
django.setup()

from auctions.daily_scraper import run_daily_scraping

if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description="BankAuction.AI Daily Scraping Job Runner")
    parser.add_argument('--source', choices=['all', 'bankeauctions', 'baanknet', 'findauction', 'eauctionsindia', 'banksauctions'], default='all', help="Scraper source")
    parser.add_argument('--dry-run', action='store_true', help="Dry run without writing to DB or files")
    parser.add_argument('--limit', type=int, default=None, help="Max properties to ingest per source (e.g. 1 for a smoke run)")
    args = parser.parse_args()

    res = run_daily_scraping(dry_run=args.dry_run, source=args.source, max_per_source=args.limit)
    print(f"\nCompleted job {res.get('runId')} with status: {res.get('status')}")
    print(f"Enriched: {res.get('enrichedProperties')}, Net New: {res.get('netNewProperties')}, Total: {res.get('finalTotal')}")
