#!/usr/bin/env python3
"""
BankAuction.AI — Standalone Daily Instagram Job Runner
Publishes unposted bank auction properties with verified photos to Instagram (@bankauctions_deals).

Can be executed directly via Windows Task Scheduler, CLI, or cron:
    python repo/scripts/daily_instagram_job.py [--limit 80] [--dry-run] [--token <META_ACCESS_TOKEN>]
"""

import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = REPO_ROOT / 'backend'

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')

import django
django.setup()

from django.core.management import call_command


def run_instagram_job(limit=25, delay=15, dry_run=False, force=False, token=None, property_id=None):
    kwargs = {
        'limit': limit,
        'delay': delay,
        'dry_run': dry_run,
        'force': force,
    }
    if token:
        kwargs['token'] = token
    if property_id:
        kwargs['property_id'] = property_id

    print(f"🚀 [Standalone Instagram Runner] Starting Instagram daily job...")
    print(f"   Target Limit: {limit} | Delay: {delay}s | Dry Run: {dry_run} | Property ID: {property_id or 'All'}")
    
    call_command('post_daily_instagram', **kwargs)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description="BankAuction.AI Daily Instagram Publisher")
    parser.add_argument('--limit', type=int, default=25, help="Max number of unposted properties to publish (default: 25)")
    parser.add_argument('--delay', type=int, default=15, help="Seconds between posts to avoid Meta rate limits (default: 15)")
    parser.add_argument('--dry-run', action='store_true', help="Generate creatives and verify without posting live to Meta")
    parser.add_argument('--force', action='store_true', help="Force posting even if property was already published")
    parser.add_argument('--property-id', type=str, default=None, help="Specific property ID to publish")
    parser.add_argument('--token', type=str, default=None, help="Custom Meta Page/User Access Token")

    args = parser.parse_args()

    run_instagram_job(
        limit=args.limit,
        delay=args.delay,
        dry_run=args.dry_run,
        force=args.force,
        token=args.token,
        property_id=args.property_id
    )
