import re
from django.test import TestCase
from rest_framework.test import APIClient

from auctions.models import Property
from auctions.views import clear_catalog_cache
from auctions.text_safety import (
    VENDOR_DOMAINS,
    VENDOR_PATTERN,
    scrub_vendor_text,
    sanitize_vendor_mentions,
)
from auctions.serializers import PropertySerializer, PropertyCatalogSerializer


class VendorSafetyScrubbingTestCase(TestCase):
    """
    Ensures no third-party vendor or scraper portal names (e.g. hecta, eauctionsindia,
    banksauctions, etc.) ever appear in user-facing UI data, serializers, or API endpoints.
    """

    FORBIDDEN_VENDORS = [
        'hecta',
        'eauctionsindia',
        'banksauctions',
        'bankeauctions',
        'bankauctiondeals',
        'foreclosureindia',
        'auctiontiger',
        'c1india',
        'matexnet',
        'findauction',
        'baanknet',
        'bidbazaar',
        'xpertauction',
    ]

    def setUp(self):
        clear_catalog_cache()
        self.client = APIClient()
        self.property = Property.objects.create(
            auction_id='TEST_VEND_162304',
            title='Residential Flat in Akshar Arcade, Dholka, Ahmedabad (Bank of India)',
            description='Bank of India auction listed on hecta.co (#162304) with reserve price ₹25 Lakh.',
            reserve_price='2500000',
            emd_amount='250000',
            bank='Bank of India',
            branch='Dholka Branch',
            service_provider='Hecta / SARFAESI Portal',
            source='hecta',
            is_website_ready=True,
            city='Ahmedabad',
            sub_district='Dholka',
            photos=[
                'https://hecta.blob.core.windows.net/hecta-website/property/162304/flat_front.jpg',
                'https://images.unsplash.com/photo-1560518883-ce09059eeffa',
            ],
            ai_due_diligence={
                'investmentScore': '7.0',
                'verdict': 'Clear statutory foreclosure asset, as listed on hecta.co.',
                'advantages': [
                    'Bank of India auction listed on hecta.co (#162304).',
                    'Reserve price is 20% below market value as listed on banksauctions.com.',
                ],
                'disadvantages': [
                    'Sale notice and contact are not public on hecta.co; verify with the bank before bidding.',
                    'User requires an account on eauctionsindia to bid.',
                ],
            },
        )

    def tearDown(self):
        clear_catalog_cache()

    def test_scrub_vendor_text_user_reported_case(self):
        raw = 'Bank of India auction listed on hecta.co (#162304).'
        cleaned = scrub_vendor_text(raw)
        self.assertNotIn('hecta', cleaned.lower())
        self.assertIn('162304', cleaned)
        self.assertIn('SARFAESI', cleaned)

    def test_scrub_vendor_text_common_portal_phrases(self):
        cases = [
            'as listed on banksauctions.com',
            'Foreclosure auction listed on eauctionsindia.com (#12345)',
            'are not public on hecta.co; verify with the bank before bidding.',
            'Need an account on baanknet.com to participate',
            'foreclosure listing under SARFAESI',
        ]
        for c in cases:
            cleaned = scrub_vendor_text(c)
            for v in self.FORBIDDEN_VENDORS:
                self.assertFalse(
                    bool(re.search(rf'\b{v}\b', cleaned, re.I)),
                    f"Cleaned string '{cleaned}' must not contain '{v}' for input '{c}'"
                )

    def test_sanitize_vendor_mentions_preserves_photo_urls(self):
        raw_photos = [
            'https://hecta.blob.core.windows.net/hecta-website/property/162304/flat_front.jpg',
        ]
        sanitized = sanitize_vendor_mentions(raw_photos, key='photos')
        self.assertEqual(sanitized, raw_photos, "Photo URLs must remain functional CDN links")

    def test_property_catalog_serializer_has_no_vendor_names_in_ai_due_diligence(self):
        serialized = PropertyCatalogSerializer(self.property).data
        ai = serialized.get('aiDueDiligence', {})
        advs = ai.get('advantages', [])
        disadvs = ai.get('disadvantages', [])
        verdict = ai.get('verdict', '')

        for text in advs + disadvs + [verdict]:
            for v in self.FORBIDDEN_VENDORS:
                self.assertFalse(
                    bool(re.search(rf'\b{v}\b', text, re.I)),
                    f"Catalog text '{text}' contains vendor token '{v}'"
                )

    def test_property_detail_serializer_has_no_vendor_names_in_ai_due_diligence(self):
        serialized = PropertySerializer(self.property).data
        ai = serialized.get('aiDueDiligence', {})
        advs = ai.get('advantages', [])
        disadvs = ai.get('disadvantages', [])
        verdict = ai.get('verdict', '')

        for text in advs + disadvs + [verdict]:
            for v in self.FORBIDDEN_VENDORS:
                self.assertFalse(
                    bool(re.search(rf'\b{v}\b', text, re.I)),
                    f"Detail text '{text}' contains vendor token '{v}'"
                )

    def test_catalog_api_endpoint_has_no_vendor_names_in_ai_due_diligence(self):
        resp = self.client.get('/api/v1/properties/')
        self.assertEqual(resp.status_code, 200)
        items = resp.data.get('data', []) if isinstance(resp.data, dict) else resp.data
        target = next((item for item in items if item.get('auctionId') == 'TEST_VEND_162304'), None)
        self.assertIsNotNone(target)

        ai = target.get('aiDueDiligence', {})
        for adv in ai.get('advantages', []):
            self.assertNotIn('hecta', adv.lower())
            self.assertNotIn('banksauctions', adv.lower())
        for dis in ai.get('disadvantages', []):
            self.assertNotIn('hecta', dis.lower())
            self.assertNotIn('eauctionsindia', dis.lower())

    def test_detail_api_endpoint_has_no_vendor_names(self):
        resp = self.client.get(f'/api/v1/properties/{self.property.auction_id}/')
        self.assertEqual(resp.status_code, 200)
        target = resp.data.get('data') if isinstance(resp.data, dict) else resp.data
        ai = target.get('aiDueDiligence', {})
        for adv in ai.get('advantages', []):
            self.assertNotIn('hecta', adv.lower())
            self.assertNotIn('banksauctions', adv.lower())
        for dis in ai.get('disadvantages', []):
            self.assertNotIn('hecta', dis.lower())
            self.assertNotIn('eauctionsindia', dis.lower())
        self.assertNotIn('hecta', (target.get('serviceProvider') or '').lower())
