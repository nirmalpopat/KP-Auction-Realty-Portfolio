from django.test import TestCase
from rest_framework.test import APIClient

from auctions.models import Property
from auctions.views import clear_catalog_cache
from auctions.text_safety import (
    is_valid_web_url,
    normalize_portal_detail_url,
    normalize_merged_portal_sources,
    scrub_vendor_text,
    sanitize_vendor_mentions,
)
from auctions.serializers import PropertySerializer, PropertyCatalogSerializer


class UrlShieldAndScrapeSourceTestCase(TestCase):
    """
    Verifies that URL shield guarantees RFC 3986 URL integrity across
    serializers, vendor scrubbing, deduplication, and Property APIs.
    """

    def setUp(self):
        clear_catalog_cache()
        self.client = APIClient()

    def tearDown(self):
        clear_catalog_cache()

    def test_is_valid_web_url(self):
        self.assertTrue(is_valid_web_url("https://www.eauctionsindia.com/properties/894823"))
        self.assertTrue(is_valid_web_url("https://hecta.co/property/2bhk-flat"))
        self.assertTrue(is_valid_web_url("https://cdn.eauctionsindia.com/notice.pdf"))

        self.assertFalse(is_valid_web_url("https://www.official bank portal/properties/894823"))
        self.assertFalse(is_valid_web_url("https://www.official%20bank%20portal/properties/894823"))
        self.assertFalse(is_valid_web_url("official bank portal"))
        self.assertFalse(is_valid_web_url(""))
        self.assertFalse(is_valid_web_url(None))

    def test_normalize_portal_detail_url_repairs_corrupted_domains(self):
        corrupted = "https://www.official bank portal/properties/894823"
        repaired = normalize_portal_detail_url(corrupted)
        self.assertEqual(repaired, "https://www.eauctionsindia.com/properties/894823")

        corrupted_cdn = "https://cdn.official bank portal/notice.pdf"
        repaired_cdn = normalize_portal_detail_url(corrupted_cdn)
        self.assertEqual(repaired_cdn, "https://cdn.eauctionsindia.com/notice.pdf")

    def test_scrub_vendor_text_preserves_urls(self):
        raw_url = "https://www.eauctionsindia.com/properties/894823"
        cleaned_url = scrub_vendor_text(raw_url)
        self.assertEqual(cleaned_url, raw_url)

        mixed = "Portal: eauctionsindia.com | Source: https://www.eauctionsindia.com/properties/894823"
        cleaned_mixed = scrub_vendor_text(mixed)
        self.assertIn("https://www.eauctionsindia.com/properties/894823", cleaned_mixed)
        self.assertNotIn("https://www.official bank portal", cleaned_mixed)

    def test_normalize_merged_portal_sources_restores_legitimate_portal_names(self):
        corrupted_sources = [
            {
                "auctionId": "894823",
                "propertyId": "eauc_894823",
                "source": "official bank portal",
                "detailUrl": "https://www.official bank portal/properties/894823",
                "role": "PRIMARY",
            },
            {
                "auctionId": "897170",
                "propertyId": "eauc_897170",
                "source": "official bank portal",
                "detailUrl": "https://www.official bank portal/properties/897170",
                "role": "MERGED_SIBLING",
            },
        ]
        fixed = normalize_merged_portal_sources(corrupted_sources)
        self.assertEqual(len(fixed), 2)
        self.assertEqual(fixed[0]["source"], "eAuctionsIndia")
        self.assertEqual(fixed[0]["detailUrl"], "https://www.eauctionsindia.com/properties/894823")
        self.assertEqual(fixed[1]["source"], "eAuctionsIndia")
        self.assertEqual(fixed[1]["detailUrl"], "https://www.eauctionsindia.com/properties/897170")

    def test_property_serializer_detail_url_is_valid_rfc_url(self):
        prop = Property.objects.create(
            auction_id="894823",
            property_id="eauc_894823",
            title="Shed No A/9, Maninagar, Ahmedabad",
            source="eAuctionsIndia",
            service_provider="drt.auctiontiger.net",
            detail_url="https://www.eauctionsindia.com/properties/894823",
            reserve_price="1017000",
            ai_due_diligence={
                "mergedPortalSources": [
                    {
                        "auctionId": "894823",
                        "propertyId": "eauc_894823",
                        "source": "eAuctionsIndia",
                        "detailUrl": "https://www.eauctionsindia.com/properties/894823",
                        "role": "PRIMARY",
                    }
                ],
                "statutoryNoticePdf": "https://cdn.eauctionsindia.com/notice.pdf",
            },
        )
        data = PropertySerializer(prop).data
        detail_url = data.get("detailUrl")
        self.assertTrue(is_valid_web_url(detail_url))
        self.assertEqual(detail_url, "https://www.eauctionsindia.com/properties/894823")

        ai = data.get("aiDueDiligence") or {}
        sources = ai.get("mergedPortalSources") or []
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source"], "eAuctionsIndia")
        self.assertTrue(is_valid_web_url(sources[0]["detailUrl"]))
        self.assertEqual(sources[0]["detailUrl"], "https://www.eauctionsindia.com/properties/894823")
