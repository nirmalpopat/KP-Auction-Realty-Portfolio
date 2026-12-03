"""Per-user shortlist / 'My Properties' (TC-MYP-*, TC-AUTH-010, API-04-001/002)."""
from auctions.models import UserProperty
from auctions.tests.helpers import ApiTestCase, bearer, make_properties


class MyPropertiesScenarioTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('700001', '700002', '700003')

    def setUp(self):
        super().setUp()
        self.auth = bearer(self.signup('9876543210', 'Investor')['token'])

    def toggle(self, payload, **kwargs):
        return self.post_json('/api/v1/user/properties/toggle', payload, **{**self.auth, **kwargs})

    def test_tc_myp_003_guest_cannot_shortlist_or_view_portfolio(self):
        self.post_json('/api/v1/user/properties/toggle', {'auctionId': '700001'}, expected_status=401)
        self.get_json('/api/v1/user/properties', expected_status=401)
        self.assertFalse(UserProperty.objects.exists())

    def test_api_04_002_tc_myp_001_005_toggle_adds_then_removes(self):
        added = self.toggle({'auctionId': '700001'})
        self.assertEqual(added['status'], 'ADDED')
        self.assertEqual(added['myPropertyIds'], ['700001'])

        removed = self.toggle({'auctionId': '700001'})
        self.assertEqual(removed['status'], 'REMOVED')
        self.assertEqual(removed['myPropertyIds'], [])

    def test_api_04_002_toggle_accepts_property_id(self):
        self.assertEqual(self.toggle({'propertyId': 'eauc_700002'})['myPropertyIds'], ['700002'])

    def test_explicit_add_is_idempotent_and_updates_relationship(self):
        self.toggle({'auctionId': '700001', 'action': 'add'})
        again = self.toggle({'auctionId': '700001', 'action': 'add', 'relationshipType': 'enquired', 'notes': 'Call AO'})
        self.assertEqual(again['status'], 'UPDATED')
        link = UserProperty.objects.get(property__auction_id='700001')
        self.assertEqual(link.relationship_type, UserProperty.RelationshipType.ENQUIRED)
        self.assertEqual(link.notes, 'Call AO')

    def test_unknown_relationship_type_falls_back_to_shortlisted(self):
        self.toggle({'auctionId': '700001', 'relationshipType': 'NOT_A_TYPE'})
        self.assertEqual(UserProperty.objects.get().relationship_type, UserProperty.RelationshipType.SHORTLISTED)

    def test_toggle_unknown_property_returns_404(self):
        self.toggle({'auctionId': '000000'}, expected_status=404)

    def test_tc_myp_004_006_api_04_001_count_matches_after_mixed_actions(self):
        for aid in ('700001', '700002', '700003'):
            self.toggle({'auctionId': aid})
        self.toggle({'auctionId': '700002'})

        data = self.get_json('/api/v1/user/properties', **self.auth)
        self.assertEqual(data['count'], 2)
        self.assertEqual({p['auctionId'] for p in data['data']}, {'700001', '700003'})
        self.assertEqual(data['user']['propertiesCount'], 2)
        for p in data['data']:
            self.assertEqual(p['userRelationship']['relationshipType'], UserProperty.RelationshipType.SHORTLISTED)

    def test_shortlists_are_isolated_per_user(self):
        self.toggle({'auctionId': '700001'})
        other = bearer(self.signup('9123456780', 'Other')['token'])
        self.assertEqual(self.get_json('/api/v1/user/properties', **other)['count'], 0)

    def test_tc_auth_010_profile_lists_my_properties_and_wishlist_actions(self):
        self.toggle({'auctionId': '700001'})
        user = self.get_json('/api/v1/auth/me', **self.auth)['user']
        self.assertEqual([p['auctionId'] for p in user['userProperties']], ['700001'])
        self.assertTrue(any('Wishlist Added' in h['filterSummary'] for h in user['searchHistory']))
