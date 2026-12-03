#!/usr/bin/env python3
"""
BankAuction.AI — Daily Scraper Background Daemon
Runs an infinite schedule loop that triggers `run_daily_scraping()` at 06:00 AM IST every day.
"""

import sys
import time
import datetime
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

def main():
    print("=" * 60)
    print("🛡️ BankAuction.AI Daily Scraper Daemon Started")
    print("⏰ Schedule: Daily at 06:00 AM IST")
    print("=" * 60)

    last_run_date = None

    while True:
        now = datetime.datetime.now()
        # Check if it's 6:00 AM or later and haven't run today
        if now.hour == 6 and now.minute == 0 and last_run_date != now.date():
            print(f"\n[DAEMON] Triggering scheduled daily scrape for {now.date()}...")
            try:
                result = run_daily_scraping(dry_run=False, source='all')
                print(f"[DAEMON] Scrape finished: status={result.get('status')}, net_new={result.get('netNewProperties')}")
                last_run_date = now.date()
            except Exception as e:
                print(f"[DAEMON ERROR] Failed scheduled run: {e}")
        
        time.sleep(30)

if __name__ == '__main__':
    main()
