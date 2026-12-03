"""J-04: Admin manages users, assigns a property and runs the scraper console."""
from auctions.models import UserProperty
from auctions.tests.helpers import ADMIN_MOBILE, ApiTestCase, bearer, make_properties


class AdminManagementJourneyTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('760001', '760002')

    def test_j_04_admin_manages_users_and_assigns_property(self):
        investor = self.signup('9876543210', 'Karan')
        investor_auth = bearer(investor['token'])
        self.post_json('/api/v1/user/activity', {'activityType': 'SEARCH', 'searchQuery': 'Paldi flat'}, **investor_auth)

        # J-04-01: admin login.
        admin_login = self.post_json('/api/v1/auth/admin-login', {'mobile': ADMIN_MOBILE, 'password': 'Kp@11111'})
        self.assertTrue(admin_login['user']['isAdmin'])
        admin = bearer(admin_login['token'])

        # J-04-03: the users list includes the investor.
        users = self.get_json('/api/v1/admin/users', **admin)
        listed = {u['mobile']: u for u in users['users']}
        self.assertIn('9876543210', listed)
        self.assertEqual(users['summary']['totalUserProperties'], 0)

        # J-04-04: inspect the investor, including their search history.
        user_id = listed['9876543210']['id']
        detail = self.get_json(f'/api/v1/admin/users/{user_id}', **admin)['user']
        self.assertEqual(detail['searchHistory'][0]['query'], 'Paldi flat')

        # J-04-05: assign a property.
        assigned = self.post_json(
            f'/api/v1/admin/users/{user_id}/assign-property',
            {'auctionId': '760001', 'notes': 'Physical possession in Paldi'},
            **admin,
        )
        self.assertEqual(assigned['status'], 'ASSIGNED')

        # J-04-06: the investor sees the assignment in My Properties after logging in.
        relogin = self.post_json('/api/v1/auth/login', {'mobile': '9876543210'})
        self.assertIn('760001', relogin['user']['myPropertyIds'])
        mine = self.get_json('/api/v1/user/properties', **bearer(relogin['token']))['data']
        self.assertEqual(mine[0]['auctionId'], '760001')
        self.assertEqual(mine[0]['userRelationship']['relationshipType'], UserProperty.RelationshipType.ASSIGNED)
        self.assertEqual(self.get_json('/api/v1/admin/users', **admin)['summary']['totalUserProperties'], 1)

        # J-04-07 .. J-04-09: run the delta crawl console to completion.
        stream = self.client.get('/api/scrape/stream', **admin)
        body = b''.join(stream.streaming_content).decode()
        self.assertIn('Initializing SARFAESI & DRT Delta Crawler', body)
        self.assertIn('"done": true', body)

        # The investor cannot reach the admin console APIs (TC-ADM-008).
        self.get_json('/api/v1/admin/users', expected_status=403, **investor_auth)
