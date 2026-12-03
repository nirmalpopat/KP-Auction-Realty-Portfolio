from django.test import TestCase, Client
from auctions.models import Property
from auctions.tests.helpers import load_catalog
from auctions.ai_chat import (
    handle_ai_chat,
    parse_user_budget,
    parse_area_filter,
    detect_localities_multi,
    detect_banks_multi,
    extract_notice_ocr_insights,
    compute_roi_and_yield,
    build_live_db_llm_training_context,
    query_gemini_semantic_nlu,
)


class LLMAdvisorComplexEdgeCaseTests(TestCase):
    """
    Comprehensive Edge-Case & Multi-Constraint Test Suite for BankAuction.AI LLM Advisor.
    Covers:
    1. Typo-tolerant Symbolic vs Physical possession segregation
    2. Negative filters & exclusions ('not symbolic', 'without tenant', 'exclude industrial')
    3. Bank abbreviations & multi-bank OR queries ('BoB', 'PNB', 'UBOI', 'Canara', 'BoB or PNB')
    4. Multi-locality OR, concatenated 'in<Loc>', synonyms, and fuzzy typos
    5. Budget ranges, lower/upper bounds, EMD caps, and 'cheap' vs 'cheapest' superlative separation
    6. Multi-BHK & Area thresholds ('above 1000 sq ft', 'more than 100 sq m') without history hijacking
    7. 5-constraint complex intersections
    8. Smart Near-Miss Relaxation & bottleneck diagnosis on 0-match queries (including unindexed bank like 'SBI')
    9. Multi-turn conversational memory ('the first one', 'second one', 'draft inquiry for it')
    10. Specific Asset Dossiers (#891198, #902190), Side-by-Side Comparisons, ROI Matrix & Officer Inquiry Packs
    11. SARFAESI Legal, Tax (Sec 194-IA 1% TDS, Jantri Sec 56(2)(x)), Home Loan & Sec 13(8) guides
    """

    @classmethod
    def setUpTestData(cls):
        load_catalog()
        cls.client = Client()
        from datetime import datetime, timedelta
        now = datetime.now()
        ready_props = list(Property.objects.exclude(bank__icontains='Scheduled Commercial Bank'))
        if len(ready_props) >= 5:
            for idx, days in enumerate([1, 2, 3, 5]):
                p = ready_props[idx]
                p.auction_date = (now + timedelta(days=days)).strftime('%d-%m-%Y 11:00 AM')
                p.auction_start_date = ''
                p.is_website_ready = True
                p.save()

            p_sgh = ready_props[4]
            p_sgh.title = 'Residential Flat in Bopal near SG Highway, Ahmedabad'
            p_sgh.description = (p_sgh.description or '') + ' Near SG Highway, Bopal'
            p_sgh.asset_category = 'Residential'
            p_sgh.city = 'Ahmedabad'
            p_sgh.possession_type = 'Physical Possession'
            p_sgh.is_website_ready = True
            p_sgh.save()

    def test_01_database_loaded_authentic_properties_clean_categories_and_possession(self):
        """Verify all 52 authentic eAuctionsIndia + Baanknet properties have valid categories and possession types."""
        total = Property.objects.count()
        self.assertEqual(total, 52)
        phys = Property.objects.filter(possession_type__icontains='physical').count()
        sym = Property.objects.exclude(possession_type__icontains='physical').count()
        self.assertGreater(phys, 0)
        self.assertEqual(phys + sym, 52)
        # Ensure zero 'Not Specified' or null categories remain
        self.assertEqual(Property.objects.filter(possession_type__iexact='Not Specified').count(), 0)
        self.assertEqual(Property.objects.filter(asset_category__isnull=True).count(), 0)

    def test_02_typo_symbolic_segregation_strict(self):
        """Queries with typos like 'symbolc property' or 'symbloic' must ONLY return Symbolic properties."""
        for q in ['symbolc property', 'symblc properties', 'simbolic possession', 'symbloic']:
            res = handle_ai_chat(q)
            props = res['matchedProperties']
            self.assertGreater(len(props), 0, f"Failed to return properties for {q}")
            for p in props:
                self.assertNotIn(
                    'physical',
                    p['possessionType'].lower(),
                    f"Physical property #{p['auctionId']} leaked into Symbolic query '{q}'!"
                )
            self.assertIn('Symbolic Only', " ".join(res.get('activeFilters', [])))

    def test_03_typo_physical_segregation_strict(self):
        """Queries with typos like 'physicl property' or 'phisical possession' must ONLY return Physical properties."""
        for q in ['physicl property', 'phisical possession', 'ready possession keys']:
            res = handle_ai_chat(q)
            props = res['matchedProperties']
            self.assertGreater(len(props), 0, f"Failed to return properties for {q}")
            for p in props:
                self.assertIn(
                    'physical',
                    p['possessionType'].lower(),
                    f"Symbolic property #{p['auctionId']} leaked into Physical query '{q}'!"
                )

    def test_04_negative_possession_and_category_exclusions(self):
        """
        Negative filters like 'not symbolic', 'without tenant', 'without litigation' must invert to Physical Only,
        and 'exclude industrial' must remove Industrial properties.
        """
        for q in ['not symbolic property', 'properties without tenant', 'without litigation', 'avoid symbolic possession']:
            res = handle_ai_chat(q)
            self.assertIn('Physical Only', " ".join(res.get('activeFilters', [])), f"Failed negative inversion for '{q}'")
            for p in res['matchedProperties']:
                self.assertIn('physical', p['possessionType'].lower())

        res_not_phys = handle_ai_chat('not physical possession')
        self.assertIn('Symbolic Only', " ".join(res_not_phys.get('activeFilters', [])))
        for p in res_not_phys['matchedProperties']:
            self.assertNotIn('physical', p['possessionType'].lower())

        res_ex_ind = handle_ai_chat('properties in Daskroi exclude industrial')
        self.assertIn('No Industrial', " ".join(res_ex_ind.get('activeFilters', [])))
        for p in res_ex_ind['matchedProperties']:
            self.assertNotEqual(p['assetCategory'].lower(), 'industrial')

    def test_05_bank_abbreviations_and_multi_bank_or_queries(self):
        """
        Bank abbreviations ('BoB', 'PNB', 'UBOI', 'Canara', 'DRT') must map to full bank names in DB
        and support multi-bank OR queries ('BoB or PNB properties').
        """
        bob_res = handle_ai_chat('Show me BoB properties')
        expected_bob = Property.objects.filter(bank__icontains='bank of baroda').count()
        self.assertEqual(bob_res['matchedCount'], expected_bob, "'BoB properties' should match all Bank of Baroda properties!")
        for p in bob_res['matchedProperties']:
            self.assertIn('bank of baroda', p['bank'].lower())

        pnb_res = handle_ai_chat('PNB auctions in Ahmedabad')
        self.assertGreater(pnb_res['matchedCount'], 0, "'PNB auctions' returned 0 strict matches!")
        for p in pnb_res['matchedProperties']:
            self.assertIn('punjab national bank', p['bank'].lower())

        uboi_res = handle_ai_chat('UBOI properties')
        expected_uboi = Property.objects.filter(bank__icontains='union bank').count()
        self.assertEqual(uboi_res['matchedCount'], expected_uboi, "'UBOI properties' should match all Union Bank of India properties!")

        multi_bank = handle_ai_chat('BoB or PNB or Union Bank properties')
        self.assertGreaterEqual(multi_bank['matchedCount'], 9)
        for p in multi_bank['matchedProperties']:
            b_low = p['bank'].lower()
            self.assertTrue('baroda' in b_low or 'punjab national' in b_low or 'union bank' in b_low)

    def test_06_multi_locality_concatenated_and_fuzzy_typos(self):
        """
        Multi-locality OR queries ('Paldi, Vatva or Nikol'), concatenated 'inPaldi', and fuzzy typos ('navrngpura', 'bopall').
        """
        locs, _ = detect_localities_multi('properties in gota, bopal or nikol')
        self.assertEqual(set(locs), {'gota', 'bopal', 'nikol'})

        locs_concat, _ = detect_localities_multi('flat inPaldi')
        self.assertIn('paldi', locs_concat)

        locs_fuzzy, typos = detect_localities_multi('flats in navrngpura or bopall')
        self.assertIn('navrangpura', locs_fuzzy)
        self.assertIn('bopal', locs_fuzzy)
        self.assertGreaterEqual(len(typos), 2)

        res = handle_ai_chat('properties in Paldi, Vatva or Nikol')
        self.assertGreater(res['matchedCount'], 3)

    def test_07_budget_ranges_emd_caps_and_cheapest_superlative_fix(self):
        """
        Verify budget range parser ('between 20L and 50L'), EMD cap ('EMD under 2L'),
        and ensure 'cheapest' does NOT falsely trigger the ₹35L 'cheap' cap!
        """
        # 1. 'cheapest' must NOT return a budget cap of 35L
        b_cheapest = parse_user_budget('cheapest property in Paldi')
        self.assertIsNone(b_cheapest, "'cheapest' falsely triggered the ₹35L 'cheap' budget cap!")

        # Verify 'cheapest property in Paldi' actually finds #891198 (₹78L) without relaxing!
        res_paldi_cheapest = handle_ai_chat('cheapest property in Paldi')
        self.assertGreater(res_paldi_cheapest['matchedCount'], 0)
        self.assertFalse(res_paldi_cheapest['isRelaxed'])
        self.assertEqual(res_paldi_cheapest['matchedProperties'][0]['auctionId'], '891198')

        # 2. 'cheap / sasta' without superlative DOES return 35L cap
        b_cheap = parse_user_budget('cheap flat in Vatva')
        self.assertIsNotNone(b_cheap)
        self.assertEqual(b_cheap['max'], 3500000)

        # 3. Range query: physical properties between 20L and 50L
        res_range = handle_ai_chat('physical properties between 20L and 50L')
        self.assertGreater(res_range['matchedCount'], 0)
        for p in res_range['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())
            clean_p = float(str(p['reservePrice']).replace('₹', '').replace(',', '').strip())
            self.assertGreaterEqual(clean_p, 2000000)
            self.assertLessEqual(clean_p, 5000000)

        # 4. EMD cap query: properties with EMD under 2 lakhs
        res_emd = handle_ai_chat('properties with EMD under 2 lakhs')
        self.assertGreater(res_emd['matchedCount'], 0)
        for p in res_emd['matchedProperties']:
            clean_p = float(str(p['reservePrice']).replace('₹', '').replace(',', '').strip())
            self.assertLessEqual(clean_p, 2000000)

    def test_08_area_thresholds_and_no_history_hijack(self):
        """
        Asking 'Show me flats above 1000 sq ft' after viewing #891198 in history must NOT hijack the query into #891198's dossier!
        """
        history = [
            {'role': 'user', 'text': 'tell me about #891198', 'auctionIds': ['891198']},
            {'role': 'assistant', 'text': 'Comprehensive Property Dossier: Auction #891198', 'auctionIds': ['891198']}
        ]
        res = handle_ai_chat('Show me flats above 1000 sq ft in Ahmedabad', history=history)
        self.assertNotIn('Comprehensive Property Dossier: Auction #891198', res['reply'])
        self.assertGreater(res['matchedCount'], 1)
        for p in res['matchedProperties']:
            prop_obj = Property.objects.get(auction_id=p['auctionId'])
            ocr = extract_notice_ocr_insights(prop_obj)
            self.assertGreaterEqual(ocr['sq_ft'], 1000)

    def test_09_complex_five_constraint_intersection(self):
        """Test 5 simultaneous constraints: Bank + Possession + Category + Locality + Budget."""
        res1 = handle_ai_chat('BoB or PNB physical residential flat in Paldi or Vatva under 1 Cr')
        self.assertGreaterEqual(res1['matchedCount'], 1)
        self.assertFalse(res1['isRelaxed'])
        matched_ids = [p['auctionId'] for p in res1['matchedProperties']]
        self.assertIn('891198', matched_ids)

        res2 = handle_ai_chat('UBOI or PNB physical residential flat in Paldi or Daskroi under 1 Cr')
        self.assertGreaterEqual(res2['matchedCount'], 1)
        self.assertFalse(res2['isRelaxed'])

    def test_10_zero_match_smart_near_miss_relaxation_and_diagnosis(self):
        """
        When an impossible multi-constraint query returns 0 strict matches ('Physical bungalow in Paldi under 5 Lakhs'),
        it must trigger Smart Near-Miss Relaxation, explain the bottleneck, and preserve Physical Possession in recommendations.
        """
        res = handle_ai_chat('Physical possession bungalow in Paldi under 5 Lakhs')
        self.assertEqual(res['matchedCount'], 0)
        self.assertTrue(res['isRelaxed'])
        self.assertIn('Smart Near-Miss Relaxation', res['reply'])
        self.assertGreater(len(res['matchedProperties']), 0)
        for p in res['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())

    def test_11_specific_asset_dossiers_comparisons_roi_and_inquiries(self):
        """
        Specific eAuction IDs (#891198, #903008, #902190) must work for single dossiers,
        side-by-side comparisons, ROI matrices, and officer WhatsApp inquiry packs.
        """
        # 1. Single-property dossier
        res_dos = handle_ai_chat('Tell me about #891198')
        self.assertIn('Comprehensive Property Dossier: Auction #891198', res_dos['reply'])
        self.assertIn('114.97 sq.m', res_dos['reply'])
        self.assertEqual(len(res_dos['matchedProperties']), 1)
        self.assertEqual(res_dos['matchedProperties'][0]['auctionId'], '891198')

        # 2. Side-by-side comparison (#891198 vs #903008)
        res_cmp = handle_ai_chat('Compare #891198 and #903008')
        self.assertIn('Side-by-Side Auction Comparison: #891198 vs. #903008', res_cmp['reply'])
        self.assertEqual(len(res_cmp['matchedProperties']), 2)

        # 3. Officer WhatsApp & Email Inquiry Pack
        res_inq = handle_ai_chat('Draft officer inquiry for #891198')
        self.assertIn('Automated Bank Officer Inquiry Pack: Auction #891198', res_inq['reply'])
        self.assertIn('https://wa.me/919897521016', res_inq['reply'])

        # 4. Proptech ROI & Rental Yield Matrix
        res_roi = handle_ai_chat('Show ROI and rental yield for physical properties')
        self.assertIn('Proptech Valuation, Rental Yield & ROI Matrix', res_roi['reply'])

    def test_12_multi_turn_conversational_pronoun_and_ordinal_resolution(self):
        """
        Follow-up queries like 'tell me about the second one' or 'draft whatsapp inquiry for the first one'
        must resolve against the previous turn's auctionIds.
        """
        history = [
            {
                'role': 'assistant',
                'text': 'Matched #891198 and #903008',
                'auctionIds': ['891198', '903008']
            }
        ]
        res_second = handle_ai_chat('Tell me more about the second one', history=history)
        self.assertIn('Comprehensive Property Dossier: Auction #903008', res_second['reply'])

        res_first_inq = handle_ai_chat('Draft whatsapp inquiry for the first one', history=history)
        self.assertIn('Automated Bank Officer Inquiry Pack: Auction #891198', res_first_inq['reply'])

    def test_13_sarfaesi_legal_tax_loan_and_procedural_guides(self):
        """
        Verify all specialized SARFAESI legal, tax, home loan, EMD, encumbrance, and bidding guides,
        including priority over possession keywords ('How to bid on a physical possession property?').
        """
        # 1. EMD Guide (Quick Prompt Chip)
        res_emd = handle_ai_chat('How do I submit the 10% EMD?')
        self.assertIn('10% Earnest Money Deposit (EMD)', res_emd['reply'])
        self.assertEqual(len(res_emd['matchedProperties']), 0)

        # 2. Bidding procedure with 'physical possession' in question must NOT get hijacked by property search
        res_bid = handle_ai_chat('How to bid on a physical possession property?')
        self.assertIn('Step-by-Step SARFAESI E-Auction & H1 Bidding Guide', res_bid['reply'])

        # 3. Home Loan / Mortgage on Auction Property
        res_loan = handle_ai_chat('Can I get a home loan on a bank auction property?')
        self.assertIn('Rule 9(4)', res_loan['reply'])
        self.assertIn('Home Loan', res_loan['reply'])

        # 4. Stamp Duty, Female 0% Registration & 1% TDS under Sec 194-IA
        res_tax = handle_ai_chat('How to calculate stamp duty and 1% TDS above 50L under Sec 194-IA?')
        self.assertIn('194-IA', res_tax['reply'])
        self.assertIn('4.9%', res_tax['reply'])
        self.assertIn('Female Buyers', res_tax['reply'])

        # 5. Encumbrances, Society Dues & Sec 26E
        res_enc = handle_ai_chat('Who pays pending society maintenance dues and AMC property tax?')
        self.assertIn('26E', res_enc['reply'])
        self.assertIn('Tenement Number', res_enc['reply'])

        # 6. Borrower DRT Stay & Amended Sec 13(8) Right of Redemption
        res_drt = handle_ai_chat('What happens if borrower files DRT stay or tries to redeem under Sec 13(8)?')
        self.assertIn('13(8)', res_drt['reply'])
        self.assertIn('Celir LLP', res_drt['reply'])

    def test_14_api_chat_http_endpoint_accepts_message_and_query(self):
        """Verify POST /api/chat works with both 'message' and 'query' JSON payloads."""
        r1 = self.client.post('/api/chat', data={'message': 'BoB properties'}, content_type='application/json')
        self.assertEqual(r1.status_code, 200)
        d1 = r1.json()
        self.assertTrue(d1['success'])
        expected_bob = Property.objects.filter(bank__icontains='bank of baroda').count()
        self.assertEqual(d1['matchedCount'], expected_bob)

        r2 = self.client.post('/api/chat', data={'query': 'Compare #891198 and #903008'}, content_type='application/json')
        self.assertEqual(r2.status_code, 200)
        d2 = r2.json()
        self.assertTrue(d2['success'])
        self.assertIn('Side-by-Side Auction Comparison', d2['reply'])

    def test_15_conversational_advisory_and_exact_count_queries(self):
        """
        Verify conversational advisory & exact count queries:
        1) 'in which place i should buy property' -> Micro-Market Investment Advisory across 3 Ahmedabad corridors with 0 unsolicited cards
        2) 'give me 2 phicical' -> Typo 'phicical'->'physical' + strictly 2 Physical Possession property cards
        3) 'whcih property you will prefere give me one' -> Typos 'whcih'->'which', 'prefere'->'prefer' + CIO #1 Conviction Pick (1 card)
        """
        # 1. Location / Micro-Market Investment Advisory (0 unsolicited cards)
        res_loc = handle_ai_chat('in which place i should buy property')
        self.assertIn('Ahmedabad Micro-Market Investment Advisory', res_loc['reply'])
        self.assertIn('Prime West & Central', res_loc['reply'])
        self.assertIn('High-Yield East & North', res_loc['reply'])
        self.assertIn('Value & Industrial Belt', res_loc['reply'])
        self.assertIn('MICRO-MARKET LOCATION ADVISORY', res_loc['thinking'])
        self.assertEqual(len(res_loc['matchedProperties']), 0, "Strategic location advisory should not dump unsolicited property cards")

        # 2. Exact Count + Typo 'phicical' ('give me 2 phicical')
        res_two = handle_ai_chat('give me 2 phicical')
        self.assertEqual(len(res_two['matchedProperties']), 2, "Must return strictly 2 property cards when user asks 'give me 2 phicical'")
        self.assertIn('"phicical" → "physical"', res_two['thinking'])
        self.assertIn('strictly capping output cards to 2', res_two['thinking'])
        for p in res_two['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())

        # 3. Multi-turn CIO Single-Property Conviction Pick ('whcih property you will prefere give me one')
        history = [
            {
                'role': 'user',
                'text': 'give me 2 phicical'
            },
            {
                'role': 'assistant',
                'text': res_two['reply'],
                'auctionIds': [p['auctionId'] for p in res_two['matchedProperties']]
            }
        ]
        res_pref = handle_ai_chat('whcih property you will prefere give me one', history=history)
        self.assertEqual(len(res_pref['matchedProperties']), 1, "Must return strictly 1 property card when user asks 'whcih property you will prefere give me one'")
        self.assertIn('My #1 Personal Conviction Pick: Auction #891198', res_pref['reply'])
        self.assertIn('Why #891198 Beats Runner-Up #903008', res_pref['reply'])
        self.assertIn('"whcih" → "which"', res_pref['thinking'])
        self.assertIn('"prefere" → "prefer"', res_pref['thinking'])
        self.assertIn('CIO SINGLE-ASSET CONVICTION PICK', res_pref['thinking'])

    def test_16_catalog_meta_area_bank_and_inventory_zero_cards(self):
        """
        Verify catalog-meta & conversational questions ('in which area you have property',
        'which banks do you have', 'how many properties do you have', 'i want to buy a property')
        return mature structured breakdowns and strictly 0 unsolicited property cards.
        """
        # 1. Area Coverage Query ('in which area you have property')
        res_area = handle_ai_chat('in which area you have property')
        self.assertIn('Ahmedabad Areas & Micro-Markets Covered', res_area['reply'])
        self.assertIn('Paldi / Ellisbridge', res_area['reply'])
        self.assertIn('Vatva / Narol', res_area['reply'])
        self.assertEqual(len(res_area['matchedProperties']), 0, "'in which area you have property' must NOT attach property cards")

        # 2. Filtered Area Coverage ('in which area you have physical property')
        res_phys_area = handle_ai_chat('in which area you have physical property')
        self.assertIn('Ahmedabad Areas & Micro-Markets Covered', res_phys_area['reply'])
        phys_cnt = Property.objects.filter(possession_type__icontains='physical').count()
        self.assertIn(f'{phys_cnt} verified bank auction properties', res_phys_area['reply'])
        self.assertEqual(len(res_phys_area['matchedProperties']), 0)

        # 3. Bank Coverage Query ('which banks do you have')
        res_banks = handle_ai_chat('which banks do you have')
        self.assertIn('Lending Banks & Financial Institutions in Our Catalog', res_banks['reply'])
        self.assertIn('Bank of Baroda', res_banks['reply'])
        self.assertEqual(len(res_banks['matchedProperties']), 0)

        # 4. Inventory / Count Summary ('how many properties do you have')
        res_inv = handle_ai_chat('how many properties do you have')
        self.assertIn('Live Auction Catalog Breakdown', res_inv['reply'])
        self.assertIn('52 verified bank auction properties', res_inv['reply'])
        self.assertEqual(len(res_inv['matchedProperties']), 0)

        # 5. Open-ended Unfiltered Buy Intent ('i want to buy a property')
        res_open = handle_ai_chat('i want to buy a property')
        self.assertIn("Let's Narrow Down the Right Property for You", res_open['reply'])
        self.assertEqual(len(res_open['matchedProperties']), 0)

    def test_17_negative_avoid_area_and_nuanced_advisory_queries(self):
        """
        Verify negative/cautionary location & risk queries ('in which area i should not buy property',
        'where should i not buy', 'which area to avoid') never trigger CATALOG AREA COVERAGE QUERY
        and instead explain which areas & property types to avoid with 0 unsolicited property cards.
        """
        for q in [
            'in which area i should not buy property',
            'where should i not buy property',
            'which area to avoid in ahmedabad',
            'what to avoid in bank auction'
        ]:
            res = handle_ai_chat(q)
            self.assertIn('CAUTIONARY / RISK & AVOIDANCE ADVISORY', res['thinking'], f"Failed intent for: {q}")
            self.assertNotIn('CATALOG AREA COVERAGE QUERY', res['thinking'], f"Misclassified as area coverage for: {q}")
            self.assertIn('Avoid', res['reply'], f"Missing avoidance guidance for: {q}")
            self.assertIn('Symbolic Possession', res['reply'], f"Missing Symbolic risk warning for: {q}")
            self.assertEqual(len(res['matchedProperties']), 0, f"Should attach 0 unsolicited cards for: {q}")

    def test_18_smart_db_consultation_implicit_goals_and_relational_filters(self):
        """
        Verify the upgraded smart DB-grounded LLM consultation, implicit buyer goal reasoning,
        relational DB column queries, filtered inventory counts, and smart follow-up narrowing questions:
        1. Broad budget consultation ('i have 40 lakhs what should i buy') checks DB feasibility,
           reports exact count + Physical/Symbolic split, and asks targeted clarifying questions (0 cards).
        2. Implicit family/peaceful goal ('flat for my family in a peaceful area with no legal headache')
           automatically enforces Physical Possession Only & Residential, excludes Industrial, and appends
           a smart narrowing question based on the remaining matched DB pool.
        3. Relational DB column queries ('show properties where loan is available', 'highest discount',
           and lookup by official bank_property_code).
        4. Filtered DB inventory count ('how many physical properties do you have in paldi').
        """
        # 1. Broad budget consultation -> checks DB first & asks smart clarifying questions (0 cards)
        res_budget_consult = handle_ai_chat('i have 40 lakhs what should i buy')
        self.assertIn("Under ₹40 Lakhs", res_budget_consult['reply'])
        self.assertIn("Physical Possession", res_budget_consult['reply'])
        self.assertIn("narrow", res_budget_consult['reply'].lower())
        self.assertEqual(len(res_budget_consult['matchedProperties']), 0)

        # 2. Implicit family + peaceful + no legal headache -> enforces Physical Only & Residential
        res_family = handle_ai_chat('i want a flat for my family in a peaceful area with no legal headache')
        self.assertGreater(len(res_family['matchedProperties']), 0)
        for p in res_family['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())
            self.assertNotEqual(p['assetCategory'], 'Industrial')
        self.assertIn('Physical Only', " ".join(res_family.get('activeFilters', [])))
        self.assertIn('Advisor Follow-Up', res_family['reply'])

        # 3. Relational DB column filter: Bank Loan Eligible ('show properties where loan is available')
        res_loan = handle_ai_chat('show properties where loan is available')
        self.assertGreater(len(res_loan['matchedProperties']), 0)
        self.assertIn('Bank Finance Eligible', " ".join(res_loan.get('activeFilters', [])))

        # 4. Relational DB column sort: Highest Discount ('show property with highest discount')
        res_disc = handle_ai_chat('show property with highest discount')
        self.assertGreater(len(res_disc['matchedProperties']), 0)
        self.assertIn('Highest Market Discount First', " ".join(res_disc.get('activeFilters', [])))

        # 5. Direct relational lookup by official bank_property_code
        sample_prop = Property.objects.exclude(bank_property_code='').first()
        self.assertIsNotNone(sample_prop)
        res_code = handle_ai_chat(f"tell me about {sample_prop.bank_property_code}")
        self.assertEqual(len(res_code['matchedProperties']), 1)
        self.assertEqual(str(res_code['matchedProperties'][0]['auctionId']), str(sample_prop.auction_id))
        self.assertIn(sample_prop.bank_property_code, res_code['reply'])

        # 6. Filtered DB inventory count ('how many physical properties do you have in paldi')
        res_filt_inv = handle_ai_chat('how many physical properties do you have in paldi')
        self.assertIn('matching **Possession: Physical Only, Locality: Paldi**', res_filt_inv['reply'])
        self.assertIn('#891198', res_filt_inv['reply'])
        self.assertEqual(len(res_filt_inv['matchedProperties']), 0)

    def test_19_human_natural_negations_hinglish_and_kabja_phrasing(self):
        """
        Verify realistic human phrasing including multi-word negations ('i dont want symbolic',
        'dont show me symbolic'), Hinglish ('bina lafda wala ready kabja makan',
        'kaha pe property nahi lena chahiye', 'kitne property hai'):
        """
        # 1. Multi-word negation: 'i dont want symbolic property give me key in hand'
        for q in [
            'i dont want symbolic property give me key in hand',
            'dont show me symbolic or court case property',
            'do not give any symbolic possession'
        ]:
            res = handle_ai_chat(q)
            self.assertGreater(len(res['matchedProperties']), 0, f"No matches for: {q}")
            for p in res['matchedProperties']:
                self.assertIn('physical', p['possessionType'].lower(), f"Symbolic leaked into '{q}': #{p['auctionId']}")

        # 2. Hinglish risk-free residential query: 'bina lafda wala ready kabja makan dikhao'
        res_hinglish_phys = handle_ai_chat('bina lafda wala ready kabja makan dikhao')
        self.assertGreater(len(res_hinglish_phys['matchedProperties']), 0)
        for p in res_hinglish_phys['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())
            self.assertEqual(p['assetCategory'], 'Residential')

        # 3. Hinglish cautionary query: 'kaha pe property nahi lena chahiye'
        res_hinglish_avoid = handle_ai_chat('kaha pe property nahi lena chahiye')
        self.assertIn('CAUTIONARY / RISK & AVOIDANCE ADVISORY', res_hinglish_avoid['thinking'])
        self.assertEqual(len(res_hinglish_avoid['matchedProperties']), 0)

        # 4. Hinglish inventory count: 'kitne property hai aapke paas'
        res_hinglish_cnt = handle_ai_chat('kitne property hai aapke paas')
        self.assertIn('Live Auction Catalog Breakdown', res_hinglish_cnt['reply'])
        self.assertEqual(len(res_hinglish_cnt['matchedProperties']), 0)

    def test_20_human_area_vs_area_head_to_head_comparison(self):
        """
        Verify human comparative micro-market queries ('is nikol better than vatva for buying flat?',
        'compare paldi and chandkheda which area is better') generate a live DB Micro-Market Comparison
        table with 0 unsolicited cards.
        """
        res_comp1 = handle_ai_chat('is nikol better than vatva for buying flat?')
        self.assertIn('MICRO-MARKET HEAD-TO-HEAD COMPARISON', res_comp1['thinking'])
        self.assertIn('Micro-Market Comparison: Nikol vs. Vatva', res_comp1['reply'])
        self.assertIn('Advisor Verdict', res_comp1['reply'])
        self.assertEqual(len(res_comp1['matchedProperties']), 0)

        res_comp2 = handle_ai_chat('compare paldi and chandkheda which area is better')
        self.assertIn('Micro-Market Comparison: Paldi vs. Chandkheda', res_comp2['reply'])
        self.assertEqual(len(res_comp2['matchedProperties']), 0)

    def test_21_human_custom_downpayment_day1_cash_and_stamp_duty_calculator(self):
        """
        Verify custom rupee payment & down-payment questions ('if i buy a 40 lakh property how much money do i need on day 1',
        'calculate payment for 60 lakh property') compute exact 10% EMD, 15% 24h top-up, 25% Day-1 cash,
        75% 15-day balance, 4.9% Female vs 5.9% Male Gujarat Stamp Duty, and 1% TDS Sec 194-IA.
        """
        # Under 50L (Exempt from 1% TDS)
        res_40l = handle_ai_chat('if i buy a 40 lakh property how much money do i need on day 1')
        self.assertIn('Custom SARFAESI Payment, Down-Payment & Gujarat Tax Calculator', res_40l['reply'])
        self.assertIn('₹4,00,000', res_40l['reply'])   # 10% EMD
        self.assertIn('₹6,00,000', res_40l['reply'])   # 15% 24h Top-Up
        self.assertIn('₹10,00,000', res_40l['reply'])  # 25% Day-1 Cash
        self.assertIn('₹30,00,000', res_40l['reply'])  # 75% Balance
        self.assertIn('₹1,96,000', res_40l['reply'])   # 4.9% Female Stamp Duty
        self.assertIn('Exempt < ₹50L', res_40l['reply'])

        # 60L (>= 50L -> Mandatory 1% TDS = ₹60,000)
        res_60l = handle_ai_chat('calculate payment and cost for 60 lakh property')
        self.assertIn('₹15,00,000', res_60l['reply'])  # 25% Day-1 Cash
        self.assertIn('₹60,000', res_60l['reply'])     # 1% TDS Sec 194-IA

    def test_22_human_multi_turn_conversation_pagination_comparison_and_pool_filtering(self):
        """
        Simulate a realistic 5-turn human conversation testing:
        Turn 1: 'show me physical properties' -> returns top 3 Physical properties
        Turn 2: 'compare these two' -> compares top 2 from Turn 1 side-by-side
        Turn 3: 'which one among these is cheapest' -> isolates the single cheapest property from Turn 1's pool
        Turn 4: 'show me other options' -> paginates to unseen Physical properties excluding Turn 1's IDs
        Turn 5: 'who is the borrower and when is the auction for the first one' -> full dossier with Borrower & Auction Date
        """
        # Turn 1
        t1 = handle_ai_chat('show me physical properties')
        t1_ids = [str(p['auctionId']) for p in t1['matchedProperties']]
        self.assertEqual(len(t1_ids), 3)

        history_t1 = [
            {'role': 'user', 'text': 'show me physical properties'},
            {'role': 'assistant', 'text': t1['reply'], 'auctionIds': t1_ids}
        ]

        # Turn 2: 'compare these two'
        t2 = handle_ai_chat('compare these two', history=history_t1)
        self.assertIn(f"Side-by-Side Auction Comparison: #{t1_ids[0]} vs. #{t1_ids[1]}", t2['reply'])

        # Turn 3: 'which one among these is cheapest'
        t3 = handle_ai_chat('which one among these is cheapest', history=history_t1)
        self.assertEqual(len(t3['matchedProperties']), 1)
        self.assertIn(str(t3['matchedProperties'][0]['auctionId']), t1_ids)
        # Verify it is indeed the lowest reserve price among t1's 3 properties
        t1_prices = [float(str(p['reservePrice']).replace('₹', '').replace(',', '')) for p in t1['matchedProperties']]
        t3_price = float(str(t3['matchedProperties'][0]['reservePrice']).replace('₹', '').replace(',', ''))
        self.assertAlmostEqual(t3_price, min(t1_prices), places=0)

        # Turn 4: 'show me other options' (must exclude t1_ids and still be Physical Only!)
        t4 = handle_ai_chat('show me other options', history=history_t1)
        t4_ids = [str(p['auctionId']) for p in t4['matchedProperties']]
        self.assertGreater(len(t4_ids), 0)
        for aid in t4_ids:
            self.assertNotIn(aid, t1_ids, f"Previously shown property #{aid} repeated on 'show me other options'!")
        for p in t4['matchedProperties']:
            self.assertIn('physical', p['possessionType'].lower())

        # Turn 5: 'who is the borrower and when is the auction for the first one'
        history_t4 = history_t1 + [
            {'role': 'user', 'text': 'show me other options'},
            {'role': 'assistant', 'text': t4['reply'], 'auctionIds': t4_ids}
        ]
        t5 = handle_ai_chat('who is the borrower and when is the auction for the first one', history=history_t4)
        self.assertEqual(len(t5['matchedProperties']), 1)
        self.assertEqual(str(t5['matchedProperties'][0]['auctionId']), t4_ids[0])
        self.assertIn('Borrower', t5['reply'])
        self.assertIn('Auction Date', t5['reply'])

    def test_23_out_of_coverage_cities_vadodara_surat_mumbai_zero_cards(self):
        """
        Asking for properties in Vadodara (Baroda), Surat, Rajkot, Gandhinagar, Mumbai, Delhi, or Dubai
        must NOT return Ahmedabad property cards pretending they are in Vadodara/Surat, and must NOT
        fuzzy-match 'baroda' to 'naroda' or 'anand' to 'sanand'.
        Instead, it must return 0 property cards, state clearly that our 52-property catalog covers
        Ahmedabad only, and recommend the closest Ahmedabad highway/expressway corridor.
        """
        for q, expected_city in [
            ('do you have property in vadodara', 'Vadodara (Baroda)'),
            ('show me flat in baroda under 40 lakhs', 'Vadodara (Baroda)'),
            ('physical property in surat', 'Surat'),
            ('auction properties in rajkot', 'Rajkot'),
            ('2 bhk flat in gandhinagar', 'Gandhinagar / GIFT City'),
            ('property in anand or nadiad', 'Anand / Nadiad'),
            ('show me property in mumbai', 'Mumbai / Maharashtra'),
            ('flats in dubai', 'Bangalore / Hyderabad / Chennai / Other Metro'),
        ]:
            res = handle_ai_chat(q)
            self.assertEqual(res['matchedCount'], 0, f"Out-of-coverage city query '{q}' should have matchedCount=0!")
            self.assertEqual(len(res['matchedProperties']), 0, f"Out-of-coverage city query '{q}' must attach 0 property cards!")
            self.assertIn('OUT-OF-COVERAGE GEOGRAPHY QUERY', res['thinking'], f"Missing geography guardrail thinking for '{q}'")
            self.assertIn('0 bank auction properties', res['reply'])
            self.assertIn('Ahmedabad', res['reply'])
            self.assertIn(expected_city, res['reply'])

    def test_24_stupid_random_off_topic_and_impossible_budget_queries(self):
        """
        Verify 'stupid', impossible, movable-asset, and random off-topic questions:
        1. Impossible budgets ('flat in 500 rupees', 'property under 10000 rs', 'free property', 'flat under 1 lakh')
           or impossible features ('50 BHK palace', 'zero down payment pay after 10 years') must return 0 cards
           and explain the statutory SARFAESI reserve price floor & rules.
        2. Movable asset auctions ('car auction', 'gold auction', 'iphone auction') and random off-topic questions
           ('what is the weather today', 'who won the cricket match', 'tell me a joke', 'how to cook biryani', 'asdfghjkl')
           must return 0 property cards and politely explain our Ahmedabad immovable SARFAESI scope.
        """
        # 1. Impossible / absurdly low budgets & features
        for q in [
            'show me flat in 500 rupees',
            'property under 10000 rs',
            'i want a free property without money',
            'flat under 50 thousand',
            'give me 50 bhk palace in ahmedabad',
            'can i buy with zero down payment and pay after 10 years',
        ]:
            res = handle_ai_chat(q)
            self.assertEqual(res['matchedCount'], 0, f"Impossible query '{q}' should have matchedCount=0")
            self.assertEqual(len(res['matchedProperties']), 0, f"Impossible query '{q}' must attach 0 cards")
            self.assertIn('UNREALISTIC BUDGET / CONSTRAINT VALIDATION', res['thinking'], f"Failed guardrail for '{q}'")
            self.assertIn('₹1,89,400', res['reply'], f"Should cite actual DB minimum reserve price for '{q}'")

        # 2. Movable assets, random off-topic & gibberish queries
        for q in [
            'do you have car auction or bike auction',
            'gold auction in bank',
            'who won the ipl cricket match yesterday',
            'what is the weather today',
            'tell me a joke',
            'how to cook chicken biryani',
            'asdfghjkl qwertyuiop',
        ]:
            res = handle_ai_chat(q)
            self.assertEqual(res['matchedCount'], 0, f"Off-topic query '{q}' should have matchedCount=0")
            self.assertEqual(len(res['matchedProperties']), 0, f"Off-topic query '{q}' must attach 0 cards")
            self.assertIn('OFF-TOPIC / NON-REAL-ESTATE QUERY GUARDRAIL', res['thinking'], f"Failed off-topic guardrail for '{q}'")
            self.assertIn('Ahmedabad', res['reply'])

    def test_25_auction_urgency_timeline_filter_and_serialization(self):
        """Verify ?auction_days=2 and ?auction_days=5 API filtering and urgency fields in serializer."""
        # Test v1 endpoint with ?auction_days=2
        res2 = self.client.get('/api/v1/properties/?auction_days=2')
        self.assertEqual(res2.status_code, 200)
        data2 = res2.json()
        self.assertTrue(data2.get('success'))
        self.assertGreaterEqual(data2.get('total', 0), 2)
        for p in data2.get('data', []):
            self.assertIsNotNone(p.get('daysUntilAuction'))
            self.assertLessEqual(p.get('daysUntilAuction'), 2)
            self.assertIn(p.get('auctionUrgency'), ['TODAY', 'URGENT_2D'])
            self.assertTrue(len(p.get('auctionUrgencyLabel')) > 0)

        # Test v0 legacy endpoint with ?auction_days=2
        res_leg = self.client.get('/api/properties?auction_days=2')
        self.assertEqual(res_leg.status_code, 200)
        self.assertGreaterEqual(len(res_leg.json().get('data', [])), 2)

        # Test ?auction_days=5
        res5 = self.client.get('/api/v1/properties/?auction_days=5')
        self.assertEqual(res5.status_code, 200)
        data5 = res5.json()
        self.assertTrue(data5.get('success'))
        self.assertGreaterEqual(data5.get('total', 0), 4)
        for p in data5.get('data', []):
            self.assertIsNotNone(p.get('daysUntilAuction'))
            self.assertLessEqual(p.get('daysUntilAuction'), 5)

    def test_26_meta_view_auction_timeline_counts(self):
        """Verify MetaView provides accurate auctionTimelineCounts for 2, 5, and 7 day urgency windows."""
        res = self.client.get('/api/v1/meta/')
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data.get('success'))
        timeline = data.get('auctionTimelineCounts', {})
        self.assertIn('in2Days', timeline)
        self.assertIn('in5Days', timeline)
        self.assertIn('in7Days', timeline)
        self.assertGreaterEqual(timeline['in2Days'], 2)
        self.assertGreaterEqual(timeline['in5Days'], timeline['in2Days'])
        self.assertGreaterEqual(timeline['in7Days'], timeline['in5Days'])

    def test_27_nana_chiloda_zero_match_locality_count_and_dynamic_localities(self):
        """
        Verify queries like 'how manu property you have in nana chiloda give me count':
        1. Auto-corrects 'manu' -> 'many', recognizes 'nana chiloda' and 'give me count'.
        2. Checks the database properly and reports 'Property Count in Nana Chiloda: **0 Properties**' / 'Count: 0'
           with 0 property cards (never falling back to all 52 properties or generic narrowing prompt).
        3. Recommends closest available North-East Ahmedabad areas (Naroda, Nikol, Odhav, Dahegam, Chandkheda).
        4. Also works for dynamic unlisted localities ('how many property you have in shantipura give me count')
           and for localities that DO have properties ('how manu property you have in nikol give me count').
        """
        # 1. Exact user query: 'how manu property you have in nana chiloda give me count'
        res_nc = handle_ai_chat('how manu property you have in nana chiloda give me count')
        self.assertEqual(res_nc['matchedCount'], 0)
        self.assertEqual(len(res_nc['matchedProperties']), 0)
        self.assertIn('Property Count in Nana Chiloda: **0 Properties**', res_nc['reply'])
        self.assertIn('Count: 0', res_nc['reply'])
        self.assertIn('Naroda', res_nc['reply'])
        self.assertIn('Nikol', res_nc['reply'])
        self.assertNotIn("Let's Narrow Down the Right Property for You", res_nc['reply'])

        # 2. Direct search in a 0-match Ahmedabad locality ('show me properties in nana chiloda' & 'nana childo property')
        for q_nc in ['show me properties in nana chiloda', 'nana childo property', 'mota childo flat']:
            res_nc_search = handle_ai_chat(q_nc)
            self.assertEqual(res_nc_search['matchedCount'], 0, f"Expected 0 matchedCount for '{q_nc}'")
            self.assertEqual(len(res_nc_search['matchedProperties']), 0, f"Expected 0 cards for '{q_nc}'")
            self.assertIn('0 bank auction properties listed in', res_nc_search['reply'])
            self.assertIn('Chiloda', res_nc_search['reply'])
            self.assertNotIn("Let's Narrow Down the Right Property for You", res_nc_search['reply'])

        # 3. Dynamic unlisted locality count & prepositionless query ('how many property you have in shantipura give me count' & 'khodiyar nagar property')
        res_dyn = handle_ai_chat('how many property you have in shantipura give me count')
        self.assertEqual(res_dyn['matchedCount'], 0)
        self.assertEqual(len(res_dyn['matchedProperties']), 0)
        self.assertIn('Property Count in Shantipura: **0 Properties**', res_dyn['reply'])

        res_prepless = handle_ai_chat('khodiyar nagar property')
        self.assertEqual(res_prepless['matchedCount'], 0)
        self.assertEqual(len(res_prepless['matchedProperties']), 0)
        self.assertIn('0 bank auction properties listed in Khodiyar Nagar', res_prepless['reply'])

        # 4. Locality count query where properties DO exist ('how manu property you have in nikol give me count')
        res_nikol = handle_ai_chat('how manu property you have in nikol give me count')
        self.assertGreater(res_nikol['matchedCount'], 0)
        self.assertEqual(len(res_nikol['matchedProperties']), 0)
        self.assertIn(f"Count: {res_nikol['matchedCount']}", res_nikol['reply'])
        self.assertIn('Locality: Nikol', res_nikol['reply'])

    def test_28_live_db_llm_training_context_semantic_nlu_and_landmarks(self):
        """
        Verify our Live Database LLM Training Knowledge Base, Landmark Corridor Mapping,
        Gujarati/Hinglish queries, and Few-Shot Trained Gemini Semantic NLU Router:
        1. build_live_db_llm_training_context() dynamically indexes all 52 properties, active localities,
           0-match localities (Nana Chiloda, Mota Chiloda, Kubernagar), and bank counts.
        2. Landmark corridor queries ('property near ahmedabad airport', 'flat near sg highway', 'property near riverfront')
           map to nearby Ahmedabad micro-markets and return verified properties.
        3. Gujarati/Hinglish count & search queries ('kubernagar ma ketla makan che', 'nikol ma ketla makan che',
           'paldi ma physical flat dikhao') are accurately parsed and grounded in the live DB.
        4. Live Gemini Semantic NLU Router accurately classifies diverse human queries into structured JSON.
        """
        import os
        kb = build_live_db_llm_training_context()
        self.assertEqual(kb['total_cnt'], 52)
        self.assertGreaterEqual(kb['phys_cnt'], 7)
        self.assertIn('Paldi:', kb['locality_inventory_text'])
        self.assertIn('Naroda:', kb['locality_inventory_text'])
        self.assertIn('Nana Chiloda', kb['zero_localities_text'])
        self.assertIn('#891198', kb['compact_catalog_text'])

        # Landmark corridor queries
        res_airport = handle_ai_chat('property near ahmedabad airport')
        self.assertGreater(res_airport['matchedCount'], 0)
        self.assertGreater(len(res_airport['matchedProperties']), 0)

        res_sgh = handle_ai_chat('flat near sg highway')
        self.assertGreater(res_sgh['matchedCount'], 0)

        res_river = handle_ai_chat('property near sabarmati riverfront')
        self.assertGreater(res_river['matchedCount'], 0)

        # Gujarati / Hinglish queries
        res_kub_guj = handle_ai_chat('in kubernagar ketla makan che')
        self.assertEqual(res_kub_guj['matchedCount'], 0)
        self.assertEqual(len(res_kub_guj['matchedProperties']), 0)
        self.assertIn('0 Properties', res_kub_guj['reply'])

        res_nik_guj = handle_ai_chat('in nikol ketla property che')
        self.assertGreater(res_nik_guj['matchedCount'], 0)
        self.assertEqual(len(res_nik_guj['matchedProperties']), 0)

        res_paldi_hing = handle_ai_chat('paldi me physical flat dikhao')
        self.assertGreater(res_paldi_hing['matchedCount'], 0)
        self.assertGreater(len(res_paldi_hing['matchedProperties']), 0)

        # Live Gemini Trained NLU Router check (when GEMINI_API_KEY is available)
        if os.environ.get('GEMINI_API_KEY'):
            os.environ['FORCE_LIVE_GEMINI'] = '1'
            try:
                nlu_nc = query_gemini_semantic_nlu('nana childo property', [])
                if nlu_nc:
                    self.assertIn('nana chiloda', [x.lower() for x in nlu_nc.get('ahmedabad_localities', [])])
                    self.assertFalse(nlu_nc.get('attach_cards', True))
            finally:
                os.environ.pop('FORCE_LIVE_GEMINI', None)
