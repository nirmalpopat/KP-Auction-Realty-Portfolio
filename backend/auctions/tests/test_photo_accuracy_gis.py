from datetime import date

from django.test import TestCase


class PhotoAccuracyAnd360GisTests(TestCase):
    """
    Automated verification suite for:
    1. Clean building/society search query extraction (`extract_clean_building_query`) — stripping
       flat/house/shop/office/block/floor/survey/TP/FP numbers while keeping building + locality.
    2. Hard Veto Gates (`VETO_1..VETO_5`) in `validate_photo_provenance` — including explicit
       rejection of broken `bankeauctions.com/public/uploads/images/` URLs.
    3. Verified Google Maps Place & Street View photos for `#1807514` (`Sanskruti Residency, Kali`),
       `#1807506` (`Purushottam Nagar, Ranip`), `#5128585` (`Ganesh Apartments, Vatva`), and `#1819884` (`Avani Complex`).
    """

    def test_extract_clean_building_query_strips_flat_and_plot_numbers(self):
        from auctions.accuracy_engine import extract_clean_building_query

        q1 = extract_clean_building_query(
            "Flat No. D-402, Sanskruti Residency, Kali, Ahmedabad",
            "All that piece and parcel of property bearing Flat No. D-402, Fourth Floor, Block D, Sanskruti Residency, Survey No. 311/1, Moje Kali, Ahmedabad",
        )
        self.assertIsNotNone(q1)
        self.assertIn("Sanskruti Residency", q1)
        self.assertNotIn("D-402", q1)

        q2 = extract_clean_building_query(
            "Flat No. D/1, Purushottam Nagar, Ranip, Ahmedabad",
            "Flat No. D/1 (Ground Floor), Purushottam Nagar, Ranip, Survey No. 375, T.P. Scheme No. 1, F.P. Plot No. 122",
        )
        self.assertIsNotNone(q2)
        self.assertIn("Purushottam Nagar", q2)
        self.assertNotIn("D/1", q2)

        q3 = extract_clean_building_query(
            "Flat No. A-304, Block-A, Ganesh Apartments, TP-80, FP-13/2, Vatva, Ahmedabad",
            "A-304, Block-A, Ganesh Apartments, TP-80, FP-13/2, Vatva, Ahmedabad",
        )
        self.assertIsNotNone(q3)
        self.assertIn("Ganesh Apartments", q3)
        self.assertNotIn("A-304", q3)

        # Generic locality-only title with no building name must return None
        q_gen = extract_clean_building_query(
            "Commercial Property in Vastral, Ahmedabad",
            "Commercial Property in Vastral, Ahmedabad. Official SARFAESI / DRT Foreclosure Listing #2432353",
        )
        self.assertIsNone(q_gen)

    def test_broken_bankeauctions_upload_url_is_strictly_rejected(self):
        from auctions.accuracy_engine import validate_photo_provenance

        ok, code, tier = validate_photo_provenance(
            "https://www.bankeauctions.com/public/uploads/images/1793018817.3057.jpg",
            auction_id="1807514",
            title="Flat No. D-402, Sanskruti Residency, Kali, Ahmedabad",
        )
        self.assertFalse(ok)
        self.assertEqual(code, "VETO_1_FORBIDDEN_TEMPLATE_OR_DOC")
        self.assertEqual(tier, "REJECTED")

    @staticmethod
    def _sv_url(gis, yaw=None, pano=None):
        return (
            f"https://streetviewpixels-pa.googleapis.com/v1/thumbnail"
            f"?panoid={pano or gis['panoId']}&cb_client=maps_sv.tactile.gps"
            f"&w=1000&h=750&yaw={gis['heading'] if yaw is None else yaw}&pitch=10&thumbfov=80"
        )

    def test_name_matched_street_view_is_shown_as_unverified_google_photo_until_confirmed(self):
        from unittest import mock
        from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy
        from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS

        aid, title = "1807514", "Flat No. D-402, Sanskruti Residency, Kali, Ahmedabad"
        gis = VERIFIED_STREETVIEW_GIS[aid]
        kwargs = dict(auction_id=aid, title=title, description=title, latitude=gis["lat"], longitude=gis["lng"])

        # The listing names the Google place ("Sanskruti Residency") and the camera is 21 m away: shown,
        # but labelled as a Google building photo and never counted as verified.
        res = evaluate_photo_provenance_and_accuracy(raw_photos=[self._sv_url(gis)], **kwargs)
        self.assertEqual(res["cleanPhotos"], [self._sv_url(gis)])
        self.assertEqual(res["matchType"], "GOOGLE_BUILDING_PHOTO")
        self.assertFalse(res["hasVerifiedPhoto"])
        self.assertFalse(res["passedGate"])
        self.assertLessEqual(res["accuracyScore"], 80)

        # Without the place name in the listing the panorama is still rejected.
        nameless = dict(kwargs, title="Flat No. D-402, Kali, Ahmedabad", description="Flat No. D-402, Kali, Ahmedabad")
        res = evaluate_photo_provenance_and_accuracy(raw_photos=[self._sv_url(gis)], **nameless)
        self.assertEqual(res["cleanPhotos"], [])
        self.assertEqual(res["rejectedPhotosAudit"][0]["reason"], "VETO_3_GOOGLE_IMAGERY_NOT_CONFIRMED_FOR_PROPERTY")

        confirmed = dict(gis, humanVerified=True)
        with mock.patch.dict(VERIFIED_STREETVIEW_GIS, {aid: confirmed}):
            res = evaluate_photo_provenance_and_accuracy(raw_photos=[self._sv_url(gis)], **kwargs)
            self.assertTrue(res["hasVerifiedPhoto"])
            self.assertEqual(res["matchType"], "VERIFIED_SCHEME_PHOTO")
            self.assertGreaterEqual(res["accuracyScore"], 85)
            self.assertTrue(res["panoGisCorridorVerified"])

            # A wrong panorama or camera heading is rejected; only the confirmed panorama is rebuilt.
            for bad_url, veto in (
                (self._sv_url(gis, pano="SomeOtherPano"), "VETO_4_PANO_NOT_CONFIRMED_FOR_BUILDING"),
                (self._sv_url(gis, yaw=(gis["heading"] + 120) % 360), "VETO_5_COMPASS_YAW_NOT_FACING_BUILDING"),
            ):
                res = evaluate_photo_provenance_and_accuracy(raw_photos=[bad_url], **kwargs)
                self.assertNotIn(bad_url, res["cleanPhotos"])
                self.assertTrue(res["rejectedPhotosAudit"][0]["reason"].startswith(veto))
                self.assertTrue(all(gis["panoId"] in u for u in res["cleanPhotos"]))

    def test_registry_entries_failing_the_auto_match_are_not_recovered(self):
        from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy

        # #3930692 names no building, yet its registry entry points at "Shyam Residency 83".
        for aid, title in (
            ("3930692", "House in Taluka Dascroi, Ahmedabad"),
            ("1807514", "Flat No. D-402, Kali, Ahmedabad"),
        ):
            res = evaluate_photo_provenance_and_accuracy(raw_photos=[], auction_id=aid, title=title, description=title)
            self.assertEqual(res["cleanPhotos"], [], aid)
            self.assertEqual(res["matchType"], "NO_PHOTO_VERIFIED_RECORD", aid)

    def test_listing_without_photo_recovers_its_auto_matched_google_building_photo(self):
        from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy

        title = "Flat No. E/201, Scheme Known As Yash Flora, Ahmedabad"
        res = evaluate_photo_provenance_and_accuracy(raw_photos=[], auction_id="243920", title=title, description=title)
        self.assertEqual(len(res["cleanPhotos"]), 2)
        self.assertTrue(all("okmG4VKYpJrPSqHHyunHBQ" in u for u in res["cleanPhotos"]))
        self.assertEqual(res["matchType"], "GOOGLE_BUILDING_PHOTO")
        self.assertFalse(res["hasVerifiedPhoto"])

    def test_aum_orbit_alias_reuses_oum_orbeet_registry_without_auction_id(self):
        """
        #3756168 lists 'AUM OM Orbit' / Archi Infracon; Google's place is 'Oum Orbeet'.
        New banksauctions IDs are not in VERIFIED_STREETVIEW_GIS — still must recover pin + Street View.
        """
        from auctions.accuracy_engine import auto_matched_building_entry, evaluate_photo_provenance_and_accuracy
        from auctions.serializers import PropertySerializer, resolve_property_lat_lng
        from auctions.tests.helpers import make_properties
        from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS

        title = "Flat No. 103, Built By Archi Infracon Pvt. Ltd, Dascroi, Ahmedabad"
        description = (
            "Flat No. 103, G-Block, AUM OM Orbit, built by Archi Infracon Pvt. Ltd., "
            "Survey No. 282, T.P. Scheme No. 127, F.P. No. 86, Mouje Vinzol, Taluka Dascroi, Ahmedabad"
        )
        sibling = VERIFIED_STREETVIEW_GIS["374670"]
        # Auction id deliberately absent from the registry (new portal listing of the same building).
        self.assertNotIn("3756168", VERIFIED_STREETVIEW_GIS)
        entry = auto_matched_building_entry("3756168", title, description)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["panoId"], sibling["panoId"])
        self.assertAlmostEqual(float(entry["bldgLat"]), float(sibling["bldgLat"]), places=5)

        res = evaluate_photo_provenance_and_accuracy(
            raw_photos=[], auction_id="3756168", title=title, description=description,
            latitude=22.950125, longitude=72.64459,
        )
        self.assertEqual(res["matchType"], "GOOGLE_BUILDING_PHOTO")
        self.assertEqual(len(res["cleanPhotos"]), 2)
        self.assertTrue(all(sibling["panoId"] in u for u in res["cleanPhotos"]))

        # Bad banksauctions pin (~2 km off) must lose to the curated building match.
        prop = make_properties(
            "3756168",
            title=title,
            description=description,
            latitude=22.950125,
            longitude=72.64459,
            photos=[],
        )[0]
        prop.ai_due_diligence = {
            "deepIntelligence": {
                "sourcedLocation": {
                    "lat": 22.950125, "lng": 72.64459,
                    "source": "banksauctions.com", "listingId": "3756168",
                }
            }
        }
        lat, lng = resolve_property_lat_lng(prop)
        self.assertAlmostEqual(lat, float(sibling["bldgLat"]), places=5)
        self.assertAlmostEqual(lng, float(sibling["bldgLng"]), places=5)
        view = PropertySerializer().get_view360(prop)
        self.assertEqual(view["locationSource"], "AUTO_MATCHED_BUILDING")
        self.assertEqual(view["panoId"], sibling["panoId"])
        self.assertTrue(view["streetViewEnabled"])
        self.assertAlmostEqual(view["latitude"], float(sibling["bldgLat"]), places=5)
        self.assertAlmostEqual(view["longitude"], float(sibling["bldgLng"]), places=5)

    def test_auto_match_rejects_far_camera_other_block_and_other_phase(self):
        from unittest import mock
        from auctions.accuracy_engine import auto_matched_building_entry
        from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS

        title = "Flat No. E/201, Scheme Known As Yash Flora, Ahmedabad"
        self.assertIsNotNone(auto_matched_building_entry("243920", title, title))
        with mock.patch.dict(VERIFIED_STREETVIEW_GIS["243920"], {"distM": 61.0}):
            self.assertIsNone(auto_matched_building_entry("243920", title, title), "camera too far from the building")
        with mock.patch.dict(VERIFIED_STREETVIEW_GIS["243920"], {"matchedPlace": "Yash Flora Block B"}):
            self.assertIsNone(auto_matched_building_entry(
                "243920", "Flat No. E/201, Block E, Yash Flora Block B, Ahmedabad", "Flat in Block E"),
                "listing names a different block")
        with mock.patch.dict(VERIFIED_STREETVIEW_GIS["243920"], {"matchedPlace": "Yash Flora 2"}):
            self.assertIsNone(auto_matched_building_entry("243920", "Flat in Yash Flora 3, Ahmedabad"), "different phase")
        self.assertIsNone(auto_matched_building_entry("243920", "Flat in Yash Flora 3, Ahmedabad"),
                          "listing names a numbered phase the place name does not have")

    def test_auto_match_ignores_place_names_copied_from_earlier_registry_matches(self):
        from auctions.accuracy_engine import auto_matched_building_entry

        # #3364739 is the RJD Arcade shops; an earlier match stored "Radhika Residency New Ranip" as its scheme name.
        title = "Flat in Mauje Ranip, Ahmedabad"
        description = "Flat in Mauje Ranip, Ahmedabad. Location: Mauje Ranip, Ahmadabad, Gujarat."
        self.assertIsNone(auto_matched_building_entry("3364739", title, description, "Radhika Residency New Ranip"))
        self.assertIsNone(auto_matched_building_entry(
            "3364739", title, f"{description} Verified Google Maps Place: Radhika Residency New Ranip (Ranip, Ahmedabad)."))

    ASHRAY_9_DESC = (
        '1) All Those Pieces And Parcel Of The Immovable Property Bearing Flat No 101, In The Block-H-1. '
        'In The Scheme Name "Ashray-9" Having Revenue Survey No 26-15-56, T.P. Scheme No 66/2, Final Plot No. 76/2, '
        'Sub Plot No 2 With Area Of 207430sq. mtrs. On Land With Registration District, Sub-District-Ahmedabad -2 (Wadaj) '
        'East: As Per Site -Flat No 102 West: As Per Site-After Margin Block H North: As Per Site-After Margin Common Plot '
        'South: As Per Site-Stairs And Passage.'
    )

    def test_ashray_9_listing_rejects_street_view_of_a_neighbouring_scheme(self):
        """#911826 (Ashray-9, Wadaj) was shown the Ashray-10 gate as a 'Verified Scheme Photo (86%)'."""
        from unittest import mock
        from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy

        stored = [
            "https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid=eKpAfmM6yWmydrSRgUvCAA"
            "&cb_client=maps_sv.tactile.gps&w=1000&h=750&yaw=42.6&pitch=10&thumbfov=80",
            "https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid=eKpAfmM6yWmydrSRgUvCAA"
            "&cb_client=maps_sv.tactile.gps&w=1000&h=750&yaw=54.6&pitch=8&thumbfov=70",
        ]
        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("no network")):
            res = evaluate_photo_provenance_and_accuracy(
                raw_photos=stored, auction_id="911826", title="Flat No 101, Mouje: Wadaj, Ahmedabad",
                description=self.ASHRAY_9_DESC, scheme_name="Ashray 9", latitude=23.032, longitude=72.568,
            )
        self.assertEqual(res["cleanPhotos"], [])
        self.assertEqual(res["accuracyScore"], 0)
        rejected = {a["url"] for a in res["rejectedPhotosAudit"]}
        self.assertTrue(all(u[:120] in rejected for u in stored))
        self.assertFalse(res["localityVerified"], "City-centre fallback coordinates are not a verified location")

    KESAR_CITY_DESC = (
        'Residential Flat No. H/103 on First Floor in Block No. H in the project known as "KESAR CITY" '
        'Sector "SUYOG", Revenue Survey No. 452/1, Mouje Mouriya Taluka Sanand, Registration District Ahmedabad.'
    )

    def test_unit_in_confirmed_building_reuses_registry_photo(self):
        from unittest import mock
        from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy, find_verified_building_gis_entry
        from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS

        self.assertNotIn("902096", VERIFIED_STREETVIEW_GIS)
        kwargs = dict(
            raw_photos=[], auction_id="902096", title="eAuction Flat in Sanand, Ahmedabad",
            description=self.KESAR_CITY_DESC, latitude=22.9198691, longitude=72.4292263,
        )
        # New auction IDs of a known building reuse the curated Street View as an unverified Google photo.
        auto = evaluate_photo_provenance_and_accuracy(**kwargs)
        self.assertEqual(auto["matchType"], "GOOGLE_BUILDING_PHOTO")
        self.assertFalse(auto["hasVerifiedPhoto"])
        self.assertTrue(all("YJbEF1hN0MxMNe7c4CUmDQ" in u for u in auto["cleanPhotos"]))

        entry = find_verified_building_gis_entry(kwargs["title"], self.KESAR_CITY_DESC)
        with mock.patch.dict(entry, {"humanVerified": True}):
            res = evaluate_photo_provenance_and_accuracy(**kwargs)
            # Confirmed reuse still requires a named locality; without it only auto-match (unverified) may apply.
            nameless_locality = evaluate_photo_provenance_and_accuracy(
                **dict(kwargs, title="Flat H/203", description='Flat H/203 in the project known as "KESAR CITY".')
            )
        self.assertTrue(res["hasVerifiedPhoto"])
        self.assertTrue(res["passedGate"])
        self.assertEqual(res["matchType"], "VERIFIED_SCHEME_PHOTO")
        self.assertTrue(all("YJbEF1hN0MxMNe7c4CUmDQ" in u for u in res["cleanPhotos"]))
        self.assertFalse(nameless_locality["hasVerifiedPhoto"])
        self.assertEqual(nameless_locality["matchType"], "GOOGLE_BUILDING_PHOTO")

    def test_building_match_requires_exact_place_name_and_agreeing_locality(self):
        from auctions.accuracy_engine import find_verified_building_gis_entry

        # Registry entry 898919 was photographed at "Umang Narol 3"; "Umang Narol 8" is a different society.
        self.assertIsNone(find_verified_building_gis_entry(
            "Residential Property in Umang Narol 8, Narol, Ahmedabad",
            "Residential Property in Umang Narol 8, Narol, Ahmedabad. Area: 405 Sq Ft.",
        ))
        self.assertIsNone(find_verified_building_gis_entry("Flat in Kesar City, Naroda, Ahmedabad"))
        entry = find_verified_building_gis_entry("eAuction Flat in Sanand, Ahmedabad", self.KESAR_CITY_DESC)
        self.assertIsNotNone(entry)
        self.assertEqual(entry["matchedPlace"], "Kesar City")

        # The registry's "Radhe heights" panorama is in Bhat, ~15 km from Vinzol.
        self.assertIsNone(find_verified_building_gis_entry("Flat No.: F-601, Radhe Heights, Vinzol, Ahmedabad"))

    def test_generic_place_names_never_count_as_a_building(self):
        from auctions.accuracy_engine import find_verified_building_gis_entry

        for title in (
            "Industrial Plot with Factory Building in an Industrial Estate, Ahmedabad",
            "Individual House in Veda, Mansa, Gandhinagar, Ahmedabad",
            "Flat No. F/502 near Geratpur Railway Station, Geratpur, Ahmedabad",
            "Factory Land on Bavla - Dholka Road, Bavla, Ahmedabad",
        ):
            self.assertIsNone(find_verified_building_gis_entry(title), title)

    def test_nameless_listing_gets_no_guessed_google_photo(self):
        from unittest import mock
        from auctions.accuracy_engine import auto_recover_or_resolve_gis_photos, evaluate_photo_provenance_and_accuracy

        with mock.patch("urllib.request.urlopen", side_effect=AssertionError("no network")):
            self.assertEqual(auto_recover_or_resolve_gis_photos("99999901", "Flat No.411, Ahmedabad"), [])
            res = evaluate_photo_provenance_and_accuracy(
                raw_photos=[], auction_id="99999901", title="Flat No.411, Ahmedabad", description="Flat No.411, Ahmedabad",
            )
        self.assertEqual(res["cleanPhotos"], [])
        self.assertEqual(res["matchType"], "NO_PHOTO_VERIFIED_RECORD")
        self.assertFalse(res["passedGate"])
        self.assertFalse(res["hasVerifiedPhoto"])

    HECTA_161940_ROW = {
        "prop_id": "161940", "bank": "Axis Bank", "city": "Ahmedabad", "date": "2026-11-20T11:00:00Z",
        "slug": "residential-flat-in-ashray-9-chamunda-nagar-ahmedabad",
        "title": "4BHK Residential Flat in Ashray-9, Chamunda Nagar, Ahmedabad",
        "address": "Flat No 101, Block H-1, Ashray-9, Chamunda Nagar, Ahmedabad",
        "reserve_price": 3984000, "categories": "Residential Flat", "possession_status": "N/A",
        "latitude": 23.0952272, "longitude": 72.5661145,
        "property_image": "https://hecta.blob.core.windows.net/hecta-website/property/161940/"
                          "1786445620431_Screenshot 2026-08-11 162241.png",
    }

    def test_hecta_listing_of_911826_is_in_region_and_matches_the_eauctionsindia_record(self):
        from unittest import mock
        from auctions.accuracy_engine import compute_cross_portal_entity_match
        from auctions.daily_scraper import DailyScraperService

        svc = DailyScraperService(dry_run=True)
        with mock.patch.object(svc, "today", date(2026, 11, 4)):
            fields = svc._hecta_fields(self.HECTA_161940_ROW, {})
            self.assertTrue(fields["inRegion"], "Chamunda Nagar is unknown to the token list but pinned inside Ahmedabad")
            self.assertFalse(svc._hecta_fields(
                dict(self.HECTA_161940_ROW, latitude=21.17, longitude=72.83, title="Flat in Adajan", address="Adajan"), {}
            )["inRegion"])

        ours = {
            "auctionId": "911826", "bank": "Axis Bank", "reservePrice": 3984000, "borrower": "TANK CHIRAG ARVINDBHAI",
            "title": "Flat No 101, Mouje: Wadaj, Ahmedabad", "description": self.ASHRAY_9_DESC,
        }
        query = {k: fields[k] for k in ("bank", "reservePrice", "priceText", "title", "description", "borrower", "city")}
        score, why = compute_cross_portal_entity_match(query, ours)
        self.assertGreaterEqual(score, 80, why)

        other_flat = dict(ours, description=self.ASHRAY_9_DESC.replace("Flat No 101", "Flat No 102"), title="Flat No 102, Mouje: Wadaj")
        self.assertEqual(compute_cross_portal_entity_match(query, other_flat)[0], 0)

    def test_hecta_photo_from_a_linked_listing_passes_only_when_linked(self):
        from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy

        kwargs = dict(
            raw_photos=[self.HECTA_161940_ROW["property_image"]], auction_id="911826",
            title="Flat No 101, Mouje: Wadaj, Ahmedabad", description=self.ASHRAY_9_DESC,
            latitude=23.032, longitude=72.568,
        )
        unlinked = evaluate_photo_provenance_and_accuracy(**kwargs)
        self.assertEqual(unlinked["cleanPhotos"], [])
        self.assertTrue(unlinked["rejectedPhotosAudit"][0]["reason"].startswith("VETO_2_CROSS_PROPERTY_ID_MISMATCH"))

        linked = evaluate_photo_provenance_and_accuracy(**kwargs, linked_ids=("161940",))
        self.assertEqual(linked["cleanPhotos"], kwargs["raw_photos"])
        self.assertTrue(linked["passedGate"])
        self.assertEqual(linked["matchType"], "VERIFIED_SCHEME_PHOTO", "A screenshot is not a bank surveyor photo")

        wrong_link = evaluate_photo_provenance_and_accuracy(**kwargs, linked_ids=("999999",))
        self.assertEqual(wrong_link["cleanPhotos"], [])

    def test_portal_ai_illustrations_are_never_shown_as_property_photos(self):
        from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy

        base = "https://hecta.blob.core.windows.net/hecta-website/property/186524/"
        res = evaluate_photo_provenance_and_accuracy(
            raw_photos=[f"{base}contextual_image_186524.png", f"{base}20261024_135456-1792843355969.jpg"],
            auction_id="186524", title="Flat No. 204, 2nd Floor, Sadguru Sanidhya, Nikol, Ahmedabad",
            description="Flat No. 204, Sadguru Sanidhya, Nikol", latitude=23.0395, longitude=72.6618,
        )
        self.assertEqual(res["cleanPhotos"], [f"{base}20261024_135456-1792843355969.jpg"])
        self.assertEqual(res["rejectedPhotosAudit"][0]["reason"], "VETO_1_AI_GENERATED_ILLUSTRATION")

    def test_portal_placeholder_images_are_rejected_but_real_uploads_kept(self):
        from auctions.accuracy_engine import is_portal_placeholder_photo, validate_photo_provenance

        base = "https://hecta.blob.core.windows.net/hecta-website/property/"
        for name in ("31238/1748603019459_House1.jpg", "36898/1751365191533_Flat%20or%20Apartment.jpg",
                     "99267/1767003643098_Office Space.jpg", "99262/1767002985910_Shop.jpg",
                     "137690/1777876430889_DIY Homes.jpg", "185032/1792668300284_1753180060927_House3.jpg"):
            self.assertTrue(is_portal_placeholder_photo(base + name), name)
        for name in ("31238/Residential_propid_90106_BKID2027002_357455.jpg", "57648/1757311730647_Umang Vatva.png",
                     "183965/1793693472276_PL.png", "186524/20261024_135456-1792843355969.jpg",
                     "161940/1786445620431_Screenshot 2026-08-11 162241.png"):
            self.assertFalse(is_portal_placeholder_photo(base + name), name)

        ok, code, _ = validate_photo_provenance(base + "31238/1748603019459_House1.jpg", auction_id="31238")
        self.assertEqual((ok, code), (False, "VETO_1_PORTAL_PLACEHOLDER_IMAGE"))

    def test_record_score_flags_values_no_source_supports(self):
        from auctions.accuracy_engine import evaluate_record_completeness
        from auctions.calculators import (
            calculate_reauction_markdown, extract_legal_boundaries_and_dues, get_cersai_drt_audit,
        )

        re_count, prev_price, _, _ = calculate_reauction_markdown("911826", 3984000)
        generated = extract_legal_boundaries_and_dues("911826", "Flat No 101, Mouje: Wadaj, Ahmedabad", self.ASHRAY_9_DESC)
        item = {
            "reservePrice": 3984000, "emdAmount": 398400, "openMarketValue": 4980000,
            "title": "Flat No 101, Mouje: Wadaj, Ahmedabad", "description": self.ASHRAY_9_DESC,
            "borrower": "TANK CHIRAG ARVINDBHAI", "auctionDate": "20-11-2026 11:00 AM", "emdDeadline": "19-11-2026 05:00 PM",
            "bank": "Axis Bank", "primaryPhone": "9099972299",
            "detailUrl": "https://www.eauctionsindia.com/properties/911826",
            "statutoryNoticePdf": "https://www.eauctionsindia.org/storage/properties/2026-11-03/AXIS17936998879855.jpeg",
            "verifiedArea": "~53,820 Sq.Ft. (5,000.00 Sq.Mtr.) (Est. via Jantri)",
            "latitude": 23.032, "longitude": 72.568,
            "reAuctionCount": re_count, "bidIncrement": 25000,
            "legalBoundaries": generated["boundaries"], "amcUtilityDues": generated["amc_dues"],
            "cersaiAudit": get_cersai_drt_audit("911826", "Axis Bank"),
            "siteInspection": {"inspectionSource": "SARFAESI Statutory Window"},
            "authorisedOfficer": {"name": "Authorised Officer, Axis Bank", "email": "support@bankeauctions.com"},
            "bankPropertyCode": "SARF-AMD-911826", "loanCustomerId": "LN-911826",
        }
        res = evaluate_record_completeness(item)
        flagged = {f["field"] for f in res["unverifiedFields"]}
        self.assertEqual(re_count, 2, "fixture relies on the hash marking #911826 as a re-auction")
        self.assertTrue({
            "reAuction", "legalBoundaries", "planningReferences", "amcUtilityDues", "cersaiAudit", "siteInspection",
            "authorisedOfficer", "verifiedArea", "location", "bankPropertyCode", "loanCustomerId",
            "openMarketValue", "bidIncrement",
        } <= flagged, flagged)
        self.assertEqual(res["tier"], "UNVERIFIED_FIELDS_SHOWN")
        self.assertLess(res["recordAccuracyScore"], 50)

        sourced = {k: v for k, v in item.items() if k not in (
            "openMarketValue", "verifiedArea", "reAuctionCount", "bidIncrement", "legalBoundaries", "amcUtilityDues",
            "cersaiAudit", "siteInspection", "authorisedOfficer", "bankPropertyCode", "loanCustomerId",
        )}
        sourced.update(latitude=23.0625, longitude=72.5695, possessionType="Physical Possession", legalBoundaries={
            "east": "Flat No 102", "west": "After Margin Block H", "north": "After Margin Common Plot",
            "south": "Stairs And Passage", "tps_no": "TPS-66/2", "fp_no": "FP-76/2",
        }, deepIntelligence={
            **(sourced.get("deepIntelligence") or {}),
            "locationSource": "PORTAL_PIN",
            "sourcedLocation": {"lat": 23.0625, "lng": 72.5695, "source": "test", "listingId": "911826"},
        })
        clean = evaluate_record_completeness(sourced)
        self.assertEqual(clean["unverifiedFields"], [])
        self.assertGreater(clean["recordAccuracyScore"], res["recordAccuracyScore"])

    def test_street_view_is_shown_for_any_sourced_location_with_its_confidence(self):
        from unittest import mock
        from auctions.serializers import PropertySerializer
        from auctions.tests.helpers import make_properties
        from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS

        photo = self.HECTA_161940_ROW["property_image"]
        guessed, pinned, matched = make_properties(
            "911828", "911827", "911826", latitude=23.032, longitude=72.568, photos=[photo], image_accuracy_score=89,
        )
        view = PropertySerializer().get_view360(guessed)
        self.assertEqual(view["locationSource"], "APPROXIMATE")
        self.assertFalse(view["streetViewEnabled"] or view["mapViewEnabled"])
        self.assertEqual((view["streetViewEmbedUrl"], view["aerial3dEmbedUrl"]), ("", ""))
        # Must not substitute Ahmedabad city-centre as a fake pin.
        self.assertIsNone(view["latitude"])
        self.assertIsNone(view["longitude"])

        # #911826: a portal pin alone gets the panorama nearest the pin, flagged as possibly a neighbouring
        # building (for this pin Google's nearest panorama is a user photo sphere of another building).
        pinned.ai_due_diligence = {"deepIntelligence": {"sourcedLocation": {
            "lat": 23.0952272, "lng": 72.5661145, "source": "hecta.co", "listingId": "161940"}}}
        view = PropertySerializer().get_view360(pinned)
        self.assertEqual(view["locationSource"], "PORTAL_PIN")
        self.assertTrue(view["streetViewEnabled"])
        self.assertEqual(view["streetViewConfidence"], "NEAREST_TO_PIN")
        self.assertIn("!1d23.095227!2d72.566114", view["streetViewEmbedUrl"])
        self.assertIn("may show a neighbouring building", view["streetViewLabel"])
        self.assertTrue(view["mapViewEnabled"])
        self.assertIn("q=23.095227,72.566114", view["aerial3dEmbedUrl"])

        # #911826's registry panorama was matched to the building photo on its Hecta listing.
        matched.ai_due_diligence = pinned.ai_due_diligence
        view = PropertySerializer().get_view360(matched)
        self.assertTrue(view["streetViewEnabled"])
        self.assertIn("PQ-2Ha_VdDEPiN_34UG5cQ", view["streetViewEmbedUrl"])
        self.assertIn("hecta.co listing #161940", view["streetViewLabel"])
        self.assertEqual(view["streetViewConfidence"], "CONFIRMED")
        self.assertEqual(view["locationSource"], "PORTAL_PIN")

        # A registry panorama the listing does not name, with no other location, stays hidden.
        gis = VERIFIED_STREETVIEW_GIS["1807514"]
        registry_prop = make_properties("1807514", latitude=gis["lat"], longitude=gis["lng"])[0]
        view = PropertySerializer().get_view360(registry_prop)
        self.assertEqual(view["panoId"], "")
        self.assertFalse(view["streetViewEnabled"])

        # The listing names the building: its auto-matched panorama is shown, labelled as not confirmed.
        registry_prop.title = "Flat No. D-402, Sanskruti Residency, Kali, Ahmedabad"
        view = PropertySerializer().get_view360(registry_prop)
        self.assertEqual(view["panoId"], gis["panoId"])
        self.assertEqual(view["locationSource"], "AUTO_MATCHED_BUILDING")
        self.assertEqual(view["streetViewConfidence"], "AUTO_MATCHED")
        self.assertIn("not confirmed", view["streetViewLabel"])

        with mock.patch.dict(VERIFIED_STREETVIEW_GIS, {"1807514": dict(gis, humanVerified=True)}):
            view = PropertySerializer().get_view360(registry_prop)
        self.assertEqual(view["panoId"], gis["panoId"])
        self.assertEqual(view["locationSource"], "CONFIRMED_BUILDING")
        self.assertEqual(view["streetViewConfidence"], "CONFIRMED")
        self.assertIn(gis["panoId"], view["streetViewEmbedUrl"])

    def test_record_score_flags_a_locality_estimate_as_unverified_location(self):
        from auctions.accuracy_engine import find_unverified_record_fields

        base = {"latitude": 23.0625, "longitude": 72.5695, "possessionType": "Physical Possession"}
        estimated = find_unverified_record_fields(dict(base, deepIntelligence={"locationSource": "APPROXIMATE"}))
        self.assertEqual([f["field"] for f in estimated], ["location"])
        self.assertEqual(find_unverified_record_fields(dict(base, deepIntelligence={"locationSource": "PORTAL_PIN"})), [])

    def test_unstated_possession_is_never_reported_as_symbolic(self):
        from auctions.accuracy_engine import find_unverified_record_fields
        from auctions.calculators import POSSESSION_NOT_STATED, calculate_possession_timeline, normalize_possession

        # #911826: eAuctionsIndia's text never mentions possession; the scrapers used to default to Symbolic.
        self.assertEqual(normalize_possession(self.ASHRAY_9_DESC, phrases_only=True), POSSESSION_NOT_STATED)
        for raw in (None, "", "N/A", "Not specified"):
            self.assertEqual(normalize_possession(raw), POSSESSION_NOT_STATED, raw)
        self.assertEqual(normalize_possession("Physical"), "Physical Possession")
        self.assertEqual(normalize_possession("Symbolic"), "Symbolic Possession")
        self.assertEqual(normalize_possession("physical possession taken", phrases_only=True), "Physical Possession")
        self.assertEqual(normalize_possession("symbolic possession taken; physical possession pending", phrases_only=True),
                         POSSESSION_NOT_STATED, "Text naming both kinds is ambiguous")

        timeline = calculate_possession_timeline(POSSESSION_NOT_STATED)
        self.assertEqual(timeline["possessionStatus"], POSSESSION_NOT_STATED)
        self.assertNotIn("Symbolic", timeline["verdict"].split(".")[0])

        flagged = find_unverified_record_fields({
            "possessionType": POSSESSION_NOT_STATED,
            "latitude": 23.0625,
            "longitude": 72.5695,
            "deepIntelligence": {
                "locationSource": "PORTAL_PIN",
                "sourcedLocation": {"lat": 23.0625, "lng": 72.5695, "source": "test", "listingId": "1"},
            },
        })
        self.assertEqual([f["field"] for f in flagged], ["possessionType"])

    def test_linked_portal_fills_unstated_possession_but_never_overwrites_a_stated_one(self):
        from auctions.calculators import POSSESSION_NOT_STATED
        from auctions.daily_scraper import DailyScraperService

        ours = {"possessionType": POSSESSION_NOT_STATED}
        self.assertTrue(DailyScraperService._fill_possession(ours, {"possessionType": "Physical Possession"}, "findauction.in"))
        self.assertEqual(ours["possessionType"], "Physical Possession")
        self.assertEqual(ours["deepIntelligence"]["possessionSource"], "findauction.in")
        self.assertFalse(DailyScraperService._fill_possession(ours, {"possessionType": "Symbolic Possession"}))
        self.assertEqual(ours["possessionType"], "Physical Possession")
        self.assertFalse(DailyScraperService._fill_possession(ours, {"possessionType": POSSESSION_NOT_STATED}))

        # The record's own portal saying "not stated" keeps the type another portal supplied,
        # but replaces an old default that no portal supplied.
        self.assertTrue(DailyScraperService._keeps_linked_possession(ours, POSSESSION_NOT_STATED))
        self.assertFalse(DailyScraperService._keeps_linked_possession({"possessionType": "Symbolic Possession"},
                                                                      POSSESSION_NOT_STATED))

    def test_possession_type_contradicting_listing_text_is_flagged(self):
        from auctions.accuracy_engine import find_unverified_record_fields

        flagged = find_unverified_record_fields({
            "possessionType": "Symbolic Possession",
            "latitude": 23.0625,
            "longitude": 72.5695,
            "description": "The Physical Possession of which has been taken by the Authorised Officer.",
            "deepIntelligence": {
                "locationSource": "PORTAL_PIN",
                "sourcedLocation": {"lat": 23.0625, "lng": 72.5695, "source": "test", "listingId": "1"},
            },
        })
        self.assertEqual([f["field"] for f in flagged], ["possessionType"])

    def test_get_gis_does_not_invent_locality_centroid_pins(self):
        """No static locality table: unknown listings get Jantri meta only, never a guessed map pin."""
        from auctions.calculators import get_gis_and_jantri, gis_has_pin

        # Deliberately generic text with no registry building name and no portal pin.
        res = get_gis_and_jantri(
            "Flat in Sanand, Ahmedabad",
            "Sanand Branch",
            "Residential flat at Sanand, Ahmedabad district, Gujarat",
            auction_id="999000111",
        )
        self.assertFalse(gis_has_pin(res))
        self.assertIn("jantri_sqm", res)
        self.assertNotIn("lat", res)

    def test_gis_registry_pin_only_when_verified_entry_exists(self):
        """
        Auction IDs in VERIFIED_STREETVIEW_GIS may still return a registry pin.
        Plain address text must NOT invent a Kalol/Gandhinagar/SG Highway centroid.
        """
        from auctions.calculators import get_gis_and_jantri, gis_has_pin

        res_id = get_gis_and_jantri('', '', '', auction_id='372338')
        self.assertTrue(gis_has_pin(res_id))
        self.assertAlmostEqual(res_id['lat'], 23.1378, places=3)
        self.assertAlmostEqual(res_id['lng'], 72.5460, places=3)
        self.assertEqual(res_id.get('pinSource'), 'REGISTRY')

        res_addr = get_gis_and_jantri(
            'Flat in SHREE BALAJI WIND PARK',
            '',
            'Flat 3/E/302, Shree Balaji Wind Park, Vaishnodevi Circle, on S G Highway, Khoraj, Gandhinagar - 382421',
        )
        # Address-only path may resolve via building registry name match; it must never use a
        # deleted locality-centroid table. If no registry hit, there is simply no pin.
        if gis_has_pin(res_addr):
            self.assertEqual(res_addr.get('pinSource'), 'REGISTRY')
            self.assertNotAlmostEqual(res_addr['lat'], 23.1785, delta=0.02)

    def test_visual_quality_gate_rejects_occluded_and_accepts_clean_elevation(self):
        """
        Automated visual content quality gate must reject occluded/bush/vehicle photos
        (sky_ratio < 8% or foliage > 50%) and accept unobstructed building elevation photos.
        """
        from auctions.free_photo_enricher import verify_facade_image_quality
        from PIL import Image
        import io

        # 1. Obscured test image (dark/ground/rickshaw simulated: low sky ratio)
        img_dark = Image.new("RGB", (300, 300), color=(60, 50, 40))
        buf_dark = io.BytesIO()
        img_dark.save(buf_dark, format="JPEG")
        passed, reason, metrics = verify_facade_image_quality(buf_dark.getvalue())
        self.assertFalse(passed)
        self.assertEqual(reason, "OCCLUDED_NO_ROOFLINE_SKY")

        # 2. Vegetation foliage test image (green dominance)
        img_foliage = Image.new("RGB", (300, 300), color=(20, 160, 20))
        buf_foliage = io.BytesIO()
        img_foliage.save(buf_foliage, format="JPEG")
        passed, reason, metrics = verify_facade_image_quality(buf_foliage.getvalue())
        self.assertFalse(passed)
        self.assertEqual(reason, "OBSCURED_BY_VEGETATION")

        # 3. Clean building elevation test image (open sky in top 25%, building below)
        img_building = Image.new("RGB", (400, 400), color=(180, 175, 170))
        # Add light sky to top 25%
        for x in range(400):
            for y in range(100):
                img_building.putpixel((x, y), (210, 230, 250))
        buf_building = io.BytesIO()
        img_building.save(buf_building, format="JPEG")
        passed, reason, metrics = verify_facade_image_quality(buf_building.getvalue())
        self.assertTrue(passed)
        self.assertEqual(reason, "FACADE_CLEAR")
        self.assertGreaterEqual(metrics["sky_ratio"], 0.20)

    def test_property_472087_points_to_unobstructed_elevation_pano(self):
        """
        Property 472087 (Nilkanth Crystal / Amardeep Flats) must point to unobstructed
        residential facade panorama ZzpebRuNY8kxUqHVAej82Q with upward pitch, NEVER the
        auto-rickshaw obscured panorama 6YZg3Fxy8burKpB_4FcPRg.
        """
        from auctions.verified_gis_registry import VERIFIED_STREETVIEW_GIS
        entry = VERIFIED_STREETVIEW_GIS.get("472087")
        self.assertIsNotNone(entry)
        self.assertEqual(entry["panoId"], "ZzpebRuNY8kxUqHVAej82Q")
        self.assertNotEqual(entry["panoId"], "6YZg3Fxy8burKpB_4FcPRg")
        self.assertEqual(entry["heading"], 180.0)
        self.assertGreaterEqual(entry["pitch"], 15.0)  # Upward pitch facing 5-story elevation

