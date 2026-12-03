"""J-01: Complete property discovery as a guest user."""
from auctions.tests.helpers import ApiTestCase, load_catalog, ready_queryset, rupees


class GuestDiscoveryJourneyTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        load_catalog()

    def test_j_01_guest_discovers_and_researches_a_property(self):
        # J-01-01: land on the platform; health and facets agree on catalog size.
        ready_total = ready_queryset().count()
        self.assertEqual(self.get_json('/api/v1/health')['totalProperties'], ready_total)
        self.assertEqual(self.get_json('/api/v1/meta')['totalCount'], ready_total)

        # J-01-03: browse the first page of cards.
        self.assertEqual(self.get_json('/api/v1/properties/')['total'], ready_total)

        # J-01-05 / J-01-06 / J-01-07: refine by budget and possession, then sort by price.
        query = 'possession=physical&minPrice=2000000&maxPrice=5000000&sort=price_asc'
        results = self.get_json(f'/api/v1/properties/?{query}')
        self.assertGreater(results['total'], 0)
        self.assertLess(results['total'], ready_total)
        prices = [rupees(c['reservePrice']) for c in results['data']]
        self.assertEqual(prices, sorted(prices))
        for card in results['data']:
            self.assertIn('physical', card['possessionType'].lower())
            self.assertTrue(2000000 <= rupees(card['reservePrice']) <= 5000000)

        # J-01-08 / J-01-09 / J-01-10: open the cheapest match and review the full dossier.
        first = results['data'][0]
        detail = self.get_json(f"/api/v1/properties/{first['auctionId']}")['data']
        self.assertEqual(detail['auctionId'], first['auctionId'])
        self.assertEqual(rupees(detail['reservePrice']), rupees(first['reservePrice']))
        self.assertTrue(detail['bank'])
        self.assertTrue(detail['auctionDate'])
        self.assertIsNotNone(detail['latitude'])
        self.assertIsNotNone(detail['longitude'])
        self.assertIn('aiDueDiligence', detail)

        # J-01-11: legal documents - the tender kit is available even to guests.
        kit = self.client.get(f"/api/v1/properties/{first['auctionId']}/tender-kit")
        self.assertEqual(kit.status_code, 200)
        self.assertEqual(kit['Content-Type'], 'application/pdf')

        # J-01-12: returning to the results yields the same ordered list.
        again = self.get_json(f'/api/v1/properties/?{query}')
        self.assertEqual([c['auctionId'] for c in again['data']], [c['auctionId'] for c in results['data']])

        # A guest trying to bookmark is asked to log in (TC-MYP-003).
        self.post_json('/api/v1/user/properties/toggle', {'auctionId': first['auctionId']}, expected_status=401)
