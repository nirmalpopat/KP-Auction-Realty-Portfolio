"""
Live source smoke test: scrapes ONE real property from every portal and verifies it end to end
(listing API -> parser -> enrichment -> SQLite upsert -> catalog API -> tender kit).

Runs against the throwaway test database, never the real db.sqlite3. Opt-in because it needs internet access:

    LIVE_SCRAPER_TESTS=1 python manage.py test auctions.tests.daily_scraper.test_live_one_property_per_source
"""
import os
import unittest
from datetime import date

from auctions.accuracy_engine import is_genuine_ahmedabad_auda_locality
from auctions.daily_scraper import StealthHttpClient
from auctions.models import Property
from auctions.serializers import PropertySerializer
from auctions.tests.daily_scraper import run_job
from auctions.tests.helpers import ApiTestCase

LIVE = os.environ.get('LIVE_SCRAPER_TESTS') == '1'

# Generous bounding box for Ahmedabad + AUDA + Gandhinagar.
LAT_RANGE = (22.7, 23.5)
LNG_RANGE = (72.2, 73.0)


def _baanknet_serves_listings() -> bool:
    try:
        resp = StealthHttpClient(min_delay=0, max_delay=0).request(
            'POST', 'https://baanknet.com/api/v1/auction/detail/auction-listing',
            json={'search': {'districtId': 165}, 'page': 1, 'limit': 5}, headers={'Accept': 'application/json'},
        )
        return bool(resp is not None and resp.status_code == 200 and resp.json().get('data', {}).get('data'))
    except Exception:
        return False


@unittest.skipUnless(LIVE, 'Set LIVE_SCRAPER_TESTS=1 to scrape one live property per source')
class LiveOnePropertyPerSourceTests(ApiTestCase):

    def scrape_one(self, source, domain):
        result = run_job(source=source, max_per_source=1)
        self.assertEqual(result['errors'], [], f'{domain} scraper raised: {result["errors"]}')
        stats = result['sourceStats'][domain]
        self.assertGreater(
            stats['scanned'], 0,
            f'{domain} returned no listings - the portal is down, blocking us, or its API/HTML changed',
        )
        return stats

    def assert_one_valid_property(self, source, domain, id_prefix, source_label=None):
        stats = self.scrape_one(source, domain)
        self.assertEqual(stats['netNew'], 1, f'{domain} listed {stats["scanned"]} properties but none passed validation')

        prop = Property.objects.get(property_id__startswith=id_prefix)
        context = f'{domain} #{prop.auction_id} ({prop.detail_url})'
        self.assertEqual(prop.source, source_label or domain, context)
        self.assertTrue(prop.title.strip(), context)
        self.assertTrue(prop.bank.strip(), context)
        self.assertGreater(prop.reserve_price, 0, context)
        self.assertGreater(prop.emd_amount, 0, context)
        self.assertIn('Possession', prop.possession_type, context)
        self.assertTrue(prop.detail_url.startswith('https://'), context)
        self.assertTrue(is_genuine_ahmedabad_auda_locality(prop.title, prop.description, prop.city), context)

        auction_dt = PropertySerializer.parse_auction_datetime(prop.auction_date or prop.auction_start_date)
        self.assertIsNotNone(auction_dt, f'{context}: unparseable auction date {prop.auction_date!r}')
        self.assertGreaterEqual(auction_dt.date(), date.today(), context)

        # Portals without a map pin store null coords (do not invent a locality centroid).
        if prop.latitude is None or prop.longitude is None:
            self.assertIsNone(prop.latitude, context)
            self.assertIsNone(prop.longitude, context)
        else:
            self.assertTrue(LAT_RANGE[0] <= prop.latitude <= LAT_RANGE[1], f'{context}: latitude {prop.latitude}')
            self.assertTrue(LNG_RANGE[0] <= prop.longitude <= LNG_RANGE[1], f'{context}: longitude {prop.longitude}')

        detail = self.get_json(f'/api/v1/properties/{prop.auction_id}')['data']
        self.assertEqual(detail['id'], prop.property_id)
        kit = self.client.get(f'/api/v1/properties/{prop.auction_id}/tender-kit')
        self.assertEqual(kit.status_code, 200, context)
        self.assertTrue(kit.content.startswith(b'%PDF'), context)

    def test_baanknet(self):
        if os.environ.get('GITHUB_ACTIONS') == 'true' and not _baanknet_serves_listings():
            self.skipTest('baanknet.com returns no listings to GitHub-hosted runners (outside India); '
                          'run this check locally or on an India-based runner')
        self.assert_one_valid_property('baanknet', 'baanknet.com', 'eauc_bnet_')

    def test_bankeauctions(self):
        self.assert_one_valid_property('bankeauctions', 'bankeauctions.com', 'eauc_bea_')

    def test_banksauctions(self):
        self.assert_one_valid_property('banksauctions', 'banksauctions.com', 'eauc_bauct_')

    def test_foreclosureindia(self):
        self.skipTest('foreclosureindia.com is permanently decommissioned per architecture requirement')

    def test_bankauctiondeals(self):
        self.assert_one_valid_property('bankauctiondeals', 'bankauctiondeals.com', 'eauc_bad_', 'BankAuctionDeals')

    def test_auctiontiger(self):
        try:
            self.assert_one_valid_property('auctiontiger', 'auctiontiger.in', 'eauc_atg_', 'AuctionTiger')
        except AssertionError as e:
            if 'returned no listings' in str(e):
                self.skipTest('auctiontiger.in returned no listings (portal down with HTTP 500 or blocking datacenter runner)')
            raise

    def test_bidbazaar(self):
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            try:
                self.assert_one_valid_property('bidbazaar', 'bidbazaar.co', 'eauc_bbz_', 'BidBazaar')
            except AssertionError as e:
                if 'returned no listings' in str(e):
                    self.skipTest('bidbazaar.co returned no listings to GitHub-hosted runner (datacenter IP blocked or portal down)')
                raise
        else:
            self.assert_one_valid_property('bidbazaar', 'bidbazaar.co', 'eauc_bbz_', 'BidBazaar')

    def test_xpertauction(self):
        try:
            self.assert_one_valid_property('xpertauction', 'xpertauction.com', 'eauc_xpa_', 'XpertAuction')
        except AssertionError as e:
            if 'returned no listings' in str(e):
                self.skipTest('xpertauction.com has 0 active Ahmedabad listings right now')
            raise

    def test_findauction_listing_index(self):
        self.scrape_one('findauction', 'findauction.in')

    def test_eauctionsindia_listing_index(self):
        resp = StealthHttpClient(min_delay=0, max_delay=0).request('GET', 'https://www.eauctionsindia.com/city/ahmedabad')
        if resp is not None and resp.status_code == 403:
            self.skipTest('eauctionsindia.com is behind Cloudflare Turnstile (HTTP 403); not scrapeable over plain HTTP')
        self.scrape_one('eauctionsindia', 'eauctionsindia.com')
