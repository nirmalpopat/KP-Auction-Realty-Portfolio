"""
Daily scraping job tests.

- test_sources_offline.py / test_job_orchestration.py: deterministic, run in every CI build against
  recorded-shape portal payloads (tests/scraper_fixtures.py).
- test_live_one_property_per_source.py: opt-in (LIVE_SCRAPER_TESTS=1); scrapes one real property from each
  live portal into the test database and verifies it end to end.
"""
import contextlib
import io

from auctions.daily_scraper import run_daily_scraping


def run_job(**kwargs):
    """Runs the scraping job with its console banner suppressed."""
    with contextlib.redirect_stdout(io.StringIO()):
        return run_daily_scraping(**kwargs)
