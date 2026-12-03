from django.test import TestCase

from auctions.property_repair import apply_property_repair, plan_property_repair
from auctions.tests.helpers import make_properties
from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS


class PropertyRepairTests(TestCase):
    def test_applies_building_pin_and_photos_for_aum_orbit_alias(self):
        sibling = VERIFIED_STREETVIEW_GIS["374670"]
        title = "Flat No. 103, AUM OM Orbit, Vinzol, Ahmedabad"
        description = (
            "Flat No. 103, G-Block, AUM OM Orbit, Survey No. 282, "
            "T.P. Scheme No. 127, F.P. No. 86, Mouje Vinzol, Ahmedabad"
        )
        prop = make_properties(
            "repair-orbit",
            title=title,
            description=description,
            latitude=22.950125,
            longitude=72.64459,
            photos=[],
            image_url="",
            image_match_type="NO_PHOTO_VERIFIED_RECORD",
            image_accuracy_score=0,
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
        plan = plan_property_repair(prop)
        self.assertIn("apply_building_pin", plan["actions"])
        self.assertIn("refresh_photos", plan["actions"])

        result = apply_property_repair(prop, dry_run=False)
        prop.refresh_from_db()
        self.assertAlmostEqual(float(prop.latitude), float(sibling["bldgLat"]), places=5)
        self.assertAlmostEqual(float(prop.longitude), float(sibling["bldgLng"]), places=5)
        self.assertGreaterEqual(len(prop.photos or []), 1)
        self.assertEqual(prop.image_match_type, "GOOGLE_BUILDING_PHOTO")
        self.assertIn("apply_building_pin", result["applied"])

    def test_clears_fallback_city_centre_without_building_match(self):
        prop = make_properties(
            "repair-fallback",
            title="Shop in Ahmedabad",
            description="Shop in Ahmedabad with no named society",
            latitude=23.0225,
            longitude=72.5714,
            photos=[],
            image_url="",
            image_match_type="NO_PHOTO_VERIFIED_RECORD",
        )[0]
        prop.ai_due_diligence = {"deepIntelligence": {"locationSource": "APPROXIMATE"}}
        plan = plan_property_repair(prop)
        self.assertIn("clear_bogus_pin", plan["actions"])
        apply_property_repair(prop, dry_run=False)
        prop.refresh_from_db()
        self.assertIsNone(prop.latitude)
        self.assertIsNone(prop.longitude)
        di = (prop.ai_due_diligence or {}).get("deepIntelligence") or {}
        self.assertEqual(di.get("locationSource"), "APPROXIMATE")
