"""Search history, viewed properties and time-spent telemetry (API-04-003, TC-AUTH-011)."""
from auctions.models import UserActivityLog
from auctions.tests.helpers import ApiTestCase, bearer, make_properties


class ActivityTrackingScenarioTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('710001')

    def setUp(self):
        super().setUp()
        self.auth = bearer(self.signup('9876543210', 'Investor')['token'])

    def track(self, payload, expected_status=200):
        return self.post_json('/api/v1/user/activity', payload, expected_status=expected_status, **self.auth)

    def test_activity_requires_authentication(self):
        self.post_json('/api/v1/user/activity', {'activityType': 'SEARCH'}, expected_status=401)

    def test_consecutive_identical_searches_are_deduplicated(self):
        self.track({'activityType': 'SEARCH', 'searchQuery': 'Paldi flats'})
        self.track({'activityType': 'SEARCH', 'searchQuery': 'paldi FLATS'})
        self.track({'activityType': 'SEARCH', 'searchQuery': 'Nikol shops'})
        queries = list(
            UserActivityLog.objects.filter(activity_type='SEARCH').order_by('created_at').values_list('search_query', flat=True)
        )
        self.assertEqual(queries, ['Paldi flats', 'Nikol shops'])

    def test_property_time_accumulates_onto_latest_view(self):
        self.track({'activityType': 'PROPERTY_VIEW', 'auctionId': '710001'})
        self.track({'activityType': 'PROPERTY_TIME', 'auctionId': '710001', 'durationSeconds': 30})
        data = self.track({'activityType': 'PROPERTY_TIME', 'auctionId': '710001', 'durationSeconds': 15})
        self.assertEqual(data['propertyDurationSeconds'], 45)

        user = self.get_json('/api/v1/auth/me', **self.auth)['user']
        viewed = {v['auctionId']: v for v in user['viewedProperties']}
        self.assertEqual(viewed['710001']['totalDurationSeconds'], 45)
        self.assertEqual(viewed['710001']['viewCount'], 1)
        self.assertEqual(user['totalTimeSpentSeconds'], 45)

    def test_heartbeat_duration_is_clamped_and_not_logged(self):
        data = self.track({'activityType': 'HEARTBEAT', 'durationSeconds': 99999})
        self.assertEqual(data['totalTimeSpentSeconds'], 7200)
        self.assertFalse(UserActivityLog.objects.exists())
        self.assertEqual(self.track({'activityType': 'HEARTBEAT', 'durationSeconds': 'abc'})['totalTimeSpentSeconds'], 7200)

    def test_unknown_activity_type_is_recorded_as_action(self):
        self.track({'activityType': 'SOMETHING_ELSE', 'actionLabel': 'Opened 360 tour', 'auctionId': '710001'})
        self.assertEqual(UserActivityLog.objects.get().activity_type, UserActivityLog.ActivityType.ACTION)
