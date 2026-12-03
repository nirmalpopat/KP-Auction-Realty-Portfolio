"""
Per-source ingestion: each portal parser turns one valid listing into a website-ready Property,
drops past-dated / out-of-region / unpriced listings, and enriches instead of duplicating.
"""
import contextlib
import io
from datetime import timedelta

from django.test import SimpleTestCase

from auctions.accuracy_engine import (
    enrich_property_title,
    extract_building_tokens,
    extract_primary_unit,
    extract_project_scheme_name,
    is_genuine_ahmedabad_auda_locality,
    is_shallow_listing_text,
    synthesize_property_title,
)
from auctions.daily_scraper import run_daily_scraping
from auctions.models import Property
from auctions.serializers import PropertySerializer
from auctions.tests.daily_scraper import run_job
from auctions.tests.helpers import ApiTestCase, make_properties
from auctions.tests.scraper_fixtures import (
    CURRENT_FORECLOSURE_HEADER,
    FUTURE,
    PAST,
    FakePortals,
    FakeResponse,
    baanknet_handler,
    baanknet_hit,
    bankeauctions_handler,
    bankeauctions_row,
    banksauctions_handler,
    banksauctions_listing,
    eauctions_card,
    eauctions_detail,
    fake_eauctions,
    findauction_card,
    findauction_detail,
    findauction_handler,
    foreclosure_handler,
    foreclosure_row,
    foreclosure_row_current,
    hecta_handler,
    hecta_row,
    link_page_handler,
)


class AhmedabadLocalityFilterTests(SimpleTestCase):

    def test_named_ahmedabad_locality_beats_town_like_building_name(self):
        self.assertTrue(is_genuine_ahmedabad_auda_locality('Flat No. B-202, Polaris Anand, Nikol, Ahmedabad'))

    def test_localities_missing_from_the_original_list_are_accepted(self):
        for title in ('Flat No. 5/1, Alay Apartment, Vastrapur, Ahmedabad', 'Flat No. E-404, Sakar Residency, Bakrol-Badrabad',
                      'Flat No. D/701, Silk Valley, Hathijan, Ahmedabad', 'Plot in Aslali, Ahmedabad'):
            self.assertTrue(is_genuine_ahmedabad_auda_locality(title), title)

    def test_out_of_region_towns_are_still_rejected(self):
        self.assertFalse(is_genuine_ahmedabad_auda_locality('Plot in Kachchh, Ahmedabad', 'Kachchh'))
        self.assertFalse(is_genuine_ahmedabad_auda_locality('Flat in Mahesana, Ahmedabad', 'Mahesana'))
        self.assertFalse(is_genuine_ahmedabad_auda_locality('Flat Property, Ahmedabad', '', 'Niyol Gam, Surat', '394315'))
        self.assertFalse(is_genuine_ahmedabad_auda_locality(
            'Land Property, Villa, Dariyapur, Ahmedabad', 'Dariyapur',
            'Residential Property Situated at Village Dariyapur, Pargana & Tehsil Najibabad'),
            'Village Dariyapur (Najibabad, Uttar Pradesh) is not Dariapur, Ahmedabad')


class UnitNumberExtractionTests(SimpleTestCase):

    def test_unit_stops_before_the_words_that_follow_it(self):
        for desc, unit in (
            ('All that piece and parcel of immovable property being Residential Flat No. H/103 on First Floor in Block No. H', 'H/103'),
            ('being at Residential Flat No. R-103 admeasuring 54.34 Sq. Mtrs of Super Built up area', 'R/103'),
            ('Flat No. K-602 having RERA carpet area containing by admeasuring 52.30 sq. mtrs', 'K/602'),
            ('Office No. 132 on 15th floor of block A', '132'),
            ('Flat No. A 304, Ganesh Apartments', 'A/304'),
        ):
            self.assertEqual(extract_primary_unit('', desc), unit, desc)

    def test_eauction_title_prefix_is_not_a_building_name(self):
        self.assertEqual(extract_building_tokens('eAuction Flat in Sanand, Ahmedabad'), set())


class ProjectTitleEnrichmentTests(SimpleTestCase):

    ADDR_5956603 = (
        'Flat No. A/102, Block A, First Floor, Shree Balaji Laxmi Aagral, Mouje Aluva, '
        'Taluka Kalol, Registration District Gandhinagar, Sub-District Kalol, Gujarat'
    )

    def test_extracts_banksauctions_style_project_between_floor_and_mouje(self):
        self.assertEqual(
            extract_project_scheme_name('Flat No. A/102, Kalol, Ahmedabad', self.ADDR_5956603),
            'Shree Balaji Laxmi Aagral',
        )

    def test_synthesized_title_includes_project_and_gandhinagar_not_ahmedabad(self):
        title = synthesize_property_title('Residential', '', self.ADDR_5956603, 'Gandhinagar')
        self.assertIn('Shree Balaji Laxmi Aagral', title)
        self.assertIn('Kalol', title)
        self.assertIn('Gandhinagar', title)
        self.assertNotIn('Ahmedabad', title)

    def test_enrich_upgrades_weak_unit_locality_stub_titles(self):
        enriched = enrich_property_title(
            'Flat No. A/102, Kalol, Ahmedabad',
            self.ADDR_5956603,
            'Gandhinagar',
            'Kalol, Gandhinagar',
        )
        self.assertEqual(enriched, 'Flat No. A/102, Shree Balaji Laxmi Aagral, Kalol, Gandhinagar')

    def test_keyword_scheme_names_still_extract(self):
        self.assertEqual(
            extract_project_scheme_name(
                'Flat No. D-402, Kali, Ahmedabad',
                'Flat No. D-402, Fourth Floor, Block D, Sanskruti Residency, Moje Kali, Ahmedabad',
            ),
            'Sanskruti Residency',
        )

    def test_rejects_sarfaesi_slug_titles_and_reads_shri_sharan(self):
        addr = (
            'Shop No. 101, Shop No. 102, First Floor, Shri Sharan, Zundal, '
            'Gandhinagar, Gandhinagar, Gandhinagar, Gujarat'
        )
        extract_project_scheme_name.cache_clear()
        self.assertTrue(is_shallow_listing_text('Sarfaesi In Gandhinagar', 'Sarfaesi in Gandhinagar. Location: Gandhinagar'))
        self.assertEqual(extract_project_scheme_name('Sarfaesi In Gandhinagar, Gandhinagar', addr), 'Shri Sharan')
        self.assertEqual(extract_project_scheme_name('Sarfaesi In Gandhinagar', 'Sarfaesi in Gandhinagar'), '')
        enriched = enrich_property_title('Sarfaesi In Gandhinagar, Gandhinagar', addr, 'Gandhinagar', 'Zundal')
        self.assertIn('Shri Sharan', enriched)
        self.assertIn('Zundal', enriched)
        self.assertNotIn('Sarfaesi', enriched)


class ScraperSourceIngestionTests(ApiTestCase):

    def assert_listed_property(self, property_id, source, bank, reserve_price):
        prop = Property.objects.get(property_id=property_id)
        self.assertEqual(prop.source, source)
        self.assertEqual(prop.bank, bank)
        self.assertEqual(int(prop.reserve_price), reserve_price)
        self.assertGreater(prop.emd_amount, 0)
        self.assertEqual(prop.city, 'Ahmedabad')
        self.assertTrue(prop.title)
        self.assertEqual(PropertySerializer.parse_auction_datetime(prop.auction_date).date(), FUTURE)
        self.assertTrue(prop.is_website_ready)
        # Latitude may be null when the portal gave no map pin (never invent a locality centroid).
        if prop.latitude is not None:
            self.assertTrue(22.70 <= float(prop.latitude) <= 23.35, prop.latitude)
            self.assertTrue(72.00 <= float(prop.longitude) <= 72.85, prop.longitude)
        self.assertEqual(self.get_json(f'/api/v1/properties/{prop.auction_id}')['data']['id'], property_id)
        return prop

    def test_baanknet_ingests_future_ahmedabad_listing_only(self):
        hits = [
            baanknet_hit(990001, 'Flat No. A-101, Shivalik Residency, Bopal, Ahmedabad 380058'),
            baanknet_hit(990002, 'Flat No. B-7, Sun Residency, Gota, Ahmedabad', auction_day=PAST),
            baanknet_hit(990003, 'Flat No. 5, Green Park, Adajan, Surat 395009'),
        ]
        with FakePortals(baanknet=baanknet_handler(hits)):
            result = run_job(source='baanknet')

        self.assertEqual(result['status'], 'SUCCESS')
        self.assertEqual(result['sourceStats']['baanknet.com'], {'scanned': 3, 'netNew': 1, 'enriched': 0})
        prop = self.assert_listed_property('eauc_bnet_990001', 'baanknet.com', 'Bank of Baroda', 2500000)
        self.assertEqual(prop.possession_type, 'Physical Possession')
        self.assertEqual(prop.borrower, 'Ramesh Patel')
        self.assertTrue(prop.statutory_notice_pdf.startswith('https://cdn.baanknet.com/Production/'))
        from auctions.text_safety import baanknet_property_detail_url
        self.assertEqual(prop.detail_url, baanknet_property_detail_url('1090001'))
        self.assertEqual(Property.objects.count(), 1)

    def test_baanknet_blocked_or_empty_reply_is_logged(self):
        def blocked(method, url, kwargs):
            return FakeResponse(status_code=403, text='Access denied for your region')

        def empty(method, url, kwargs):
            return FakeResponse(payload={'data': {'data': []}, 'message': 'ok'})

        for handler, expected in ((blocked, "baanknet.com page 1: HTTP 403: 'Access denied for your region'"),
                                  (empty, 'baanknet.com returned no listings on page 1')):
            out = io.StringIO()
            with FakePortals(baanknet=handler), contextlib.redirect_stdout(out):
                result = run_daily_scraping(source='baanknet')
            self.assertEqual(result['sourceStats']['baanknet.com']['scanned'], 0)
            self.assertIn(expected, out.getvalue())

    def test_bankeauctions_ingests_listing_with_detail_page_fields(self):
        rows = [
            bankeauctions_row(243001, 242001, 'Flat No. B-12, Shanti Residency, Maninagar, Ahmedabad'),
            bankeauctions_row(243002, 242002, 'Flat No. 4, Saudarya Greens, Vadodara', city='Vadodara'),
        ]
        with FakePortals(bankeauctions=bankeauctions_handler(rows)):
            result = run_job(source='bankeauctions')

        self.assertEqual(result['sourceStats']['bankeauctions.com'], {'scanned': 1, 'netNew': 1, 'enriched': 0})
        prop = self.assert_listed_property('eauc_bea_243001', 'bankeauctions.com', 'Punjab National Bank', 3400000)
        self.assertEqual(prop.borrower, 'M/S. Shree Traders')
        self.assertEqual(prop.emd_deadline, '15 Dec 2026 15:00')
        self.assertEqual(prop.statutory_notice_pdf, 'https://www.bankeauctions.com/public/uploads/bank/sale-notice-123.pdf')

    def test_banksauctions_ingests_ssr_listing_with_detail_address(self):
        listings = [
            banksauctions_listing(50001, 'Flat in Gota, Ahmedabad', 'Gota, Ahmedabad'),
            banksauctions_listing(50002, 'Flat in Nikol, Ahmedabad', 'Nikol, Ahmedabad', auction_day=PAST),
            banksauctions_listing(50003, 'Flat in Rajkot', 'Kalawad Road, Rajkot'),
        ]
        with FakePortals(banksauctions=banksauctions_handler(listings)):
            result = run_job(source='banksauctions')

        self.assertEqual(result['sourceStats']['banksauctions.com'], {'scanned': 3, 'netNew': 1, 'enriched': 0})
        prop = self.assert_listed_property('eauc_bauct_50001', 'banksauctions.com', 'State Bank of India', 3100000)
        self.assertEqual(prop.possession_type, 'Physical Possession')
        self.assertIn('Gota', prop.title)
        self.assertIn('Shaligram Heights', prop.description, 'Detail-page address must replace the shallow listing location')
        self.assertAlmostEqual(prop.latitude, 23.101, places=3)
        self.assertAlmostEqual(prop.longitude, 72.540, places=3)
        di = prop.ai_due_diligence['deepIntelligence']
        self.assertEqual(di['locationSource'], 'PORTAL_PIN')
        self.assertEqual(di['sourcedLocation']['source'], 'banksauctions.com')

    def test_banksauctions_uses_portal_google_maps_pin_not_locality_guess(self):
        """Live banksauctions embed for #5956603 is q=23.242278,72.499 — not Gandhinagar city centroid."""
        from auctions.accuracy_engine import parse_portal_lat_lng, evaluate_record_completeness

        kalol_addr = (
            'Flat No. A/102, Block A, First Floor, Shree Balaji Laxmi Aagral, Mouje Aluva, '
            'Taluka Kalol, Registration District Gandhinagar, Sub-District Kalol, Gujarat'
        )
        listings = [
            banksauctions_listing(
                5956603,
                'Flat in Kalol, Gandhinagar',
                'Kalol, Gandhinagar',
                detail_address=kalol_addr,
                latitude=23.242278,
                longitude=72.499,
                borrower_name='Late Samimbhai',
            ),
        ]
        with FakePortals(banksauctions=banksauctions_handler(listings)):
            result = run_job(source='banksauctions')

        self.assertEqual(result['sourceStats']['banksauctions.com']['netNew'], 1)
        prop = Property.objects.get(property_id='eauc_bauct_5956603')
        self.assertAlmostEqual(prop.latitude, 23.242278, places=5)
        self.assertAlmostEqual(prop.longitude, 72.499, places=3)
        di = prop.ai_due_diligence['deepIntelligence']
        self.assertEqual(di['locationSource'], 'PORTAL_PIN')
        self.assertEqual(di['sourcedLocation']['lat'], 23.242278)
        embed = 'https://maps.google.com/maps?q=23.242278,72.499&z=15&output=embed'
        self.assertEqual(parse_portal_lat_lng(embed), (23.242278, 72.499))
        approx = evaluate_record_completeness({
            'latitude': 23.18, 'longitude': 72.63, 'deepIntelligence': {'locationSource': 'APPROXIMATE'},
            'reservePrice': 100000, 'emdAmount': 10000, 'title': 'x', 'description': kalol_addr,
            'bank': 'PNB', 'auctionDate': '01-01-2027', 'detailUrl': 'https://x',
        })
        portal = evaluate_record_completeness({
            'latitude': 23.242278, 'longitude': 72.499,
            'deepIntelligence': di,
            'reservePrice': 589050, 'emdAmount': 58905, 'title': prop.title, 'description': kalol_addr,
            'bank': 'PNB', 'auctionDate': prop.auction_date, 'detailUrl': prop.detail_url,
        })
        self.assertEqual(approx['parameterBreakdown']['areaGisPts'], 0)
        self.assertEqual(portal['parameterBreakdown']['areaGisPts'], 5)

    def test_foreclosureindia_source_is_decommissioned(self):
        """ForeclosureIndia source is decommissioned per user requirement; ingests 0 properties."""
        rows = [
            foreclosure_row('FCI-7001', 'Shop in Naroda, Ahmedabad'),
        ]
        with FakePortals(foreclosureindia=foreclosure_handler(rows)):
            result = run_job(source='foreclosureindia')

        self.assertEqual(result['sourceStats']['foreclosureindia.com']['netNew'], 0)
        self.assertEqual(Property.objects.filter(source__icontains='foreclosure').count(), 0)

    def test_eauctionsindia_without_clearance_only_counts_links(self):
        with FakePortals(eauctionsindia=link_page_handler('/properties/', 4)):
            result = run_job(source='eauctionsindia')
        self.assertEqual(result['sourceStats']['eauctionsindia.com'], {'scanned': 4, 'netNew': 0, 'enriched': 0})
        self.assertFalse(Property.objects.exists())

    def test_findauction_ingests_upcoming_ahmedabad_property_only(self):
        cards = [
            findauction_card(1844556),
            findauction_card(1844557, auction_day=PAST),
            findauction_card(1844558, title='Machinery in Sardar Patel Colony, Ahmedabad', building=''),
            findauction_card(1844559, title='Flat in Bhuj, Ahmedabad', building=''),
        ]
        details = {
            '1844556': findauction_detail(),
            '1844558': findauction_detail(property_type='Machinery', locality='Sardar Patel Colony, Ahmedabad', building=''),
            '1844559': findauction_detail(property_type='Flat', locality='Bhuj, Ahmedabad', building=''),
        }
        with FakePortals(findauction=findauction_handler(cards, details, has_next=True)):
            result = run_job(source='findauction')

        self.assertEqual(result['sourceStats']['findauction.in'], {'scanned': 3, 'netNew': 1, 'enriched': 0})
        prop = self.assert_listed_property('eauc_fa_1844556', 'FindAuction.in', 'PNB Housing Finance', 2586000)
        self.assertEqual(prop.title, 'Shop in Raghuvilla Avenue, Odhav, Ahmedabad')
        self.assertEqual(prop.possession_type, 'Physical Possession')
        self.assertEqual(prop.asset_category, 'Commercial')
        self.assertEqual(prop.auction_date, FUTURE.strftime('%d-%m-%Y 02:00 PM'))
        self.assertEqual(prop.borrower, 'Not Disclosed', 'Borrower is members-only on findauction.in')
        self.assertEqual(Property.objects.count(), 1)

    def test_findauction_listing_without_borrower_links_to_the_same_property(self):
        make_properties('68694', property_id='eauc_68694', source='Hecta / Multi-Bank SARFAESI', bank='Indian Bank',
                        reserve_price=2586000, auction_date=FUTURE.strftime('%d-%m-%Y 11:00 AM'),
                        title='Flat No. 5/1, Ground Floor, Alay Apartment, Vastrapur, Ahmedabad')
        card = findauction_card(1830099, title='Flat in Vastrapur, Ahmedabad', building='Allay Apartment', bank='Indian Bank')
        detail = findauction_detail(property_type='Flat', locality='Vastrapur, Ahmedabad', building='Allay Apartment',
                                    bank='Indian Bank')
        with FakePortals(findauction=findauction_handler([card], {'1830099': detail})):
            result = run_job(source='findauction')

        self.assertEqual(result['sourceStats']['findauction.in'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        di = Property.objects.get(property_id='eauc_68694').ai_due_diligence['deepIntelligence']
        self.assertEqual(di['findAuctionId'], '1830099')

    def test_findauction_listing_matching_several_identical_units_is_not_added(self):
        for unit in ('D-219', 'D-220'):
            make_properties(unit[2:], property_id=f'eauc_bnet_{unit[2:]}', source='baanknet.com', bank='Canara Bank',
                            reserve_price=2586000, auction_date=FUTURE.strftime('%d-%m-%Y 11:00 AM'),
                            title=f'Office No. {unit}, Swaminarayan Business Park, Narol, Ahmedabad')
        card = findauction_card(1836104, title='Shops in Narol, Ahmedabad', building='', bank='Canara Bank')
        detail = findauction_detail(property_type='Shops', locality='Narol, Ahmedabad', building='', bank='Canara Bank')
        with FakePortals(findauction=findauction_handler([card], {'1836104': detail})):
            result = run_job(source='findauction')

        self.assertEqual(result['sourceStats']['findauction.in']['netNew'], 0)
        self.assertEqual(Property.objects.count(), 2)

    def test_hecta_ingests_upcoming_ahmedabad_listings_with_public_fields_only(self):
        rows = [
            hecta_row(169142),
            hecta_row(169143, auction_day=PAST),
            hecta_row(169144, city='Surat', title='Residential Flat in Adajan, Surat', address='Flat 5, Adajan, Surat'),
            hecta_row(169145, title='Commercial Shop in Maninagar, Ahmedabad', address='Shop No. 4, Maninagar, Ahmedabad',
                      category='Commercial Shop', photo=False, price=2500000),
        ]
        with FakePortals(hecta=hecta_handler(rows)):
            result = run_job(source='hecta')

        self.assertEqual(result['sourceStats']['hecta.co'], {'scanned': 2, 'netNew': 2, 'enriched': 0})
        prop = self.assert_listed_property('eauc_hecta_169142', 'Hecta / Multi-Bank SARFAESI', 'Indian Overseas Bank', 1700000)
        self.assertEqual(int(prop.emd_amount), 170000)
        self.assertEqual(prop.auction_date, FUTURE.strftime('%d-%m-%Y 11:00 AM'))
        self.assertEqual(prop.possession_type, 'Physical Possession')
        self.assertEqual(prop.borrower, 'Not Disclosed', 'Borrower is not shown to anonymous hecta.co visitors')
        self.assertTrue(any('/property/169142/' in p for p in prop.photos))
        shop = Property.objects.get(property_id='eauc_hecta_169145')
        self.assertEqual(shop.asset_category, 'Commercial')
        self.assertFalse(any('watermark-attachments' in p for p in shop.photos), 'Generic placeholder images are skipped')

    def test_hecta_refreshes_record_from_the_earlier_import(self):
        make_properties('169142', property_id='eauc_169142', source='Hecta / Multi-Bank SARFAESI',
                        bank='Indian Overseas Bank', reserve_price=1900000, borrower='Komal Plastics',
                        auction_date='30-12-2026 11:00 AM',
                        title='Flat No. 302, Radheshyam Apartment, Hirawadi, Ahmedabad')
        with FakePortals(hecta=hecta_handler([hecta_row(169142)])):
            result = run_job(source='hecta')

        self.assertEqual(result['sourceStats']['hecta.co'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        prop = Property.objects.get(property_id='eauc_169142')
        self.assertEqual(int(prop.reserve_price), 1700000)
        self.assertEqual(prop.auction_date, FUTURE.strftime('%d-%m-%Y 11:00 AM'))
        self.assertEqual(prop.title, 'Flat No. 302, Radheshyam Apartment, Hirawadi, Ahmedabad')

    def test_hecta_listing_of_a_property_stored_from_another_portal_is_linked(self):
        make_properties('2448825', property_id='eauc_fci_2448825', source='foreclosureindia.com',
                        bank='Indian Overseas Bank', reserve_price=1700000,
                        auction_date=FUTURE.strftime('%d-%m-%Y 11:00 AM'), title='Flat in Hirawadi, Ahmedabad')
        with FakePortals(hecta=hecta_handler([hecta_row(169142)])):
            result = run_job(source='hecta')

        self.assertEqual(result['sourceStats']['hecta.co'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        prop = Property.objects.get(property_id='eauc_fci_2448825')
        di = prop.ai_due_diligence['deepIntelligence']
        self.assertEqual(di['hectaId'], '169142')
        self.assertEqual(di['sourcedLocation']['source'], 'hecta.co')
        self.assertEqual(di['locationSource'], 'PORTAL_PIN')
        self.assertEqual((prop.latitude, prop.longitude), (23.04, 72.63), "Hecta's pin replaces the locality estimate")

    def test_hecta_member_session_adds_photos_hidden_from_anonymous_visitors(self):
        from unittest import mock
        from auctions.daily_scraper import DailyScraperService

        base = 'https://hecta.blob.core.windows.net/hecta-website/property/169142/'
        photos = {'169142': [f'{base}photo.jpg', f'{base}photo2.jpg']}
        make_properties('2448825', property_id='eauc_fci_2448825', source='foreclosureindia.com',
                        bank='Indian Overseas Bank', reserve_price=1700000,
                        auction_date=FUTURE.strftime('%d-%m-%Y 11:00 AM'), title='Flat in Hirawadi, Ahmedabad')

        with mock.patch.object(DailyScraperService, '_hecta_member_token', return_value=''):
            with FakePortals(hecta=hecta_handler([hecta_row(169142)], member_photos=photos)):
                run_job(source='hecta')
        self.assertEqual(Property.objects.get(property_id='eauc_fci_2448825').photos, [f'{base}photo.jpg'])

        with mock.patch.object(DailyScraperService, '_hecta_member_token', return_value='member-token'):
            with FakePortals(hecta=hecta_handler([hecta_row(169142)], member_photos=photos)):
                result = run_job(source='hecta')
        self.assertEqual(result['sourceStats']['hecta.co']['enriched'], 1)
        self.assertEqual(Property.objects.get(property_id='eauc_fci_2448825').photos, photos['169142'])

        with mock.patch.object(DailyScraperService, '_hecta_member_token', return_value='member-token'):
            with FakePortals(hecta=hecta_handler([hecta_row(169142)], member_photos=photos)):
                result = run_job(source='hecta')
        self.assertEqual(result['sourceStats']['hecta.co']['enriched'], 0, 'An unchanged listing is not re-saved')

    def test_findauction_refreshes_record_from_the_earlier_import(self):
        make_properties('1818431', property_id='eauc_1818431', source='FindAuction.in', bank='Scheduled Bank',
                        reserve_price=3000000, borrower='Rathod Raysinh', auction_date='30-12-2026 11:00 AM',
                        title='Flat No. D-307, Raghuvilla Avenue, Odhav, Ahmedabad')
        details = {'1818431': findauction_detail()}
        with FakePortals(findauction=findauction_handler([findauction_card(1818431)], details)):
            result = run_job(source='findauction')

        self.assertEqual(result['sourceStats']['findauction.in'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        prop = Property.objects.get(property_id='eauc_1818431')
        self.assertEqual(int(prop.reserve_price), 2586000)
        self.assertEqual(prop.bank, 'PNB Housing Finance')
        self.assertEqual(prop.borrower, 'Rathod Raysinh', 'Fields from the earlier member import are kept')
        self.assertEqual(prop.title, 'Flat No. D-307, Raghuvilla Avenue, Odhav, Ahmedabad')

    def test_cloudflare_blocked_eauctionsindia_is_not_an_error(self):
        with FakePortals(eauctionsindia=link_page_handler('/properties/', 0, status_code=403)):
            result = run_job(source='eauctionsindia')
        self.assertEqual(result['status'], 'SUCCESS')
        self.assertEqual(result['sourceStats']['eauctionsindia.com']['scanned'], 0)

    def test_eauctionsindia_ingests_upcoming_ahmedabad_listing_only(self):
        cards = [eauctions_card(911001), eauctions_card(911002), eauctions_card(911003)]
        details = {
            911001: eauctions_detail(911001),
            911002: eauctions_detail(911002, auction_day=PAST),
            911003: eauctions_detail(911003, area='Bhuj', description='Plot No. 7, Mirjapar Road, Bhuj, Kachchh'),
        }
        client, patch = fake_eauctions(cards, details)
        with patch:
            result = run_job(source='eauctionsindia')

        self.assertEqual(result['sourceStats']['eauctionsindia.com'], {'scanned': 3, 'netNew': 1, 'enriched': 0})
        self.assertTrue(client.closed)
        prop = self.assert_listed_property('eauc_911001', 'eAuctionsIndia', 'Axis Bank', 2700000)
        self.assertEqual(prop.borrower, 'Ramesh Patel')
        self.assertEqual(prop.possession_type, 'Physical Possession')
        self.assertIn('Maninagar', prop.title)
        self.assertEqual(prop.statutory_notice_pdf, 'https://www.eauctionsindia.org/storage/properties/911001.pdf')
        self.assertEqual(prop.detail_url, 'https://www.eauctionsindia.com/properties/911001')
        self.assertEqual(Property.objects.count(), 1)

    def test_eauctionsindia_refreshes_stale_own_record_and_drops_borrowed_identity(self):
        make_properties(
            '912001', source='eAuctionsIndia', bank='Scheduled Commercial Bank', auction_date='05-11-2026 11:00 AM',
            reserve_price=2700000, title='Residential Flat in Bopal near SG Highway, Ahmedabad',
            photos=['https://cdn.baanknet.com/Production/Property/Images/2025/01/01/1/1.jpg'],
            ai_due_diligence={'deepIntelligence': {'bankPropertyCode': 'CNRB32478439412'}},
        )
        client, patch = fake_eauctions([eauctions_card(912001)], {912001: eauctions_detail(912001)})
        with patch:
            result = run_job(source='eauctionsindia')

        self.assertEqual(result['sourceStats']['eauctionsindia.com'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        prop = self.assert_listed_property('eauc_912001', 'eAuctionsIndia', 'Axis Bank', 2700000)
        self.assertIn('Maninagar', prop.title)
        self.assertEqual(prop.borrower, 'Ramesh Patel')
        self.assertFalse([p for p in prop.photos if 'baanknet' in p], 'Borrowed surveyor photos must be dropped')
        self.assertNotEqual(prop.ai_due_diligence['deepIntelligence']['bankPropertyCode'], 'CNRB32478439412')

    def test_eauctionsindia_title_ignores_registrar_office_locality(self):
        desc = ('Shop No. 224, 2nd Floor, White House, Moje Rakhiyal, Taluka Maninagar, in the Registration '
                'District at Ahmedabad-7 (Odhav). Symbolic Possession')
        client, patch = fake_eauctions([eauctions_card(917001)],
                                       {917001: eauctions_detail(917001, area='Maninagar', description=desc)})
        with patch:
            run_job(source='eauctionsindia')

        title = Property.objects.get(property_id='eauc_917001').title
        self.assertIn('Maninagar', title)
        self.assertNotIn('Odhav', title)

    def test_eauctionsindia_refresh_keeps_an_accurate_existing_title(self):
        good_title = 'Flat No. B-12, 2nd Floor, Shanti Residency, Maninagar, Ahmedabad'
        make_properties('918001', source='eAuctionsIndia', bank='Axis Bank', reserve_price=2700000, title=good_title)
        client, patch = fake_eauctions([eauctions_card(918001)], {918001: eauctions_detail(918001, area='Daskroi')})
        with patch:
            run_job(source='eauctionsindia')

        self.assertEqual(Property.objects.get(property_id='eauc_918001').title, good_title)

    def test_eauctionsindia_listing_of_another_portals_property_is_merged_not_duplicated(self):
        make_properties(
            '990001', property_id='eauc_bnet_990001', source='baanknet.com', reserve_price=2700000,
            bank='Axis Bank', borrower='Not Disclosed', statutory_notice_pdf='',
            title='Flat No. B-12, Shanti Residency, Maninagar, Ahmedabad',
        )
        client, patch = fake_eauctions([eauctions_card(913001)], {913001: eauctions_detail(913001)})
        with patch:
            result = run_job(source='eauctionsindia')

        self.assertEqual(result['sourceStats']['eauctionsindia.com'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        prop = Property.objects.get(property_id='eauc_bnet_990001')
        self.assertEqual(prop.source, 'baanknet.com')
        self.assertEqual(prop.borrower, 'Ramesh Patel')
        self.assertEqual(prop.ai_due_diligence['deepIntelligence']['eauctionsIndiaId'], '913001')

    def test_eauctionsindia_listing_one_property_twice_creates_one_record(self):
        cards = [eauctions_card(915001), eauctions_card(915002)]
        details = {915001: eauctions_detail(915001), 915002: eauctions_detail(915002)}
        client, patch = fake_eauctions(cards, details)
        with patch:
            result = run_job(source='eauctionsindia')

        self.assertEqual(result['sourceStats']['eauctionsindia.com'], {'scanned': 2, 'netNew': 1, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        di = Property.objects.get(property_id='eauc_915001').ai_due_diligence['deepIntelligence']
        self.assertEqual(di['eauctionsIndiaAltIds'], ['915002'])

    def test_eauctionsindia_region_uses_description_pincode(self):
        cards = [eauctions_card(916001), eauctions_card(916002)]
        details = {
            916001: eauctions_detail(916001, area='Kajipur', borrower='Asha Shah',
                                     description='House No. 306/A/15, Kajipur, Shahpur, Ahmedabad-380004'),
            916002: eauctions_detail(916002, area='Kadi', borrower='Mehul Joshi',
                                     description='Flat No. 502, Shivam Flats, Kadi, Gujarat-384440'),
        }
        client, patch = fake_eauctions(cards, details)
        with patch:
            result = run_job(source='eauctionsindia')

        self.assertEqual(result['sourceStats']['eauctionsindia.com']['netNew'], 1)
        self.assertTrue(Property.objects.filter(property_id='eauc_916001').exists())
        self.assertFalse(Property.objects.filter(property_id='eauc_916002').exists())

    def test_same_property_stored_from_two_portals_is_consolidated(self):
        flat = 'Flat No. A-101, Shivalik Residency, Bopal, Ahmedabad'
        make_properties('990001', property_id='eauc_bnet_990001', source='baanknet.com', reserve_price=2500000,
                        borrower='Ramesh Patel', title=flat, has_verified_photo=True,
                        photos=['https://cdn.baanknet.com/Production/Property/Images/990001.jpg'])
        make_properties('7001', property_id='eauc_fci_7001', source='foreclosureindia.com', reserve_price=2500000,
                        borrower='Ramesh Patel', title=flat)
        with FakePortals():
            result = run_job(source='findauction')

        self.assertEqual(result['duplicatesMerged'], 1)
        self.assertEqual(list(Property.objects.values_list('property_id', flat=True)), ['eauc_bnet_990001'])
        sources = Property.objects.get().ai_due_diligence['mergedPortalSources']
        self.assertEqual([(s['source'], s['role']) for s in sources],
                         [('baanknet.com', 'PRIMARY'), ('foreclosureindia.com', 'MERGED_SIBLING')])
        self.assertEqual(self.get_json('/api/v1/properties/7001')['data']['id'], 'eauc_bnet_990001',
                         'The merged-away auction id must keep resolving to the surviving record')

    def test_thin_listings_of_one_property_on_two_portals_are_consolidated(self):
        day = FUTURE.strftime('%d-%m-%Y 11:00 AM')
        make_properties('902120', property_id='eauc_902120', source='eAuctionsIndia', bank='HDFC Bank',
                        reserve_price=1500000, auction_date=day, title='eAuction Flat in Vatva, Ahmedabad')
        next_day = (FUTURE + timedelta(days=1)).strftime('%d-%m-%Y 11:00 AM')
        make_properties('2440095', property_id='eauc_fci_2440095', source='foreclosureindia.com', bank='HDFC Bank',
                        reserve_price=1500000, auction_date=next_day, title='Flat in Vatva, Ahmedabad')
        for unit in ('H/103', 'R/103'):
            make_properties(unit[0], property_id=f'eauc_hecta_{unit[0]}', source='Hecta / Multi-Bank SARFAESI',
                            bank='HDFC Bank', reserve_price=900000, auction_date=day,
                            title=f'Flat No. {unit}, Kesar City, Sanand, Ahmedabad')
        make_properties('902119', property_id='eauc_902119', source='eAuctionsIndia', bank='HDFC Bank',
                        reserve_price=900000, auction_date=day, title='eAuction Flat in Sanand, Ahmedabad')
        with FakePortals():
            result = run_job(source='findauction')

        self.assertEqual(result['duplicatesMerged'], 1, 'Only the unambiguous Vatva pair is merged')
        self.assertFalse(Property.objects.filter(property_id='eauc_902120').exists()
                         and Property.objects.filter(property_id='eauc_fci_2440095').exists())
        self.assertEqual(Property.objects.filter(title__contains='Sanand').count(), 3,
                         'A Sanand listing matching two Kesar City units is ambiguous and stays separate')

    def test_copy_with_surveyor_photos_survives_merge_with_building_photo_copy(self):
        day = FUTURE.strftime('%d-%m-%Y 11:00 AM')
        make_properties('902096', property_id='eauc_902096', source='eAuctionsIndia', bank='HDFC Bank',
                        reserve_price=580000, auction_date=day, borrower='MR. VYAS UPENDRA KALIDAS',
                        title='eAuction Flat in Sanand, Ahmedabad',
                        description='Residential Flat No. H/103 on First Floor in Block No. H in the project known as '
                                    '"KESAR CITY", Mouje Mouriya, Taluka Sanand, District Ahmedabad.',
                        has_verified_photo=True, image_match_type='VERIFIED_SCHEME_PHOTO', image_accuracy_score=88,
                        photos=['https://streetviewpixels-pa.googleapis.com/v1/thumbnail?panoid=YJbEF1hN0MxMNe7c4CUmDQ'
                                '&cb_client=maps_sv.tactile.gps&w=1000&h=750&yaw=325.0&pitch=10&thumbfov=80'])
        make_properties('74826', property_id='eauc_74826', source='Hecta / Multi-Bank SARFAESI',
                        bank='HDFC Bank Limited / Mouriya Branch', reserve_price=580000, auction_date=day,
                        borrower='MR. VYAS UPENDRA KALIDAS',
                        title='Flat No. H/103, 1st Floor, Kesar City, Moraiya, Sanand, Ahmedabad',
                        has_verified_photo=True, image_match_type='BANK_SURVEYOR_PHOTO', image_accuracy_score=97,
                        photos=['https://hecta.blob.core.windows.net/hecta-website/property/74826/photo1.jpg'])
        with FakePortals():
            result = run_job(source='findauction')

        self.assertEqual(result['duplicatesMerged'], 1)
        self.assertEqual(list(Property.objects.values_list('property_id', flat=True)), ['eauc_74826'])

    def test_sibling_recorded_by_an_earlier_merge_is_consolidated(self):
        make_properties('960001', property_id='eauc_960001', source='baanknet.com', bank='State Bank of India',
                        reserve_price=11200000, title='Flat in Shree Balaji Wind Park, Vaishnodevi Circle, Ahmedabad',
                        ai_due_diligence={'mergedPortalSources': [
                            {'propertyId': 'eauc_960001', 'source': 'baanknet.com', 'role': 'PRIMARY'},
                            {'propertyId': 'eauc_bauct_960002', 'source': 'banksauctions.com', 'role': 'MERGED_SIBLING'},
                        ]})
        make_properties('960002', property_id='eauc_bauct_960002', source='banksauctions.com', bank='Bank',
                        reserve_price=11200000, title='Flat, Ahmedabad')
        with FakePortals():
            result = run_job(source='findauction')

        self.assertEqual(result['duplicatesMerged'], 1)
        self.assertEqual(list(Property.objects.values_list('property_id', flat=True)), ['eauc_960001'])

    def test_eauctionsindia_id_colliding_with_another_portals_auction_id_is_not_merged(self):
        make_properties('914001', property_id='eauc_fci_914001', source='foreclosureindia.com',
                        bank='Union Bank of India', reserve_price=1850000,
                        title='Shop No. 3, Sardar Complex, Naroda, Ahmedabad')
        client, patch = fake_eauctions([eauctions_card(914001)], {914001: eauctions_detail(914001)})
        with patch:
            result = run_job(source='eauctionsindia')

        self.assertEqual(result['sourceStats']['eauctionsindia.com']['netNew'], 1)
        self.assertEqual(Property.objects.count(), 2)
        self.assertEqual(Property.objects.get(property_id='eauc_fci_914001').bank, 'Union Bank of India')

    def test_existing_property_is_enriched_not_duplicated(self):
        make_properties('990001', borrower='Not Disclosed', photos=[], statutory_notice_pdf='')
        hits = [baanknet_hit(990001, 'Flat No. A-101, Shivalik Residency, Bopal, Ahmedabad 380058')]
        with FakePortals(baanknet=baanknet_handler(hits)):
            result = run_job(source='baanknet')

        self.assertEqual(result['sourceStats']['baanknet.com'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        prop = Property.objects.get(auction_id='990001')
        self.assertEqual(prop.borrower, 'Ramesh Patel')
        self.assertTrue(prop.statutory_notice_pdf.startswith('https://cdn.baanknet.com/'))

    def test_rescraping_the_same_listing_is_idempotent(self):
        hits = [baanknet_hit(990001, 'Flat No. A-101, Shivalik Residency, Bopal, Ahmedabad 380058')]
        with FakePortals(baanknet=baanknet_handler(hits)):
            run_job(source='baanknet')
            second = run_job(source='baanknet')
        self.assertEqual(second['netNewProperties'], 0)
        self.assertEqual(Property.objects.filter(auction_id='990001').count(), 1)
