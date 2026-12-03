"""AI Chat Advisor over HTTP (API-05-*, SEC-API-006). NLU edge cases live in tests/test_ai_advisor.py."""
from auctions.tests.helpers import ApiTestCase, load_catalog, rupees


class AIChatApiScenarioTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        load_catalog()

    def test_api_05_001_chat_search_respects_all_constraints(self):
        data = self.chat('Show me physical residential under 35 lakhs in Ahmedabad')
        self.assertFalse(data['isRelaxed'])
        self.assertGreater(len(data['matchedProperties']), 0)
        for p in data['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())
            self.assertEqual(p['assetCategory'], 'Residential')
            self.assertLessEqual(rupees(p['reservePrice']), 3500000)

    def test_api_05_002_chat_accepts_query_key_for_comparison(self):
        data = self.post_json('/api/v1/chat', {'query': 'Compare #891198 and #903008'})
        self.assertIn('Side-by-Side Auction Comparison: #891198 vs. #903008', data['reply'])
        self.assertEqual(len(data['matchedProperties']), 2)

    def test_api_05_003_legacy_chat_endpoint(self):
        legacy = self.post_json('/api/chat', {'message': 'BoB properties'})
        current = self.chat('BoB properties')
        self.assertEqual(legacy['matchedCount'], current['matchedCount'])

    def test_aic_edge_007_gibberish_is_handled_without_cards(self):
        data = self.chat('asdfghjkl qwertyuiop')
        self.assertEqual(len(data['matchedProperties']), 0)
        self.assertIn('Ahmedabad', data['reply'])

    def test_sec_api_006_chat_reply_does_not_echo_raw_html(self):
        data = self.chat('<script>alert(1)</script>')
        self.assertEqual(len(data['matchedProperties']), 0)
        self.assertNotIn('<script>', data['reply'])
