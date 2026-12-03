"""API hardening: SQL injection in search and the CORS image proxy whitelist (SEC-API-004/005, API-06-002)."""
from auctions.models import Property
from auctions.tests.helpers import ApiTestCase, make_properties


class SearchInjectionSecurityTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('750001', '750002')

    def test_sec_api_005_sql_injection_in_search_is_inert(self):
        before = Property.objects.count()
        for payload in ("' OR '1'='1", "750001'; DROP TABLE auctions_property;--"):
            data = self.get_json('/api/v1/properties/', data={'q': payload})
            self.assertTrue(data['success'])
            self.assertEqual(data['total'], 0)
        self.assertEqual(Property.objects.count(), before)
        self.assertEqual(self.get_json('/api/v1/properties/')['total'], before)


class ImageProxySecurityTests(ApiTestCase):

    def test_api_06_002_sec_api_004_non_whitelisted_urls_are_rejected_without_fetching(self):
        for url in (
            '',
            'https://evil.com/image.jpg',
            'http://cdn.baanknet.com/image.jpg',
            'https://cdn.baanknet.com.evil.com/image.jpg',
            'file:///etc/passwd',
        ):
            data = self.get_json('/api/v1/proxy-image', expected_status=400, data={'url': url})
            self.assertIn('whitelisted', data['error'])
