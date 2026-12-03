"""
Stored and reflected XSS through every path that puts user- or portal-supplied text on the page
(SEC-XSS-*): chat replies, listing data from scrapers, profile names, telemetry and admin notes.
"""
from auctions.models import Property, UserActivityLog, UserProfile
from auctions.tests.helpers import ApiTestCase, bearer, make_properties
from auctions.text_safety import clean_user_text, neutralize_markup

PAYLOADS = (
    '<script>alert(1)</script>',
    '<img src=x onerror=alert(document.cookie)>',
    '<svg/onload=alert(1)>',
    '<iframe src="javascript:alert(1)"></iframe>',
    '"><script>alert(1)</script>',
    '" onmouseover="alert(1)',
    '<a href="javascript:alert(1)">click</a>',
    '<ScRiPt>alert(1)</sCrIpT>',
    '<body onload=alert(1)>',
    '<<script>script>alert(1)<</script>/script>',
)


def strings_in(value):
    """Every string inside a JSON-like value."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings_in(v)
    elif isinstance(value, (list, tuple)):
        for v in value:
            yield from strings_in(v)


class TextSafetyUnitTests(ApiTestCase):

    def test_neutralize_markup_replaces_markup_characters_everywhere(self):
        value = {
            'title': '<b>"x"</b>',
            'list': ['<i>', ('<u>',)],
            'nested': {'deep': ['a > b <c>']},
            'number': 5, 'none': None, 'flag': True,
        }
        out = neutralize_markup(value)
        self.assertEqual(out['title'], '‹b›”x”‹/b›')
        self.assertEqual(out['list'], ['‹i›', ('‹u›',)])
        self.assertEqual(out['nested']['deep'], ['a › b ‹c›'])
        self.assertEqual((out['number'], out['none'], out['flag']), (5, None, True))
        for s in strings_in(out):
            self.assertFalse(set(s) & set('<>"'), s)

    def test_neutralize_markup_can_keep_markdown_quote_blocks(self):
        self.assertEqual(neutralize_markup('> ⚠️ <b>note</b>', keep_gt=True), '> ⚠️ ‹b>note‹/b>')

    def test_neutralize_markup_leaves_ordinary_text_alone(self):
        for text in ('Flat No 101, Block H-1, Ashray-9, Wadaj', '₹39,84,000 & EMD ₹3,98,400', "Owner's flat"):
            self.assertEqual(neutralize_markup(text), text)

    def test_clean_user_text_strips_tags_and_markup_characters(self):
        cases = {
            '<script>alert(1)</script>Riya': 'alert(1) Riya',
            '<img src=x onerror=alert(1)>Shah': 'Shah',
            'Riya "the" `admin`': 'Riya the admin',
            '  Riya \n\t Shah  ': 'Riya Shah',
            '<b>unclosed': 'unclosed',
            None: '',
            12345: '12345',
        }
        for raw, expected in cases.items():
            with self.subTest(raw=raw):
                self.assertEqual(clean_user_text(raw), expected)
        self.assertEqual(len(clean_user_text('x' * 500)), 120)
        self.assertEqual(len(clean_user_text('x' * 500, max_len=10)), 10)


class ChatXssApiTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('750001')

    def test_sec_xss_001_no_payload_survives_in_any_chat_field(self):
        for payload in PAYLOADS:
            with self.subTest(payload=payload):
                data = self.chat(payload)
                for s in strings_in(data):
                    self.assertNotIn('<', s, f'chat field kept a tag for {payload!r}')
                    self.assertNotIn('"', s, f'chat field kept a raw quote for {payload!r}')

    def test_sec_xss_002_payload_inside_a_normal_question_is_neutralised(self):
        data = self.chat('Show flats in Paldi <img src=x onerror=alert(1)> under 30 lakh')
        self.assertTrue(all('<' not in s for s in strings_in(data)))

    def test_sec_xss_003_markdown_quote_blocks_survive(self):
        data = self.chat('how much money needed on day 1 for 30 lakh property')
        self.assertIn('₹7,50,000', data['reply'])
        self.assertNotIn('<', data['reply'])

    def test_sec_xss_004_chat_history_payload_is_not_reflected(self):
        history = [{'role': 'user', 'text': '<script>alert(1)</script>'}, {'role': 'assistant', 'text': 'ok'}]
        data = self.chat('<svg/onload=alert(1)> flats in Paldi', history=history)
        self.assertTrue(all('<' not in s for s in strings_in(data)))


class ListingDataXssApiTests(ApiTestCase):
    """Portal-scraped listing text with markup must not reach the page as HTML."""

    @classmethod
    def setUpTestData(cls):
        make_properties(
            '760001',
            title='<script>alert(1)</script> Flat No. 5, Paldi, Ahmedabad',
            description='Flat No. 5 "Shree" Apartment <img src=x onerror=alert(document.cookie)>, Paldi',
            borrower='"><svg/onload=alert(1)>',
            bank='Bank of Baroda <iframe src=javascript:alert(1)>',
            branch='Paldi" onmouseover="alert(1)',
            contact_details='<a href="javascript:alert(1)">call</a> 9825000000',
            photos=['https://cdn.baanknet.com/x.jpg" onerror="alert(1)'],
        )
        make_properties('760002', title='Flat No. 7, Shree Apartment, Paldi, Ahmedabad')

    def assert_no_markup(self, payload, where):
        for s in strings_in(payload):
            self.assertNotIn('<', s, f'{where}: {s[:80]!r}')
            self.assertNotIn('"', s, f'{where}: {s[:80]!r}')

    def test_sec_xss_010_property_detail(self):
        data = self.get_json('/api/v1/properties/760001')['data']
        self.assert_no_markup(data, 'detail')
        self.assertIn('Flat No. 5', data['title'])

    def test_sec_xss_011_catalog_list_and_search(self):
        for path in ('/api/v1/properties/?page=1&limit=50', '/api/v1/properties/?q=Paldi', '/api/properties?ready_only=true'):
            with self.subTest(path=path):
                self.assert_no_markup(self.get_json(path), path)

    def test_sec_xss_012_chat_cards_built_from_listing_data(self):
        data = self.chat('Show me flats in Paldi')
        self.assertTrue(all('<' not in s for s in strings_in(data)))

    def test_sec_xss_013_clean_listing_is_unchanged(self):
        data = self.get_json('/api/v1/properties/760002')['data']
        self.assertEqual(data['title'], 'Flat No. 7, Shree Apartment, Paldi, Ahmedabad')

    def test_sec_xss_014_stored_data_is_not_rewritten(self):
        # Neutralising happens on the way out, so the original source text stays available to the scrapers.
        self.get_json('/api/v1/properties/760001')
        self.assertTrue(Property.objects.get(auction_id='760001').title.startswith('<script>'))


class ProfileAndTelemetryXssApiTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('770001')

    def setUp(self):
        super().setUp()
        self.admin = bearer(self.admin_token())

    def test_sec_xss_020_signup_names_are_stored_without_markup(self):
        signup = self.signup('9876500001', '<script>alert(1)</script>Riya',
                             lastName='<img src=x onerror=alert(1)>Shah', email='riya@x.com"><svg onload=1>')
        user = UserProfile.objects.get(mobile='9876500001')
        self.assertEqual((user.first_name, user.last_name), ('alert(1) Riya', 'Shah'))
        self.assertNotIn('<', user.email)
        for payload in (signup, self.get_json('/api/v1/admin/users', **self.admin)):
            self.assertTrue(all('<' not in s for s in strings_in(payload)))

    def test_sec_xss_021_profile_update_is_cleaned(self):
        token = self.signup('9876500002', 'Riya')['token']
        data = self.put_json('/api/v1/auth/me', {'firstName': '"><script>x</script>', 'lastName': '<b>S</b>'}, **bearer(token))
        self.assertEqual(data['user']['firstName'], 'x')
        self.assertEqual(data['user']['lastName'], 'S')

    def test_sec_xss_022_blank_after_cleaning_is_rejected_at_signup(self):
        data = self.post_json('/api/v1/auth/signup', {'mobile': '9876500003', 'firstName': '<script></script>'},
                              expected_status=400)
        self.assertFalse(data['success'])

    def test_sec_xss_023_telemetry_shown_to_admins_is_stored_clean(self):
        token = self.signup('9876500004', 'Riya')['token']
        self.post_json('/api/v1/user/activity', {
            'activityType': 'SEARCH', 'searchQuery': '<script>alert(1)</script>flats',
            'filterSummary': '<img src=x onerror=1>Paldi', 'actionLabel': '"><svg>',
            'metadata': {'q': '<b>x</b>', 'nested': ['<i>y</i>']},
        }, **bearer(token))
        log = UserActivityLog.objects.get(user__mobile='9876500004')
        for value in (log.search_query, log.filter_summary, log.action_label, *strings_in(log.metadata)):
            self.assertNotIn('<', value)
        user_id = UserProfile.objects.get(mobile='9876500004').id
        detail = self.get_json(f'/api/v1/admin/users/{user_id}', **self.admin)
        self.assertTrue(all('<' not in s for s in strings_in(detail)))

    def test_sec_xss_024_portfolio_notes_are_neutralised(self):
        signup = self.signup('9876500005', 'Riya')
        self.post_json('/api/v1/user/properties/toggle',
                       {'auctionId': '770001', 'notes': '<script>alert(1)</script>call bank'}, **bearer(signup['token']))
        self.post_json(f"/api/v1/admin/users/{signup['user']['id']}/assign-property",
                       {'auctionId': '770001', 'notes': '<img src=x onerror=1> follow up'}, **self.admin)
        mine = self.get_json('/api/v1/user/properties', **bearer(signup['token']))
        self.assertTrue(all('<' not in s for s in strings_in(mine)))
