"""Admin 'Automation Results' page API: per-portal scraper health, volumes and run history (TC-ADM-010..014)."""
import json
from datetime import datetime, timedelta

from django.db import connection

from auctions.daily_scraper import _ensure_scraper_sqlite_tables
from auctions.tests.helpers import ApiTestCase, bearer, make_properties

URL = '/api/v1/admin/automation'


def record_run(run_id, hours_ago=1, source='all', dry_run=False, source_stats=None, errors=None, **extra):
    entry = {
        'runId': run_id,
        'timestamp': (datetime.now() - timedelta(hours=hours_ago)).isoformat(),
        'dryRun': dry_run,
        'source': source,
        'scannedCount': sum(s['scanned'] for s in (source_stats or {}).values()),
        'netNewProperties': sum(s['netNew'] for s in (source_stats or {}).values()),
        'enrichedProperties': sum(s['enriched'] for s in (source_stats or {}).values()),
        'durationSeconds': 42.5,
        'sourceStats': source_stats,
        'errors': errors or [],
        'status': 'SUCCESS' if not errors else 'COMPLETED_WITH_WARNINGS',
        **extra,
    }
    _ensure_scraper_sqlite_tables()
    with connection.cursor() as cursor:
        cursor.execute(
            'INSERT INTO auctions_scraper_audit_run (run_id, timestamp, payload_json) VALUES (%s, %s, %s)',
            [run_id, entry['timestamp'], json.dumps(entry)],
        )


def stats(scanned, new=0, enriched=0):
    return {'scanned': scanned, 'netNew': new, 'enriched': enriched}


class AdminAutomationReportTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('810001', '810002', source='baanknet.com')
        make_properties('810003', source='Baanknet (PSB Alliance)')
        make_properties('810004', source='FindAuction.in')
        make_properties('810005', source='Manual Excel Import')

    def setUp(self):
        super().setUp()
        self.admin = bearer(self.admin_token())

    def portal(self, report, key):
        return next(p for p in report['portals'] if p['key'] == key)

    def test_tc_adm_010_only_admins_can_view_automation_results(self):
        self.get_json(URL, expected_status=403)
        user = bearer(self.signup('9876543210', 'Investor')['token'])
        self.get_json(URL, expected_status=403, **user)

    def test_tc_adm_011_catalog_counts_per_portal_include_legacy_labels(self):
        report = self.get_json(URL, **self.admin)
        self.assertEqual(len(report['portals']), 13)
        self.assertEqual(self.portal(report, 'baanknet.com')['catalogCount'], 3)
        self.assertEqual(self.portal(report, 'findauction.in')['catalogCount'], 1)
        self.assertEqual(self.portal(report, 'baanknet.com')['addedLastWindow'], 3)
        self.assertEqual(report['otherSources'], [{'source': 'Manual Excel Import', 'count': 1}])
        self.assertEqual(report['summary']['catalogTotal'], 5)

    def test_tc_adm_015_properties_without_photo_are_reported(self):
        make_properties('820001', source='eAuctionsIndia', has_verified_photo=True, image_match_type='BANK_SURVEYOR_PHOTO')
        make_properties('820002', source='eAuctionsIndia', has_verified_photo=True, image_match_type='VERIFIED_SCHEME_PHOTO')
        make_properties('820003', source='eAuctionsIndia', title='Flat in Nikol, Ahmedabad', detail_url='https://www.eauctionsindia.com/properties/820003')

        report = self.get_json(URL, **self.admin)
        self.assertEqual(self.portal(report, 'eauctionsindia.com')['photoCoverage'],
                         {'unitPhoto': 1, 'buildingPhotoOnly': 1, 'noPhoto': 1})
        # The five setUpTestData fixtures have no photo either.
        self.assertEqual(report['summary']['photoCoverage'], {'unitPhoto': 1, 'buildingPhotoOnly': 1, 'noPhoto': 6})

        missing = {p['auctionId']: p for p in report['propertiesWithoutPhoto']}
        self.assertEqual(set(missing), {'810001', '810002', '810003', '810004', '810005', '820003'})
        self.assertEqual(missing['820003']['portalName'], 'eAuctionsIndia')
        self.assertEqual(missing['820003']['detailUrl'], 'https://www.eauctionsindia.com/properties/820003')
        self.assertEqual(missing['810005']['portalName'], 'Manual Excel Import')
        self.assertFalse(report['propertiesWithoutPhotoTruncated'])

    def test_every_scraper_source_has_a_portal_card(self):
        from django.core.management import load_command_class
        from auctions.automation_report import PORTALS

        parser = load_command_class('auctions', 'run_daily_scraping_job').create_parser('manage.py', 'run_daily_scraping_job')
        choices = next(a.choices for a in parser._actions if a.dest == 'source')
        self.assertEqual({p['source_arg'] for p in PORTALS}, set(choices) - {'all'},
                         'Add new scraper sources to automation_report.PORTALS so they appear on the admin page')

    def test_tc_adm_012_portal_health_reflects_latest_run(self):
        record_run('run_old_all', hours_ago=72)
        record_run('run_a', hours_ago=5, source_stats={
            'baanknet.com': stats(50, 3, 1), 'bankeauctions.com': stats(10, 1),
            'banksauctions.com': stats(0), 'findauction.in': stats(30, 2, 4),
        }, errors=['foreclosureindia.com scraper failed: HTTP 500'])
        record_run('run_b', hours_ago=1, source='baanknet', source_stats={'baanknet.com': stats(0)})

        report = self.get_json(URL, **self.admin)
        health = {p['key']: p['health'] for p in report['portals']}
        self.assertEqual(health, {
            'baanknet.com': 'ZERO_LISTINGS',
            'bankeauctions.com': 'OK',
            'banksauctions.com': 'ZERO_LISTINGS',
            'foreclosureindia.com': 'ERROR',
            'findauction.in': 'OK',
            'eauctionsindia.com': 'UNTRACKED',
            'hecta.co': 'UNTRACKED',
            'bankauctiondeals.com': 'UNTRACKED',
            'auctiontiger.in': 'UNTRACKED',
            'bidbazaar.co': 'UNTRACKED',
            'xpertauction.com': 'UNTRACKED',
            'bidassist.com': 'UNTRACKED',
            'eauctioninfo.com': 'UNTRACKED',
        })

        baanknet = self.portal(report, 'baanknet.com')
        self.assertEqual(baanknet['lastRun']['runId'], 'run_b')
        self.assertIsNotNone(baanknet['lastSuccessfulScrapeAt'])
        self.assertEqual(baanknet['window'], {'runs': 2, 'scanned': 50, 'netNew': 3, 'enriched': 1, 'errors': 0})
        self.assertEqual([h['scanned'] for h in baanknet['history']], [50, 0], 'History must be oldest -> newest')

        self.assertIn('HTTP 500', self.portal(report, 'foreclosureindia.com')['lastRun']['error'])
        self.assertIsNotNone(self.portal(report, 'eauctionsindia.com')['lastIncludedInRunAt'])
        self.assertEqual(report['summary']['portalsHealthy'], 2)

    def test_tc_adm_013_dry_and_old_runs_are_excluded_from_window_totals(self):
        record_run('run_live', hours_ago=2, source='findauction', source_stats={'findauction.in': stats(20, 5, 2)})
        record_run('run_dry', hours_ago=1, source='findauction', dry_run=True, source_stats={'findauction.in': stats(20, 9, 9)})
        record_run('run_stale', hours_ago=24 * 10, source='findauction', source_stats={'findauction.in': stats(20, 7, 7)})

        report = self.get_json(URL, **self.admin)
        fa = self.portal(report, 'findauction.in')
        self.assertTrue(fa['lastRun']['dryRun'])
        self.assertEqual(fa['window'], {'runs': 1, 'scanned': 20, 'netNew': 5, 'enriched': 2, 'errors': 0})
        self.assertEqual(report['summary']['netNewInWindow'], 5)
        self.assertEqual(report['summary']['runsInWindow'], 1)
        self.assertEqual(self.portal(report, 'eauctionsindia.com')['health'], 'NEVER_RUN')

    def test_tc_adm_014_run_history_is_newest_first_and_limited(self):
        for n in range(5):
            record_run(f'run_{n}', hours_ago=10 - n, source='baanknet', source_stats={'baanknet.com': stats(n)},
                       duplicatesMerged=n)
        report = self.get_json(f'{URL}?runs=3', **self.admin)
        self.assertEqual([r['runId'] for r in report['runs']], ['run_4', 'run_3', 'run_2'])
        self.assertEqual(report['runs'][0]['duplicatesMerged'], 4)
        self.assertEqual(report['runs'][0]['sourceStats'], {'baanknet.com': stats(4)})
        self.assertEqual(report['summary']['lastRunAt'], report['runs'][0]['timestamp'])
        self.assertEqual(len(self.get_json(f'{URL}?runs=abc', **self.admin)['runs']), 5)
        self.assertIn('nextScheduledRun', report['schedule'])
