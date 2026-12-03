"""J-02: End-to-end investor flow - sign up, AI search, shortlist, cost check, tender kit."""
from auctions.tests.helpers import ApiTestCase, bearer, load_catalog, rupees


class InvestorShortlistToBidJourneyTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        load_catalog()

    def test_j_02_registered_investor_shortlists_and_prepares_to_bid(self):
        # J-02-01: sign up.
        signup = self.signup('9876543210', 'Riya', lastName='Shah', email='riya@test.com', dob='1994-05-10')
        self.assertTrue(signup['isNewUser'])
        auth = bearer(signup['token'])

        # J-02-02 / J-02-03: AI search returns cards that honour every constraint.
        found = self.chat('Show me physical residential under 35 lakhs in Ahmedabad')
        picks = found['matchedProperties'][:3]
        self.assertGreater(len(picks), 0)
        for p in picks:
            self.assertIn('physical', p['possessionType'].lower())
            self.assertLessEqual(rupees(p['reservePrice']), 3500000)

        # J-02-04: shortlist the recommended properties.
        for p in picks:
            state = self.post_json('/api/v1/user/properties/toggle', {'auctionId': p['auctionId']}, **auth)
            self.assertEqual(state['status'], 'ADDED')
        pick_ids = {str(p['auctionId']) for p in picks}
        self.assertEqual(set(state['myPropertyIds']), pick_ids)

        # J-02-05: traditional filters still work while logged in.
        self.assertGreater(self.get_json('/api/v1/properties/?possession=physical', **auth)['total'], 0)

        # J-02-06 / J-02-07: open a shortlisted property and record the view.
        target = picks[0]['auctionId']
        detail = self.get_json(f'/api/v1/properties/{target}', **auth)['data']
        self.assertIn('aiDueDiligence', detail)
        self.post_json('/api/v1/user/activity', {'activityType': 'PROPERTY_VIEW', 'auctionId': target}, **auth)
        self.post_json('/api/v1/user/activity', {'activityType': 'PROPERTY_TIME', 'auctionId': target, 'durationSeconds': 90}, **auth)

        # J-02-09: day-1 cash for a 30 lakh property (10% EMD, 15% top-up, 25% day-1, 75% balance).
        costs = self.chat('how much money needed on day 1 for 30 lakh property')['reply']
        self.assertIn('Custom SARFAESI Payment, Down-Payment & Gujarat Tax Calculator', costs)
        for amount in ('₹3,00,000', '₹4,50,000', '₹7,50,000', '₹22,50,000'):
            self.assertIn(amount, costs)

        # J-02-10: download the tender kit for the chosen property.
        kit = self.client.get(f'/api/v1/properties/{target}/tender-kit', **auth)
        self.assertEqual(kit.status_code, 200)
        self.assertTrue(kit.content.startswith(b'%PDF'))

        # J-02-11: My Properties lists every shortlisted property.
        mine = self.get_json('/api/v1/user/properties', **auth)
        self.assertEqual(mine['count'], len(picks))
        self.assertEqual({str(p['auctionId']) for p in mine['data']}, pick_ids)

        # J-02-12: the profile reflects the activity and time spent.
        profile = self.get_json('/api/v1/auth/me', **auth)['user']
        self.assertEqual(profile['propertiesCount'], len(picks))
        viewed = {v['auctionId']: v for v in profile['viewedProperties']}
        self.assertEqual(viewed[str(target)]['totalDurationSeconds'], 90)

        # TC-AUTH-012 / TC-MYP-007: logging in again restores the same session and shortlist.
        relogin = self.post_json('/api/v1/auth/login', {'mobile': '9876543210'})
        self.assertEqual(relogin['token'], signup['token'])
        self.assertEqual(set(relogin['user']['myPropertyIds']), pick_ids)
