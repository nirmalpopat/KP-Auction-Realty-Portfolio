"""Admin-only user management, property assignment and scraper console (TC-ADM-*, SEC-API-003)."""
from auctions.models import UserProperty
from auctions.tests.helpers import ADMIN_MOBILE, ApiTestCase, bearer, make_properties


class AdminScenarioTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('720001', '720002')

    def setUp(self):
        super().setUp()
        self.admin = bearer(self.admin_token())
        signup = self.signup('9876543210', 'Investor')
        self.user_token = signup['token']
        self.user_id = signup['user']['id']

    def test_tc_adm_008_sec_api_003_non_admins_are_forbidden(self):
        for headers in ({}, bearer(self.user_token)):
            self.get_json('/api/v1/admin/users', expected_status=403, **headers)
            self.get_json(f'/api/v1/admin/users/{self.user_id}', expected_status=403, **headers)
            self.post_json(
                f'/api/v1/admin/users/{self.user_id}/assign-property',
                {'auctionId': '720001'},
                expected_status=403,
                **headers,
            )
        self.assertFalse(UserProperty.objects.exists())

    def test_tc_adm_002_list_users_with_summary(self):
        data = self.get_json('/api/v1/admin/users', **self.admin)
        self.assertEqual(data['summary']['totalUsers'], 2)
        self.assertEqual(data['summary']['totalInvestors'], 1)
        self.assertEqual(data['summary']['totalAdmins'], 1)
        self.assertEqual({u['mobile'] for u in data['users']}, {ADMIN_MOBILE, '9876543210'})

    def test_tc_adm_003_user_detail_and_unknown_user(self):
        data = self.get_json(f'/api/v1/admin/users/{self.user_id}', **self.admin)
        self.assertEqual(data['user']['mobile'], '9876543210')
        self.get_json('/api/v1/admin/users/999999', expected_status=404, **self.admin)

    def test_tc_adm_004_assign_and_unassign_property(self):
        url = f'/api/v1/admin/users/{self.user_id}/assign-property'
        assigned = self.post_json(url, {'auctionId': '720001', 'notes': 'Good fit for budget'}, **self.admin)
        self.assertEqual(assigned['status'], 'ASSIGNED')
        self.assertEqual(assigned['user']['myPropertyIds'], ['720001'])

        mine = self.get_json('/api/v1/user/properties', **bearer(self.user_token))['data']
        self.assertEqual(mine[0]['userRelationship']['relationshipType'], UserProperty.RelationshipType.ASSIGNED)
        self.assertEqual(mine[0]['userRelationship']['notes'], 'Good fit for budget')

        self.assertEqual(self.post_json(url, {'auctionId': '720001', 'action': 'remove'}, **self.admin)['status'], 'REMOVED')
        self.assertFalse(UserProperty.objects.exists())

    def test_assign_rejects_unknown_property_or_user(self):
        self.post_json(f'/api/v1/admin/users/{self.user_id}/assign-property', {'auctionId': '000000'}, expected_status=404, **self.admin)
        self.post_json('/api/v1/admin/users/999999/assign-property', {'auctionId': '720001'}, expected_status=404, **self.admin)

    def test_tc_adm_005_admin_sees_user_activity(self):
        self.post_json('/api/v1/user/activity', {'activityType': 'SEARCH', 'searchQuery': 'Vatva godown'}, **bearer(self.user_token))
        detail = self.get_json(f'/api/v1/admin/users/{self.user_id}', **self.admin)['user']
        self.assertEqual(detail['searchHistory'][0]['query'], 'Vatva godown')
        feed = self.get_json('/api/v1/admin/users', **self.admin)['globalActivityFeed']
        self.assertEqual(feed[0]['userMobile'], '9876543210')

    def test_tc_adm_007_scraper_console_streams_until_done(self):
        resp = self.client.get('/api/scrape/stream')
        self.assertEqual(resp['Content-Type'], 'text/event-stream')
        events = [line for line in b''.join(resp.streaming_content).decode().splitlines() if line.startswith('data: ')]
        self.assertGreater(len(events), 1)
        self.assertIn('"done": true', events[-1])
        self.assertTrue(all('"done": false' in e for e in events[:-1]))
