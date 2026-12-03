"""
Daily job orchestration: dry runs, seen-ID delta cache, expiry cleanup, per-source limits,
failure isolation between portals, audit history, CLI command and polite HTTP backoff.
"""
import io
from unittest import mock

from django.core.management import call_command
from django.db import connection

from auctions.daily_scraper import StealthHttpClient, get_recent_scraper_runs
from auctions.models import Property
from auctions.tests.daily_scraper import run_job
from auctions.tests.helpers import ApiTestCase, make_properties
from auctions.tests.scraper_fixtures import (
    PAST,
    FakePortals,
    FakeResponse,
    baanknet_handler,
    baanknet_hit,
    bankeauctions_handler,
    bankeauctions_row,
    bankauctiondeals_item,
    banksauctions_handler,
    banksauctions_listing,
    foreclosure_handler,
    foreclosure_row,
    hecta_handler,
    hecta_row,
    link_page_handler,
)

BOPAL = 'Flat No. A-{n}, Shivalik Residency, Bopal, Ahmedabad 380058'


def all_portals(bankeauctions_rows=None):
    return {
        'baanknet': baanknet_handler([baanknet_hit(990001, BOPAL.format(n=101))]),
        'bankeauctions': bankeauctions_handler(
            bankeauctions_rows if bankeauctions_rows is not None
            else [bankeauctions_row(243001, 242001, 'Flat No. B-12, Shanti Residency, Maninagar, Ahmedabad')]
        ),
        'banksauctions': banksauctions_handler([banksauctions_listing(50001, 'Flat in Gota, Ahmedabad', 'Gota, Ahmedabad')]),
        'foreclosureindia': foreclosure_handler([foreclosure_row('FCI-7001', 'Shop in Naroda, Ahmedabad')]),
        'findauction': link_page_handler('/auction/', 2),
        'eauctionsindia': link_page_handler('/properties/', 0, status_code=403),
    }


def seen_cache_rows():
    with connection.cursor() as cursor:
        cursor.execute('SELECT portal_key FROM auctions_scraper_seen_cache')
        return [r[0] for r in cursor.fetchall()]


class DailyScraperJobTests(ApiTestCase):

    def test_full_run_covers_every_portal_and_records_audit(self):
        with FakePortals(**all_portals()):
            result = run_job(source='all')

        self.assertEqual(result['status'], 'SUCCESS')
        self.assertEqual(
            set(result['sourceStats']),
            {'baanknet.com', 'bankeauctions.com', 'banksauctions.com', 'findauction.in',
             'eauctionsindia.com', 'hecta.co', 'bankauctiondeals.com', 'auctiontiger.in', 'bidbazaar.co',
             'xpertauction.com'},
        )
        self.assertEqual(result['netNewProperties'], 3)
        self.assertEqual(
            set(Property.objects.values_list('source', flat=True)),
            {'baanknet.com', 'bankeauctions.com', 'banksauctions.com'},
        )
        latest = get_recent_scraper_runs(limit=1)[0]
        self.assertEqual(latest['runId'], result['runId'])
        self.assertEqual(latest['sourceStats'], result['sourceStats'])
        self.assertEqual(self.get_json('/api/v1/properties/')['total'], 3, 'New properties must be visible in the catalog API')

    def test_one_failing_portal_does_not_stop_the_others(self):
        with FakePortals(**all_portals(bankeauctions_rows=[[]])):
            result = run_job(source='all')

        self.assertEqual(result['status'], 'COMPLETED_WITH_WARNINGS')
        self.assertEqual(len(result['errors']), 1)
        self.assertIn('bankeauctions.com scraper failed', result['errors'][0])
        self.assertNotIn('bankeauctions.com', result['sourceStats'])
        self.assertEqual(result['netNewProperties'], 2)
        self.assertTrue(Property.objects.filter(property_id='eauc_bnet_990001').exists())

    def test_unreachable_portal_shows_up_as_zero_scanned(self):
        with FakePortals():
            result = run_job(source='baanknet')
        self.assertEqual(result['sourceStats']['baanknet.com'], {'scanned': 0, 'netNew': 0, 'enriched': 0})

    def test_dry_run_reports_without_writing_properties_or_seen_cache(self):
        rows = [bankeauctions_row(243001, 242001, 'Flat No. B-12, Shanti Residency, Maninagar, Ahmedabad')]
        with FakePortals(bankeauctions=bankeauctions_handler(rows)):
            result = run_job(source='bankeauctions', dry_run=True)

        self.assertEqual(result['netNewProperties'], 1)
        self.assertTrue(result['dryRun'])
        self.assertFalse(Property.objects.exists())
        self.assertEqual(seen_cache_rows(), [])
        self.assertTrue(get_recent_scraper_runs(limit=1)[0]['dryRun'])

    def test_real_run_after_dry_run_still_fetches_detail_pages(self):
        rows = [bankeauctions_row(243001, 242001, 'Flat No. B-12, Shanti Residency, Maninagar, Ahmedabad')]
        detail_calls = []
        with FakePortals(bankeauctions=bankeauctions_handler(rows, calls=detail_calls)):
            run_job(source='bankeauctions', dry_run=True)
            run_job(source='bankeauctions')

        self.assertEqual(len(detail_calls), 2)
        self.assertEqual(Property.objects.get(property_id='eauc_bea_243001').borrower, 'M/S. Shree Traders')

    def test_unchanged_listing_skips_detail_page_on_next_run(self):
        rows = [bankeauctions_row(243001, 242001, 'Flat No. B-12, Shanti Residency, Maninagar, Ahmedabad')]
        detail_calls = []
        with FakePortals(bankeauctions=bankeauctions_handler(rows, calls=detail_calls)):
            run_job(source='bankeauctions')
            run_job(source='bankeauctions')

        self.assertEqual(len(detail_calls), 1)
        self.assertIn('bankeauctions:243001', seen_cache_rows())

    def test_expired_auctions_are_removed_on_real_run_only(self):
        make_properties('800001', auction_date=PAST.strftime('%d-%m-%Y 11:00 AM'))
        make_properties('800002')
        with FakePortals():
            run_job(source='eauctionsindia', dry_run=True)
            self.assertTrue(Property.objects.filter(auction_id='800001').exists())
            result = run_job(source='eauctionsindia')
        self.assertEqual(list(Property.objects.values_list('auction_id', flat=True)), ['800002'])
        self.assertEqual(result['finalTotal'], 1, 'Reported total must exclude the expired rows just deleted')

    def test_limit_ingests_one_property_per_source(self):
        hits = [baanknet_hit(990000 + n, BOPAL.format(n=n)) for n in range(1, 4)]
        with FakePortals(baanknet=baanknet_handler(hits)):
            result = run_job(source='baanknet', max_per_source=1)

        self.assertEqual(result['maxPerSource'], 1)
        self.assertEqual(result['sourceStats']['baanknet.com']['netNew'], 1)
        self.assertEqual(Property.objects.count(), 1)

    def test_limit_stops_listing_pagination_early(self):
        items = [bankauctiondeals_item(f'BAD-{i}') for i in range(10)]

        def every_page(method, url, kwargs):
            return FakeResponse(payload={'pages': 5, 'items': items})

        with FakePortals(bankauctiondeals=every_page) as portals:
            run_job(source='bankauctiondeals', max_per_source=1)
            limited_pages = len(portals.requests)
            portals.requests.clear()
            run_job(source='bankauctiondeals', dry_run=True)
            unlimited_pages = len(portals.requests)

        self.assertEqual(limited_pages, 1)
        self.assertEqual(unlimited_pages, 5)

    def test_management_command_supports_limit_and_prints_source_stats(self):
        out = io.StringIO()
        with FakePortals(baanknet=baanknet_handler([baanknet_hit(990001, BOPAL.format(n=101))])):
            with mock.patch('sys.stdout', io.StringIO()):
                call_command('run_daily_scraping_job', source='baanknet', limit=1, stdout=out)
        text = out.getvalue()
        self.assertIn('limit=1', text)
        self.assertIn('baanknet.com: scanned=1 netNew=1 enriched=0', text)
        self.assertIn('Successfully completed daily scraper job', text)


class StealthHttpClientTests(ApiTestCase):

    def test_rate_limited_response_is_retried_after_backoff(self):
        client = StealthHttpClient(min_delay=0, max_delay=0)
        responses = [FakeResponse(status_code=429, headers={'Retry-After': '2'}), FakeResponse(payload={'ok': True})]
        with mock.patch('requests.Session.request', side_effect=responses) as http, \
                mock.patch('auctions.daily_scraper.time.sleep') as sleep, \
                mock.patch('sys.stdout', io.StringIO()):
            resp = client.request('GET', 'https://baanknet.com/api')

        self.assertEqual(resp.status_code, 200)
        self.assertEqual(http.call_count, 2)
        backoff = max(call.args[0] for call in sleep.call_args_list)
        self.assertTrue(2 <= backoff <= 30, backoff)

    def test_network_errors_raise_after_three_attempts(self):
        client = StealthHttpClient(min_delay=0, max_delay=0)
        with mock.patch('requests.Session.request', side_effect=ConnectionError('down')) as http, \
                mock.patch('auctions.daily_scraper.time.sleep'):
            with self.assertRaises(ConnectionError):
                client.request('GET', 'https://baanknet.com/api')
        self.assertEqual(http.call_count, 3)

    def test_json_api_hosts_get_a_shorter_but_still_polite_gap(self):
        client = StealthHttpClient(min_delay=1.2, max_delay=2.6)
        with mock.patch('requests.Session.request', return_value=FakeResponse()), \
                mock.patch('auctions.daily_scraper.time.sleep') as sleep, \
                mock.patch('auctions.daily_scraper.time.time', return_value=1000.0):
            client.request('GET', 'https://api.hecta.co/api/a')
            client.request('GET', 'https://api.hecta.co/api/b')
        waits = [call.args[0] for call in sleep.call_args_list]
        self.assertEqual(len(waits), 1)
        self.assertTrue(0.6 <= waits[0] <= 1.2, waits)

    def test_listing_rejected_for_its_own_data_is_not_fetched_again_while_unchanged(self):
        surat = hecta_row(169150, title='Residential Flat in Adajan, Surat', address='Flat 5, Adajan, Surat 395009')
        with FakePortals(hecta=hecta_handler([surat])) as portals:
            run_job(source='hecta')
            first = [u for _, u in portals.requests if u.endswith('/propertyDetailsById')]
            portals.requests.clear()
            run_job(source='hecta')
            second = [u for _, u in portals.requests if u.endswith('/propertyDetailsById')]
        self.assertEqual(len(first), 1)
        self.assertEqual(second, [], 'An unchanged out-of-region listing must not be fetched every day')
        self.assertFalse(Property.objects.exists())

    def test_requests_to_the_same_domain_are_spaced_out(self):
        client = StealthHttpClient(min_delay=1.2, max_delay=2.6)
        with mock.patch('requests.Session.request', return_value=FakeResponse()), \
                mock.patch('auctions.daily_scraper.time.sleep') as sleep, \
                mock.patch('auctions.daily_scraper.time.time', return_value=1000.0):
            client.request('GET', 'https://baanknet.com/a')
            client.request('GET', 'https://baanknet.com/b')
            client.request('GET', 'https://findauction.in/c')
        waits = [call.args[0] for call in sleep.call_args_list]
        self.assertEqual(len(waits), 1, 'Only the second same-domain request should wait')
        self.assertTrue(1.2 <= waits[0] <= 2.6, waits)
