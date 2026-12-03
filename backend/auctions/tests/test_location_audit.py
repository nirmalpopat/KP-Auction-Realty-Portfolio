from django.test import TestCase

from auctions.location_audit import audit_property_coordinates, property_has_no_photos
from auctions.tests.helpers import make_properties
from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS


class LocationAuditTests(TestCase):
    def test_fallback_city_centre_is_fail(self):
        prop = make_properties(
            "audit-fallback",
            title="Flat in Ahmedabad",
            description="Flat in Ahmedabad",
            latitude=23.0225,
            longitude=72.5714,
            photos=[],
            image_url="",
            image_match_type="NO_PHOTO_VERIFIED_RECORD",
        )[0]
        prop.ai_due_diligence = {"deepIntelligence": {"locationSource": "APPROXIMATE"}}
        self.assertTrue(property_has_no_photos(prop))
        row = audit_property_coordinates(prop)
        self.assertEqual(row["verdict"], "FAIL")
        self.assertIn("fallback_city_centre", row["flags"])

    def test_aum_orbit_bad_portal_pin_is_fail_against_registry(self):
        sibling = VERIFIED_STREETVIEW_GIS["374670"]
        title = "Flat No. 103, Built By Archi Infracon Pvt. Ltd, Dascroi, Ahmedabad"
        description = (
            "Flat No. 103, G-Block, AUM OM Orbit, Survey No. 282, T.P. Scheme No. 127, "
            "F.P. No. 86, Mouje Vinzol, Taluka Dascroi, Ahmedabad"
        )
        prop = make_properties(
            "audit-orbit",
            title=title,
            description=description,
            latitude=22.950125,
            longitude=72.64459,
            photos=[],
            image_url="",
            image_match_type="NO_PHOTO_VERIFIED_RECORD",
        )[0]
        prop.ai_due_diligence = {
            "deepIntelligence": {
                "locationSource": "PORTAL_PIN",
                "sourcedLocation": {
                    "lat": 22.950125,
                    "lng": 72.64459,
                    "source": "banksauctions.com",
                },
            }
        }
        row = audit_property_coordinates(prop)
        self.assertEqual(row["verdict"], "FAIL")
        self.assertIn("registry_building_mismatch", row["flags"])
        self.assertIn("can_recover_building_photo", row["flags"])
        self.assertGreater(row["dist_to_building_m"], 500)
        self.assertAlmostEqual(row["building_lat"], float(sibling["bldgLat"]), places=5)

    def test_matching_registry_pin_without_photos_is_warn_recoverable(self):
        sibling = VERIFIED_STREETVIEW_GIS["374670"]
        title = "Flat No. B-204, Aum Orbit, Vinzol, Ahmedabad"
        prop = make_properties(
            "audit-orbit-ok-pin",
            title=title,
            description=title,
            latitude=sibling["bldgLat"],
            longitude=sibling["bldgLng"],
            photos=[],
            image_url="",
            image_match_type="NO_PHOTO_VERIFIED_RECORD",
        )[0]
        prop.ai_due_diligence = {
            "deepIntelligence": {
                "locationSource": "AUTO_MATCHED_BUILDING",
                "sourcedLocation": {
                    "lat": sibling["bldgLat"],
                    "lng": sibling["bldgLng"],
                    "source": "curated_building_registry",
                },
            }
        }
        row = audit_property_coordinates(prop)
        self.assertEqual(row["verdict"], "WARN")
        self.assertIn("can_recover_building_photo", row["flags"])
        self.assertNotIn("registry_building_mismatch", row["flags"])
