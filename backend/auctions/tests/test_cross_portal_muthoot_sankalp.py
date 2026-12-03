"""
Regression: Muthoot F/708 Devnandan Sankalp City must merge across portals.

FindAuction #1844248 titled "...Hanspura..." and eAuctionsIndia #911611 titled
"...Asarva..." used to hard-veto on locality (taluka vs village) and never share
mergedPortalSources — even though BanksAuctions / BidAssist list the same flat.
"""
from django.test import SimpleTestCase

from auctions.accuracy_engine import (
    compute_cross_portal_entity_match,
    canonical_bank,
    extract_loan_customer_id,
    is_real_loan_customer_id,
    _specific_localities,
)


class MuthootSankalpCrossPortalTests(SimpleTestCase):
    FA = {
        "auctionId": "1844248",
        "bank": "Muthoot Housing Finance Company",
        "reservePrice": 826686,
        "title": "Flat in Devnandan Sankalp City, Hanspura, Ahmedabad",
        "description": "",
        "borrower": "Not Disclosed",
        "source": "FindAuction.in",
        "detailUrl": "https://findauction.in/auction/muthoothousing/flat-in-devnandan-sankalp-city-hanspura-ahmedabad-1844248",
    }
    EAI = {
        "auctionId": "911611",
        "bank": "Muthoot Housing Finance Company Limited",
        "reservePrice": 826686,
        "title": "Flat No F/708, Devnandan Sankalp City, Asarva, Ahmedabad",
        "description": "",
        "borrower": "Dinesh Gangasingh Chand",
        "source": "eAuctionsIndia",
        "detailUrl": "https://www.eauctionsindia.com/properties/911611",
    }
    BAUCT = {
        "auctionId": "240364",
        "bank": "Muthoot Housing Finance Company Limited",
        "reservePrice": 826686,
        "title": "Flat in Mouje Hanspura, Ahmadabad",
        "description": (
            "Flat No. F/708, 7th Floor, Block F, Devnandan Sankalp City, "
            "Sub-plot No. 114/1/2, Mouje Hanspura, Taluka Asarwa, Ahmedabad"
        ),
        "borrower": "Dinesh Gangasingh Chand",
        "loanCustomerId": "MHFLPURAHM000005013554",
        "source": "banksauctions.com",
        "detailUrl": "https://banksauctions.com/properties/240364-residential-in-ahmedabad",
    }

    def test_muthoot_canonicalizes(self):
        self.assertEqual(canonical_bank(self.FA["bank"]), "muthoot")
        self.assertEqual(canonical_bank(self.EAI["bank"]), "muthoot")

    def test_asarva_is_taluka_scale_not_specific_veto(self):
        self.assertNotIn("asarva", _specific_localities("flat in asarva ahmedabad"))
        self.assertIn("hanspura", _specific_localities("flat in hanspura ahmedabad"))

    def test_findauction_merges_with_eauctionsindia(self):
        score, why = compute_cross_portal_entity_match(self.FA, self.EAI)
        self.assertGreaterEqual(score, 80, why)
        self.assertIn("BUILDING", why.get("reason", ""))

    def test_banksauctions_merges_with_findauction(self):
        score, why = compute_cross_portal_entity_match(self.BAUCT, self.FA)
        self.assertGreaterEqual(score, 80, why)

    def test_weak_building_boilerplate_does_not_merge_unrelated_flats(self):
        """Legal-notice words like area/mtrs/official must not fuse unrelated listings."""
        a = {
            "auctionId": "1",
            "bank": "State Bank of India",
            "reservePrice": 2500000,
            "title": "Flat In, Avadh Residency, Vastral, Ahmedabad",
            "description": "admeasuring area 50 mtrs official bank notice",
            "borrower": "Not Disclosed",
        }
        b = {
            "auctionId": "2",
            "bank": "State Bank of India",
            "reservePrice": 2500000,
            "title": "Flat No. M-407, Shrinand Nagar-II, Vejalpur, Ahmedabad",
            "description": "admeasuring area 55 mtrs official bank notice",
            "borrower": "Someone Else",
        }
        score, why = compute_cross_portal_entity_match(a, b)
        self.assertEqual(score, 0, why)

    def test_share_certificate_boilerplate_is_not_a_building_name(self):
        from auctions.accuracy_engine import extract_building_tokens, meaningful_building_overlap
        a = extract_building_tokens("Flat No. A/701, Share Certificate Right In Society, Sabarmati")
        b = extract_building_tokens("Flat in Sabarmati, Ahmedabad")
        self.assertFalse(meaningful_building_overlap(a, b))
        self.assertNotIn("certificate", a)
        self.assertNotIn("right", a)

    def test_ocr_typo_society_merges_dewandan_with_devnandan(self):
        """Typo from OCR 'Dewandan Supremus' vs 'Devnandan Supreme' on unit 303 must merge."""
        a = {
            "auctionId": "244104",
            "bank": "PNB Housing Finance Limited",
            "reservePrice": 1903000,
            "title": "Dewandan Supremus, Ahmedabad",
            "description": "303. Third, Block K, dewandan Supremus, N Dany Township, Opp. Ral Campus Vica Ahmedabad",
            "borrower": "Darshan Rajubhai Solanki",
        }
        b = {
            "auctionId": "185296",
            "bank": "PNB Housing Finance",
            "reservePrice": 1903000,
            "title": "2BHK Residential Flat in Devnandan Supreme, Nikol, Ahmedabad",
            "description": "Flat No. 303, Third Floor, Block K, Devnandan Supreme, Near Nikol, Ahmedabad",
            "borrower": "Not Disclosed",
        }
        score, why = compute_cross_portal_entity_match(a, b)
        self.assertGreaterEqual(score, 80, why)
        self.assertIn("BUILDING", why.get("reason", ""))

    def test_loan_account_match_beats_bank_label_noise(self):
        a = {"loanCustomerId": "MHFLPURAHM000005013554", "auctionId": "1", "bank": "Muthoot", "title": "x"}
        b = {"loanCustomerId": "MHFLPURAHM000005013554", "auctionId": "2", "bank": "Unknown Lender XYZ", "title": "y"}
        score, why = compute_cross_portal_entity_match(a, b)
        self.assertEqual(score, 99, why)
        self.assertTrue(why["reason"].startswith("LOAN_ACCOUNT_MATCH"))

    def test_synthetic_loan_ids_ignored(self):
        self.assertFalse(is_real_loan_customer_id("LN-1844248"))
        self.assertFalse(is_real_loan_customer_id("CIF-FA-1844248"))
        self.assertTrue(is_real_loan_customer_id("MHFLPURAHM000005013554"))
        self.assertEqual(
            extract_loan_customer_id({"description": "Loan A/c No. MHFLPURAHM000005013554"}),
            "MHFLPURAHM000005013554",
        )

    def test_arc_assignment_merges_same_unit_building_price(self):
        """Piramal Finance vs JM Financial ARC for the exact same unit E/405 in Nilkanth Crystal must merge."""
        a = {
            "auctionId": "472087",
            "bank": "JM Financial Asset Reconstruction Company Limited",
            "reservePrice": 1350000,
            "title": "Flats, Nilkanth Crystal, Chiloda, Gandhinagar",
            "description": "All The piece and Parcel of the Property having an extent:-Flate No-E/405, Nilkanth Crystal, Nana Chiloda, Ahmedabad",
            "borrower": "Jivrajbhai Mathurbhal Tabiyad",
        }
        b = {
            "auctionId": "195202",
            "bank": "Piramal Finance Limited",
            "reservePrice": 1350000,
            "title": "Residential Flat in Nilkanth Crystal, Nana Chiloda, Ahmedabad",
            "description": "Flat No- E/405, 4th Floor, Nilkanth Crystal, Near Amerdeep Flats, Nana Chiloda, Ahmedabad",
            "borrower": "Not Disclosed",
        }
        score, why = compute_cross_portal_entity_match(a, b)
        self.assertGreaterEqual(score, 80, why)
        self.assertIn("ARC_ASSIGNMENT_UNIT_BUILDING_MATCH", why.get("reason", ""))

        # Different unit in same building must STILL be vetoed even with ARC assignment
        c = {**b, "auctionId": "195203", "description": "Flat No- E/406, 4th Floor, Nilkanth Crystal, Nana Chiloda, Ahmedabad"}
        score_diff, why_diff = compute_cross_portal_entity_match(a, c)
        self.assertEqual(score_diff, 0, why_diff)
        self.assertIn("VETO_UNIT_MISMATCH", why_diff.get("reason", ""))

    def test_generic_bank_placeholder_and_unit_typo_parsing(self):
        from auctions.accuracy_engine import canonical_bank, extract_primary_unit
        self.assertEqual(canonical_bank("Bank"), "")
        self.assertEqual(canonical_bank("Assets Care & Reconstruction Enterprise Ltd"), "acre")
        self.assertEqual(canonical_bank("Assets Care and Reconstruction Enterprise Ltd"), "acre")
        self.assertEqual(
            extract_primary_unit("Flats, Nilkanth Crystal", "extent:-Flate No-E/405, Nilkanth Crystal"),
            "E/405",
        )
        self.assertEqual(
            extract_primary_unit("Shop Unit, Atithi Ashray", "Shop Unit No-A/113, Atithi Ashray"),
            "A/113",
        )

    def test_synthesize_property_title_preserves_block_name(self):
        from auctions.accuracy_engine import synthesize_property_title
        out = synthesize_property_title(
            title="Residential Flat in Vrundavan Skyline, Vastral, Ahmedabad",
            desc="Flat No. 503, 5th Floor, Block C, Vrundavan Skyline, Vastral, Ahmedabad",
            city="Ahmedabad",
        )
        self.assertIn("Flat No. 503", out)
        self.assertIn("Block C", out)
        self.assertIn("Vrundavan Skyline", out)

        # Prefixed units like A/102 should not duplicate 'Block A'
        out_prefixed = synthesize_property_title(
            title="Flat in Shree Balaji Laxmi Aagral",
            desc="Flat No. A/102, Shree Balaji Laxmi Aagral, Kalol, Gandhinagar",
            city="Gandhinagar",
        )
        self.assertIn("Flat No. A/102", out_prefixed)
        self.assertNotIn("Block A", out_prefixed)
