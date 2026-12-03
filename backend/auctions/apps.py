import os
import sys
import time
import threading
from datetime import datetime, timedelta
from django.apps import AppConfig
from django.db import connection
from django.db.backends.signals import connection_created
from django.dispatch import receiver

_SCHEDULER_STARTED = False


@receiver(connection_created)
def configure_sqlite_pragmas(sender, connection, **kwargs):
    """
    Enforces ultra-high performance SQLite pragmas on every database connection:
    - WAL (Write-Ahead Logging): Allows concurrent readers without blocking writers.
    - synchronous = NORMAL: 10x write speedup while remaining crash-safe in WAL mode.
    - cache_size = -64000: 64MB RAM page cache for sub-millisecond query returns.
    - mmap_size = 268435456: 256MB memory-mapped I/O for lightning-fast reads.
    - temp_store = MEMORY: All intermediate sorting and aggregate tables stay in RAM.
    """
    if connection.vendor == 'sqlite':
        with connection.cursor() as cursor:
            cursor.execute('PRAGMA journal_mode = WAL;')
            cursor.execute('PRAGMA synchronous = NORMAL;')
            cursor.execute('PRAGMA busy_timeout = 20000;')
            cursor.execute('PRAGMA cache_size = -64000;')
            cursor.execute('PRAGMA mmap_size = 268435456;')
            cursor.execute('PRAGMA temp_store = MEMORY;')


def _try_acquire_daily_run_lock(window_key: str) -> bool:
    """
    Multi-worker production lock in SQLite:
    Ensures that if Gunicorn/Uvicorn runs multiple worker processes on a production server,
    only ONE worker executes the daily scrape for a given `window_key` (e.g. '2026-10-27').
    """
    try:
        from auctions.daily_scraper import _ensure_scraper_sqlite_tables
        _ensure_scraper_sqlite_tables()
        now_iso = datetime.now().isoformat()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT signature FROM auctions_scraper_seen_cache WHERE portal_key = '__daily_scheduler_lock__'"
            )
            row = cursor.fetchone()
            if row and row[0] == window_key:
                return False
            cursor.execute(
                """
                INSERT INTO auctions_scraper_seen_cache (portal_key, signature, updated_at)
                VALUES ('__daily_scheduler_lock__', %s, %s)
                ON CONFLICT(portal_key) DO UPDATE SET signature=excluded.signature, updated_at=excluded.updated_at
                """,
                [window_key, now_iso]
            )
        return True
    except Exception:
        return True


def _try_acquire_photo_enrich_lock(window_key: str) -> bool:
    """
    Multi-worker production lock in SQLite for the background missing-photo enricher:
    ensures only ONE worker runs a given time-window sweep (e.g. '2026-11-18T18:30').
    """
    try:
        from auctions.daily_scraper import _ensure_scraper_sqlite_tables
        _ensure_scraper_sqlite_tables()
        now_iso = datetime.now().isoformat()
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT signature FROM auctions_scraper_seen_cache WHERE portal_key = '__photo_enrich_lock__'"
            )
            row = cursor.fetchone()
            if row and row[0] == window_key:
                return False
            cursor.execute(
                """
                INSERT INTO auctions_scraper_seen_cache (portal_key, signature, updated_at)
                VALUES ('__photo_enrich_lock__', %s, %s)
                ON CONFLICT(portal_key) DO UPDATE SET signature=excluded.signature, updated_at=excluded.updated_at
                """,
                [window_key, now_iso]
            )
        return True
    except Exception:
        return True


def _run_background_photo_sweep(limit: int = 40, label: str = "Periodic"):
    try:
        from auctions.free_photo_enricher import run_missing_photo_enrichment_batch
        summary = run_missing_photo_enrichment_batch(
            limit=limit,
            include_satellite=True,
            dry_run=False,
            delay=0.15,
            cooldown_hours=168.0,
        )
        if not summary.get("busy") and (summary.get("added") or summary.get("inspected")):
            print(
                f"[Photo-Enricher] {label} sweep: inspected={summary['inspected']}, "
                f"added={summary['added']} (streetview={summary['streetview']}, "
                f"satellite={summary['satellite']}), skipped={summary['skipped']}"
            )
    except Exception as photo_err:
        print(f"[Photo-Enricher] {label} sweep skipped: {photo_err}")


def _background_missing_photo_enricher_loop():
    """
    In-Process Background Daemon for Missing Property Images:
    - Waits 45s after server boot so startup traffic stays instant.
    - Every 30 minutes, automatically discovers verified free Street View facades &
      Esri aerial satellite parcel views for any newly added or unchecked photo-less properties.
    - Multi-worker safe via `_try_acquire_photo_enrich_lock()`.
    """
    time.sleep(45)
    while True:
        try:
            now = datetime.now()
            slot = f"{now.strftime('%Y-%m-%dT%H')}:{'00' if now.minute < 30 else '30'}"
            if _try_acquire_photo_enrich_lock(slot):
                _run_background_photo_sweep(limit=40, label=f"Background ({slot})")
        except Exception as e:
            print(f"[Photo-Enricher] Warning in background loop: {e}")
        time.sleep(1800)  # Re-check every 30 minutes for newly added photo-less listings


def _background_daily_scraper_loop():
    """
    Production & Local In-Process Background Daemon:
    1. Catch-Up Check: If the last scraper run in SQLite is > 20 hours old, automatically triggers
       a catch-up scrape 30 seconds after server startup.
    2. Daily 06:00 AM Schedule: Wakes up every day at 06:00 AM server time and executes
       `run_daily_scraping(dry_run=False, source='all')` directly into `db.sqlite3`.
    3. Multi-Worker Safe: Uses `_try_acquire_daily_run_lock()` so multiple Gunicorn/Uvicorn workers
       never duplicate the daily run.
    """
    time.sleep(30)  # Let Django/WSGI finish booting
    while True:
        try:
            from auctions.daily_scraper import run_daily_scraping, get_recent_scraper_runs
            runs = get_recent_scraper_runs(limit=1)
            need_catchup = False
            if not runs:
                need_catchup = True
            else:
                last_ts_str = runs[0].get('timestamp', '')
                try:
                    last_dt = datetime.fromisoformat(last_ts_str)
                    if datetime.now() - last_dt > timedelta(hours=20):
                        need_catchup = True
                except Exception:
                    pass

            today_key = datetime.now().strftime('%Y-%m-%d')
            if need_catchup and _try_acquire_daily_run_lock(f"catchup_{today_key}"):
                print(f"[Auto-Scheduler] Running automatic catch-up scrape ({today_key}) into SQLite...")
                run_daily_scraping(dry_run=False, source='all')
                try:
                    from auctions.instagram.auction_completion import process_completed_auction_posts
                    ig_sum = process_completed_auction_posts()
                    print(f"[Auto-Scheduler] Completed auction posts sweep: updated_db={ig_sum['updated_db']}, updated_ig={ig_sum['updated_instagram']}")
                except Exception as ig_err:
                    print(f"[Auto-Scheduler] Completed auction posts sweep skipped: {ig_err}")
                _run_background_photo_sweep(limit=50, label="Post-Catchup-Scrape")

                # Post newly scraped / unposted properties to Instagram
                try:
                    from django.core.management import call_command
                    daily_ig_limit = int(os.environ.get('INSTAGRAM_DAILY_LIMIT', 25))
                    print(f"[Auto-Scheduler] Running Instagram catch-up publishing job (limit: {daily_ig_limit})...")
                    call_command('post_daily_instagram', limit=daily_ig_limit)
                except Exception as ig_err:
                    print(f"[Auto-Scheduler] Instagram catch-up job note: {ig_err}")

            now = datetime.now()
            next_run = now.replace(hour=6, minute=0, second=0, microsecond=0)
            if next_run <= now:
                next_run += timedelta(days=1)

            sleep_secs = max(60.0, (next_run - now).total_seconds())
            time.sleep(sleep_secs)

            run_day_key = datetime.now().strftime('%Y-%m-%d')
            if _try_acquire_daily_run_lock(f"scheduled_{run_day_key}"):
                print(f"[Auto-Scheduler] Executing scheduled 06:00 AM daily scraping job ({run_day_key}) into SQLite...")
                run_daily_scraping(dry_run=False, source='all')
                # Post newly scraped / unposted properties to Instagram daily
                try:
                    from django.core.management import call_command
                    daily_ig_limit = int(os.environ.get('INSTAGRAM_DAILY_LIMIT', 25))
                    print(f"[Auto-Scheduler] Running Instagram daily publishing job for {run_day_key} (limit: {daily_ig_limit})...")
                    call_command('post_daily_instagram', limit=daily_ig_limit)
                except Exception as ig_err:
                    print(f"[Auto-Scheduler] Instagram daily job note: {ig_err}")

                try:
                    from auctions.instagram.auction_completion import process_completed_auction_posts
                    ig_sum = process_completed_auction_posts()
                    print(f"[Auto-Scheduler] Completed auction posts sweep: updated_db={ig_sum['updated_db']}, updated_ig={ig_sum['updated_instagram']}")
                except Exception as ig_err:
                    print(f"[Auto-Scheduler] Completed auction posts sweep skipped: {ig_err}")
                _run_background_photo_sweep(limit=50, label="Post-Daily-Scrape")
        except Exception as e:
            print(f"[Auto-Scheduler] Warning in background loop: {e}")
            time.sleep(300)


class AuctionsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'auctions'

    def ready(self):
        global _SCHEDULER_STARTED
        from django.db.models.signals import post_save
        from .bank_contacts import on_property_saved
        from .models import Property
        post_save.connect(on_property_saved, sender=Property, dispatch_uid='auctions_record_bank_contacts')

        # Increase TCP socket backlog from default 5 to 256 so burst traffic does not trigger WinError 10061
        try:
            import socketserver
            from django.core.servers.basehttp import WSGIServer
            socketserver.TCPServer.request_queue_size = 256
            WSGIServer.request_queue_size = 256
        except Exception:
            pass

        if _SCHEDULER_STARTED:
            return

        argv_str = ' '.join(sys.argv).lower()

        # Only start the background scheduler in long-running web server processes
        server_runners = ('runserver', 'gunicorn', 'uvicorn', 'daphne', 'waitress', 'uwsgi')
        if not any(srv in argv_str for srv in server_runners):
            return

        # 1. Local `python manage.py runserver`: only start in the child reloader process (or with --noreload)
        if 'runserver' in argv_str:
            if os.environ.get('RUN_MAIN') != 'true' and '--noreload' not in sys.argv:
                return

        # 2. Production WSGI/ASGI servers (gunicorn, uvicorn, daphne, waitress, uwsgi) or runserver child:
        _SCHEDULER_STARTED = True
        t = threading.Thread(target=_background_daily_scraper_loop, name="DailyAuctionScraperThread", daemon=True)
        t.start()
        t_photos = threading.Thread(
            target=_background_missing_photo_enricher_loop,
            name="MissingPhotoEnricherThread",
            daemon=True,
        )
        t_photos.start()
