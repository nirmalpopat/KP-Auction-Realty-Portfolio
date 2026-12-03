from django.test import TestCase

from auctions.image_audit import audit_property_images
from auctions.tests.helpers import make_properties
from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS


class ImageAuditTests(TestCase):
    def test_forbidden_notice_url_is_fail(self):
        prop = make_properties(
            "img-forbidden",
            title="Flat in Paldi, Ahmedabad",
            description="Flat in Paldi, Ahmedabad",
            photos=["https://cdn.example.com/notice/proclamation.pdf"],
            image_url="https://cdn.example.com/notice/proclamation.pdf",
            image_match_type="BANK_SURVEYOR_PHOTO",
            image_accuracy_score=97,
            has_verified_photo=True,
        )[0]
        row = audit_property_images(prop)
        self.assertEqual(row["verdict"], "FAIL")
        self.assertTrue(
            {"forbidden_url_still_stored", "stored_photos_all_vetoed", "claimed_verified_but_fresh_rejects"}
            & set(row["flags"])
        )

    def test_no_photo_with_auto_match_is_warn_recoverable(self):
        sibling = VERIFIED_STREETVIEW_GIS["374670"]
        title = "Flat No. B-204, Aum Orbit, Vinzol, Ahmedabad"
        prop = make_properties(
            "img-orbit-recover",
            title=title,
            description=title,
            latitude=sibling["bldgLat"],
            longitude=sibling["bldgLng"],
            photos=[],
            image_url="",
            image_match_type="NO_PHOTO_VERIFIED_RECORD",
            image_accuracy_score=0,
            has_verified_photo=False,
        )[0]
        row = audit_property_images(prop)
        self.assertEqual(row["verdict"], "WARN")
        self.assertIn("can_recover_building_photo", row["flags"])
        self.assertIn("fresh_would_attach_photos", row["flags"])
        self.assertGreaterEqual(row["fresh_photo_count"], 1)

    def test_clean_bank_cdn_photo_is_ok_or_warn_only_if_stale(self):
        prop = make_properties(
            "img-bank-ok",
            title="Flat No. 101, Paldi, Ahmedabad",
            description="Flat No. 101, Paldi, Ahmedabad",
            photos=[
                "https://cdn.baanknet.com/Production/Application-Documents/Generic-Instance/Property/Images/2025/04/28/239026/333542.jpg"
            ],
            image_url=(
                "https://cdn.baanknet.com/Production/Application-Documents/Generic-Instance/Property/Images/2025/04/28/239026/333542.jpg"
            ),
            image_match_type="BANK_SURVEYOR_PHOTO",
            image_accuracy_score=97,
            has_verified_photo=True,
            latitude=23.01,
            longitude=72.57,
        )[0]
        row = audit_property_images(prop)
        self.assertNotIn("forbidden_url_still_stored", row["flags"])
        self.assertNotIn("stored_photos_all_vetoed", row["flags"])
        self.assertEqual(row["fresh_match_type"], "BANK_SURVEYOR_PHOTO")
        self.assertIn(row["verdict"], ("OK", "WARN"))
