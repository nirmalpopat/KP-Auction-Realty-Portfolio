"""Homepage catalog, search, advanced filters, sorting and legacy catalog (TC-HOME-*, TC-SEARCH-*, TC-FILT-*, API-01/02)."""
import math
import re

from auctions.models import Property
from auctions.tests.helpers import ApiTestCase, load_catalog, ready_queryset, rupees

RESIDENTIAL_TYPE_RE = re.compile(r'flat|apartment|house|bungalow|villa', re.IGNORECASE)


class CatalogSearchAndFilterScenarioTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        load_catalog()
        cls.ready_total = ready_queryset().count()

    def test_api_01_001_health_reports_ready_catalog(self):
        data = self.get_json('/api/v1/health')
        self.assertEqual(data['status'], 'healthy')
        self.assertEqual(data['totalProperties'], self.ready_total)
        self.assertEqual(data['imageReadiness']['gateThreshold'], 85)
        self.assertEqual(
            data['imageReadiness']['pendingHiddenFromWebsite'],
            Property.objects.count() - self.ready_total,
        )

    def test_api_01_002_meta_facets_are_consistent_with_catalog(self):
        data = self.get_json('/api/v1/meta/')
        self.assertTrue(data['success'])
        for key in ('totalCount', 'banks', 'localities', 'categories', 'possessionCounts', 'auctionTimelineCounts'):
            self.assertIn(key, data)
        self.assertEqual(data['totalCount'], self.ready_total)
        self.assertEqual(data['possessionCounts']['physical'] + data['possessionCounts']['symbolic'], self.ready_total)
        self.assertEqual(sum(b['count'] for b in data['banks']), self.ready_total)
        self.assertLessEqual(sum(data['categories'].values()), self.ready_total)

    def test_tc_home_003_api_02_001_catalog_envelope_and_count(self):
        data = self.get_json('/api/v1/properties/')
        for key in ('success', 'page', 'limit', 'total', 'totalPages', 'count', 'data'):
            self.assertIn(key, data)
        self.assertEqual(data['total'], self.ready_total)

    def test_tc_home_004_catalog_card_has_display_fields(self):
        card = self.get_json('/api/v1/properties/')['data'][0]
        for key in ('auctionId', 'reservePrice', 'propertyLocation', 'bank', 'possessionType', 'auctionDate', 'imageUrl'):
            self.assertIn(key, card)
        self.assertTrue(card['reservePrice'].startswith('₹'), 'Reserve price must be INR formatted')

    def test_tc_home_005_default_sort_is_image_accuracy_desc(self):
        scores = [c['imageAccuracyScore'] for c in self.all_catalog_pages()]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_tc_home_006_007_bound_002_pagination_covers_catalog_exactly_once(self):
        page1 = self.get_json('/api/v1/properties/')
        self.assertEqual(page1['limit'], 12)
        self.assertEqual(page1['count'], min(12, self.ready_total))
        self.assertEqual(page1['totalPages'], math.ceil(self.ready_total / 12))

        seen = []
        for page in range(1, page1['totalPages'] + 1):
            seen += [c['auctionId'] for c in self.get_json(f'/api/v1/properties/?page={page}')['data']]
        self.assertEqual(len(seen), self.ready_total)
        self.assertEqual(len(set(seen)), self.ready_total, 'A property appeared on more than one page')

    def test_bound_002_out_of_range_and_malformed_paging_params(self):
        beyond = self.get_json('/api/v1/properties/?page=999')
        self.assertEqual(beyond['count'], 0)
        self.assertEqual(beyond['total'], self.ready_total)

        self.assertEqual(self.get_json('/api/v1/properties/?page=abc')['page'], 1)
        self.assertEqual(self.get_json('/api/v1/properties/?limit=abc')['limit'], 12)
        self.assertEqual(self.get_json('/api/v1/properties/?limit=1000')['limit'], 100)
        self.assertEqual(self.get_json('/api/v1/properties/?limit=0')['limit'], 1)

    def test_tc_search_001_search_by_auction_id(self):
        ids = [c['auctionId'] for c in self.get_json('/api/v1/properties/?q=891198')['data']]
        self.assertIn('891198', ids)

    def test_tc_search_002_api_02_002_search_by_locality(self):
        data = self.get_json('/api/v1/properties/?q=Paldi')
        self.assertGreater(data['total'], 0)
        self.assertIn('891198', [c['auctionId'] for c in self.all_catalog_pages('q=Paldi')])

    def test_tc_search_004_search_by_partial_borrower_name(self):
        borrower = Property.objects.get(auction_id='891198').borrower
        fragment = borrower.split()[0]
        self.assertIn('891198', [c['auctionId'] for c in self.all_catalog_pages(f'q={fragment}')])

    def test_neg_val_005_whitespace_only_search_returns_full_catalog(self):
        self.assertEqual(self.get_json('/api/v1/properties/?q=%20%20%20')['total'], self.ready_total)

    def test_bound_003_very_long_search_query(self):
        data = self.get_json('/api/v1/properties/', data={'q': 'paldi ' * 800})
        self.assertTrue(data['success'])
        self.assertEqual(data['total'], 0)

    def test_tc_search_003_api_02_007_bank_filter(self):
        cards = self.all_catalog_pages('bank=Bank%20of%20Baroda')
        self.assertEqual(len(cards), ready_queryset().filter(bank__icontains='Bank of Baroda').count())
        for c in cards:
            self.assertIn('bank of baroda', c['bank'].lower())

    def test_tc_filt_004_api_02_003_residential_category(self):
        cards = self.all_catalog_pages('category=residential')
        self.assertGreater(len(cards), 0)
        for c in cards:
            self.assertTrue(
                c['assetCategory'].lower() == 'residential' or RESIDENTIAL_TYPE_RE.search(c['propertyType'] or ''),
                f"#{c['auctionId']} ({c['assetCategory']} / {c['propertyType']}) leaked into Residential filter",
            )
        self.assertEqual(self.get_json('/api/v1/properties/?category=all')['total'], self.ready_total)

    def test_tc_filt_005_api_02_004_possession_filters_partition_catalog(self):
        physical = self.all_catalog_pages('possession=physical')
        symbolic = self.all_catalog_pages('possession=symbolic')
        self.assertTrue(all('physical' in c['possessionType'].lower() for c in physical))
        self.assertTrue(all('physical' not in c['possessionType'].lower() for c in symbolic))
        self.assertEqual(len(physical) + len(symbolic), self.ready_total)

    def test_tc_filt_006_api_02_005_price_range(self):
        cards = self.all_catalog_pages('minPrice=2000000&maxPrice=5000000')
        self.assertEqual(
            len(cards),
            ready_queryset().filter(reserve_price__gte=2000000, reserve_price__lte=5000000).count(),
        )
        for c in cards:
            self.assertTrue(2000000 <= rupees(c['reservePrice']) <= 5000000, c['reservePrice'])

    def test_bound_001_price_bounds_are_inclusive(self):
        price = int(Property.objects.get(auction_id='891198').reserve_price)
        ids = [c['auctionId'] for c in self.all_catalog_pages(f'minPrice={price}&maxPrice={price}')]
        self.assertIn('891198', ids)

    def test_neg_val_006_inverted_or_invalid_price_range_is_handled(self):
        self.assertEqual(self.get_json('/api/v1/properties/?minPrice=5000000&maxPrice=2000000')['total'], 0)
        self.assertEqual(self.get_json('/api/v1/properties/?minPrice=abc&maxPrice=xyz')['total'], self.ready_total)

    def test_tc_filt_009_010_011_intelligence_filters(self):
        reauction = self.all_catalog_pages('reauction=true')
        self.assertEqual(len(reauction), ready_queryset().filter(re_auction_count__gt=1).count())
        self.assertTrue(all(c['reAuctionCount'] > 1 for c in reauction))

        loan = self.all_catalog_pages('loanAvailable=true')
        self.assertEqual(len(loan), ready_queryset().filter(is_loan_available=True).count())
        self.assertTrue(all(c['isLoanAvailable'] for c in loan))

        discount = self.all_catalog_pages('minDiscount=20')
        self.assertEqual(len(discount), ready_queryset().filter(discount_pct__gte=20).count())
        self.assertTrue(all(c['discountPct'] >= 20 for c in discount))

    def test_tc_filt_012_combined_filters_use_and_logic(self):
        filters = ['possession=physical', 'category=residential', 'minPrice=2000000', 'maxPrice=5000000']
        combined = {c['auctionId'] for c in self.all_catalog_pages('&'.join(filters))}
        intersection = set.intersection(*({c['auctionId'] for c in self.all_catalog_pages(f)} for f in filters))
        self.assertEqual(combined, intersection)

    def test_j_01_07_price_sorting(self):
        asc = [rupees(c['reservePrice']) for c in self.all_catalog_pages('sort=price_asc')]
        desc = [rupees(c['reservePrice']) for c in self.all_catalog_pages('sort=price_desc')]
        self.assertEqual(asc, sorted(asc))
        self.assertEqual(desc, sorted(desc, reverse=True))

    def test_j_01_08_auction_date_sorting(self):
        from auctions.serializers import PropertySerializer
        from datetime import datetime
        pages = self.all_catalog_pages('sort=date_asc')
        self.assertGreater(len(pages), 0)
        parsed_dates = [PropertySerializer.parse_auction_datetime(c.get('auctionDate')) for c in pages]
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        upcoming = [d for d in parsed_dates if d and d >= today_start]
        self.assertGreater(len(upcoming), 0, "There should be upcoming auctions in test catalog")
        self.assertEqual(upcoming, sorted(upcoming), "Upcoming auction dates must be sorted chronologically ascending")

    def test_api_02_011_legacy_catalog_matches_v1(self):
        data = self.get_json('/api/properties')
        self.assertTrue(data['success'])
        self.assertEqual(data['mode'], 'catalog_summary')
        self.assertEqual(data['count'], self.ready_total)
