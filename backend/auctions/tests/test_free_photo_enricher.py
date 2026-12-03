from unittest.mock import MagicMock
from django.test import TestCase

from auctions.accuracy_engine import validate_photo_provenance
from auctions.free_photo_enricher import (
    build_free_esri_satellite_photo,
    compute_compass_bearing,
    enrich_single_property_free,
    extract_building_name,
    geocode_building_free,
    has_verified_portal_pin,
    run_missing_photo_enrichment_batch,
)
from auctions.models import Property


class FreePhotoEnricherTests(TestCase):
    def test_extract_building_name_from_hidden_description(self):
        name = extract_building_name(
            "Flat in Ghodasar, Ahmedabad",
            "All that piece and parcel of Flat No. 204 in scheme known as Radhe Residency, Ghodasar, Ahmedabad",
        )
        self.assertEqual(name, "Radhe Residency")

        name2 = extract_building_name("Office No. 401, Gandhi Nagar, Ahmadabad", "Situated at Info City Tower, Gandhinagar")
        self.assertEqual(name2, "Info City Tower")

        # Must prefer explicit building name over legal 'situated at Final Plot No' boilerplate
        name3 = extract_building_name(
            "Office No.331-334, Iscon Arcade, Ahmedabad",
            "Situated at Final Plot No 42, Opp. C.G. Road, Ahmedabad",
        )
        self.assertEqual(name3, "Iscon Arcade")

        name4 = extract_building_name(
            "Flat No 601, Keshav Heights Block / Survey No 284",
            "Situated at No 601 Sixth Floor, Ahmedabad",
        )
        self.assertEqual(name4, "Keshav Heights")

    def test_compute_compass_bearing(self):
        # Due North
        self.assertAlmostEqual(compute_compass_bearing(23.0000, 72.5000, 23.0010, 72.5000), 0.0, delta=0.5)
        # Due East
        self.assertAlmostEqual(compute_compass_bearing(23.0000, 72.5000, 23.0000, 72.5010), 90.0, delta=0.5)

    def test_has_verified_portal_pin_rejects_fallback_and_coarse_coords(self):
        p_coarse = Property(title="Flat in Bopal, Ahmedabad", latitude=23.03, longitude=72.46)
        ok, _, _ = has_verified_portal_pin(p_coarse)
        self.assertFalse(ok)

        p_outside = Property(title="Plot in Manipur", latitude=24.50123, longitude=93.78123)
        ok2, _, _ = has_verified_portal_pin(p_outside)
        self.assertFalse(ok2)

        # Known town centroid (Kalol) must be rejected so we never attach a random town-center Street View
        p_centroid = Property(title="Shop in Kalol, Gandhinagar", latitude=23.242278, longitude=72.499)
        ok3, _, _ = has_verified_portal_pin(p_centroid)
        self.assertFalse(ok3)

    def test_geocode_building_free_rejects_wrong_locality_and_locality_type(self):
        mock_sess = MagicMock()
        # Simulate ArcGIS returning Chandkheda for a Ghodasar listing + a Locality hit
        mock_resp = MagicMock()
        mock_resp.status_code = 200
        mock_resp.json.return_value = {
            "candidates": [
                {
                    "score": 95.0,
                    "address": "Radhe Residency, Chandkheda, Ahmedabad, Gujarat",
                    "location": {"y": 23.11557, "x": 72.56499},
                    "attributes": {"Addr_type": "PointAddress", "PlaceName": "Radhe Residency"},
                },
                {
                    "score": 99.0,
                    "address": "Ghodasar, Ahmedabad, Gujarat",
                    "location": {"y": 22.98100, "x": 72.61500},
                    "attributes": {"Addr_type": "Locality", "PlaceName": "Ghodasar"},
                },
            ]
        }
        mock_sess.get.return_value = mock_resp

        hit = geocode_building_free(
            "Radhe Residency",
            title="Flat in Ghodasar, Ahmedabad",
            description="Radhe Residency, Ghodasar, Ahmedabad",
            session=mock_sess,
        )
        self.assertIsNone(hit)

    def test_accuracy_engine_accepts_verified_free_gis_streetview_and_satellite_only_with_meta(self):
        sv_url = (
            "https://streetviewpixels-pa.googleapis.com/v1/thumbnail"
            "?panoid=TESTPANO123&cb_client=maps_sv.tactile.gps&w=1000&h=750&yaw=45.0&pitch=10&thumbfov=80"
        )
        # Without free_gis_photo metadata -> rejected by VETO_3
        ok_no_meta, code_no_meta, _ = validate_photo_provenance(sv_url, auction_id="99999999", title="Unknown Bldg")
        self.assertFalse(ok_no_meta)
        self.assertIn("VETO_3", code_no_meta)

        # With verified free_gis_photo metadata within 50m & aligned heading -> PASS
        free_meta = {
            "kind": "streetview",
            "panoId": "TESTPANO123",
            "panoLat": 23.0300,
            "panoLng": 72.5600,
            "bldgLat": 23.03015,
            "bldgLng": 72.56015,
            "heading": 45.0,
            "distM": 22.0,
        }
        ok_sv, code_sv, tier_sv = validate_photo_provenance(
            sv_url, auction_id="99999999", title="Unknown Bldg", free_gis_photo=free_meta
        )
        self.assertTrue(ok_sv)
        self.assertEqual(code_sv, "PASS_AUTO_MATCHED_STREETVIEW_ELEVATION")
        self.assertEqual(tier_sv, "AUTO_STREETVIEW_CDN")

        # Satellite URL without meta -> rejected; with meta -> PASS
        sat = build_free_esri_satellite_photo(23.03015, 72.56015, verify_live=False)
        sat_url = sat["urls"][0]
        ok_sat_bad, _, _ = validate_photo_provenance(sat_url, auction_id="99999999")
        self.assertFalse(ok_sat_bad)

        ok_sat, code_sat, tier_sat = validate_photo_provenance(
            sat_url,
            auction_id="99999999",
            free_gis_photo={"kind": "satellite", "bldgLat": 23.03015, "bldgLng": 72.56015},
        )
        self.assertTrue(ok_sat)
        self.assertEqual(code_sat, "PASS_VERIFIED_AERIAL_SATELLITE")
        self.assertEqual(tier_sat, "AUTO_SATELLITE_CDN")

    def test_enrich_single_property_free_attaches_and_persists_streetview(self):
        prop = Property.objects.create(
            property_id="test_free_sv_1",
            auction_id="free_sv_1",
            title="Office In, Sheikhpur Khanpur, Ahmedabad",
            city="Ahmedabad",
            bank="State Bank of India",
            asset_category="Commercial",
            possession_type="Physical Possession",
            reserve_price=5000000,
            latitude=23.03988,
            longitude=72.57063,
        )
        mock_sess = MagicMock()
        sv_post = MagicMock()
        sv_post.status_code = 200
        sv_post.json.return_value = [
            [0],
            [
                [1],
                [2, "FAKEPANOXYZ"],
                None,
                None,
                None,
                [[[None, [[None, None, 23.03985, 72.57048]]]]],
            ],
        ]
        # Match actual SingleImageSearch nesting: data[1][5][0][1][0][2]
        sv_post.json.return_value = [
            [0],
            [
                [1],
                [2, "FAKEPANOXYZ"],
                None,
                None,
                None,
                [[None, [[None, None, 23.03985, 72.57048]]]],
            ],
        ]
        mock_sess.post.return_value = sv_post

        thumb_get = MagicMock()
        thumb_get.status_code = 200
        thumb_get.headers = {"Content-Type": "image/jpeg"}
        thumb_get.content = b"\xff\xd8\xff" + b"0" * 12000
        mock_sess.get.return_value = thumb_get

        res = enrich_single_property_free(prop, include_satellite=True, dry_run=False, session=mock_sess)
        self.assertTrue(res["enriched"])
        self.assertIn("STREETVIEW", res["method"])
        prop.refresh_from_db()
        self.assertTrue(prop.image_url.startswith("https://streetviewpixels-pa.googleapis.com/"))
        self.assertIn(prop.image_match_type, ("GOOGLE_BUILDING_PHOTO", "VERIFIED_SCHEME_PHOTO"))

    def test_batch_runner_marks_skipped_cooldown_and_respects_force(self):
        p = Property.objects.create(
            property_id="test_batch_skip_1",
            auction_id="batch_skip_1",
            title="Flat in Ishanpur, Ahmedabad",
            city="Ahmedabad",
            bank="State Bank of India",
            asset_category="Residential",
            possession_type="Symbolic Possession",
            reserve_price=2500000,
        )
        # First background sweep inspects & marks cooldown on skipped property
        s1 = run_missing_photo_enrichment_batch(limit=10, dry_run=False, delay=0.0, cooldown_hours=168.0)
        self.assertFalse(s1["busy"])
        self.assertEqual(s1["inspected"], 1)
        self.assertEqual(s1["skipped"], 1)

        p.refresh_from_db()
        di = (p.ai_due_diligence or {}).get("deepIntelligence") or {}
        self.assertIn("freeGisPhotoLastCheckedAt", di)

        # Second background sweep within cooldown skips it immediately (0 inspected)
        s2 = run_missing_photo_enrichment_batch(limit=10, dry_run=False, delay=0.0, cooldown_hours=168.0)
        self.assertEqual(s2["inspected"], 0)

        # Passing cooldown_hours=0 (--force) inspects it again
        s3 = run_missing_photo_enrichment_batch(limit=10, dry_run=True, delay=0.0, cooldown_hours=0.0)
        self.assertEqual(s3["inspected"], 1)
