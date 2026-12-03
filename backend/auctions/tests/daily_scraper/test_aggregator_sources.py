"""
Aggregator portals (bankauctiondeals.com, auctiontiger.in, bidbazaar.co, xpertauction.com) republish auctions that
other portals list too, so beyond the usual upcoming / in-region filters they must only ever add properties the
catalog does not hold yet; anything else enriches the stored record.
"""
from auctions.models import Property
from auctions.serializers import PropertySerializer
from auctions.tests.daily_scraper import run_job
from auctions.tests.helpers import ApiTestCase, make_properties
from auctions.tests.scraper_fixtures import (
    FUTURE,
    PAST,
    FakePortals,
    auctiontiger_handler,
    auctiontiger_row,
    bankauctiondeals_handler,
    bankauctiondeals_item,
    bidbazaar_handler,
    bidbazaar_listing,
    xpertauction_handler,
    xpertauction_item,
)

FUTURE_11AM = FUTURE.strftime('%d-%m-%Y 11:00 AM')


class AggregatorSourceTests(ApiTestCase):

    def assert_listed_property(self, property_id, source, bank, reserve_price):
        prop = Property.objects.get(property_id=property_id)
        self.assertEqual(prop.source, source)
        self.assertEqual(prop.bank, bank)
        self.assertEqual(int(prop.reserve_price), reserve_price)
        self.assertGreater(prop.emd_amount, 0)
        self.assertEqual(prop.city, 'Ahmedabad')
        self.assertEqual(PropertySerializer.parse_auction_datetime(prop.auction_date).date(), FUTURE)
        self.assertTrue(prop.is_website_ready)
        self.assertEqual(self.get_json(f'/api/v1/properties/{prop.auction_id}')['data']['id'], property_id)
        return prop

    def deep_intelligence(self, property_id):
        return Property.objects.get(property_id=property_id).ai_due_diligence['deepIntelligence']

    def test_bankauctiondeals_ingests_upcoming_ahmedabad_properties_only(self):
        items = [
            bankauctiondeals_item('AB-NP-0001'),
            bankauctiondeals_item('AB-NP-0002', auction_day=PAST),
            bankauctiondeals_item('AB-NP-0003', district='Surat', locality='Adajan', mandal='Surat City'),
            bankauctiondeals_item('AB-NP-0004', property_type='MOVABLE', subtype='Movable Inventory'),
        ]
        with FakePortals(bankauctiondeals=bankauctiondeals_handler(items)):
            result = run_job(source='bankauctiondeals')

        self.assertEqual(result['sourceStats']['bankauctiondeals.com'], {'scanned': 1, 'netNew': 1, 'enriched': 0})
        prop = self.assert_listed_property('eauc_bad_AB-NP-0001', 'BankAuctionDeals', 'Capri Global Housing Finance Limited', 1890000)
        self.assertEqual(prop.auction_date, FUTURE_11AM, 'API times are UTC; 05:30Z is 11:00 AM IST')
        self.assertEqual(int(prop.emd_amount), 189000)
        self.assertIn('Naroda', prop.title)
        self.assertEqual(prop.detail_url, 'https://bankauctiondeals.com/properties/listing-ab-np-0001')

    def test_bankauctiondeals_listing_of_a_stored_property_enriches_it_instead_of_duplicating(self):
        make_properties('2448900', property_id='eauc_fci_2448900', source='foreclosureindia.com',
                        bank='Capri Global Housing Finance Limited', reserve_price=1890000,
                        auction_date=FUTURE_11AM, title='Flat in Naroda, Ahmedabad')
        with FakePortals(bankauctiondeals=bankauctiondeals_handler([bankauctiondeals_item('AB-NP-0001')])):
            result = run_job(source='bankauctiondeals')

        self.assertEqual(result['sourceStats']['bankauctiondeals.com'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 1)
        self.assertEqual(self.deep_intelligence('eauc_fci_2448900')['bankAuctionDealsId'], 'AB-NP-0001')

    def test_auctiontiger_ingests_upcoming_properties_located_in_ahmedabad(self):
        rows = [
            auctiontiger_row(468629, 'All that piece and parcel of Flat No. B/12, Shalvi Apartment, Mouje Ghodasar, '
                                     'Maninagar, Dist. Ahmedabad'),
            auctiontiger_row(468630, 'Flat No. C/5, Shalvi Apartment, Maninagar, Ahmedabad', auction_day=PAST),
            auctiontiger_row(470747, 'Plot No. B-10, Indraprastha Society, At Kathlal Ta Kathlal Dist Kheda, '
                                     'Kapadwanj, Gujarat-387630', bank='Bajaj Finance Ltd', price=3870000),
            auctiontiger_row(470800, 'Hypothecated vehicle Tata Ace bearing registration GJ01AB1234', price=300000),
        ]
        with FakePortals(auctiontiger=auctiontiger_handler(rows)):
            result = run_job(source='auctiontiger')

        self.assertEqual(result['sourceStats']['auctiontiger.in'], {'scanned': 2, 'netNew': 1, 'enriched': 0},
                         'The Kheda plot is listed under an Ahmedabad branch but is outside the region')
        prop = self.assert_listed_property('eauc_atg_468629', 'AuctionTiger', 'RBL Bank Limited', 1975000)
        self.assertEqual(prop.auction_date, FUTURE_11AM, 'The public feed has no time of day')
        self.assertEqual(int(prop.emd_amount), 197500)
        self.assertEqual(prop.detail_url, 'https://www.auctiontiger.in/details-page/468629/')

    def test_same_property_on_two_aggregators_is_stored_once(self):
        portals = {
            'bankauctiondeals': bankauctiondeals_handler([bankauctiondeals_item('AB-NP-0007', bank='RBL Bank Limited', price=1975000)]),
            'auctiontiger': auctiontiger_handler([auctiontiger_row(469001, 'Flat No. A-504, Murlidhar Heights, Mouje Muthiya, '
                                                                           'Naroda, Ahmedabad')]),
        }
        with FakePortals(**portals):
            run_job(source='all')

        self.assertEqual(Property.objects.count(), 1)
        prop = Property.objects.get()
        di = prop.ai_due_diligence['deepIntelligence']
        self.assertEqual({di.get('bankAuctionDealsId'), di.get('auctionTigerId')}, {'AB-NP-0007', '469001'})

    def test_bidbazaar_republished_listing_enriches_the_original_and_a_new_one_is_added(self):
        make_properties('241097', property_id='eauc_bea_241097', source='bankeauctions.com',
                        bank='Authum Investment & Infrastructure Ltd', reserve_price=1850000, auction_date=FUTURE_11AM,
                        title='Flat No. C-11, Chahat Residency, Vastral, Ahmedabad',
                        detail_url='https://www.bankeauctions.com/immovable-flat-ahmedabad-241097')
        listings = [
            bidbazaar_listing(909801),
            bidbazaar_listing(909802, legal='Residential Flat No 401, 4th floor, Aryan CHSL, Nikol, Ahmedabad 382350',
                              bank='Karur Vysya Bank Ltd', price_text='₹22 L',
                              official_url='https://www.karurvysyabank.co.in/auction/401'),
            bidbazaar_listing(909803, legal='Flat No. 7, Shyam Flats, Nikol, Ahmedabad', auction_day=PAST),
        ]
        with FakePortals(bidbazaar=bidbazaar_handler(listings)):
            result = run_job(source='bidbazaar')

        self.assertEqual(result['sourceStats']['bidbazaar.co'], {'scanned': 2, 'netNew': 1, 'enriched': 1})
        self.assertEqual(Property.objects.count(), 2)
        self.assertEqual(self.deep_intelligence('eauc_bea_241097')['bidBazaarId'], '909801')
        prop = self.assert_listed_property('eauc_bbz_909802', 'BidBazaar', 'Karur Vysya Bank Ltd', 2200000)
        self.assertEqual(int(prop.emd_amount), 185000)
        self.assertEqual(prop.auction_date, FUTURE_11AM)

    def test_xpertauction_ingests_listing_with_address_from_detail(self):
        items = [
            xpertauction_item(930),
            xpertauction_item(931, auction_day=PAST),
            xpertauction_item(998, city='Krishna', address='Door No 4-12, Gudivada, Krishna, Andhra Pradesh 521301'),
        ]
        with FakePortals(xpertauction=xpertauction_handler(items)):
            result = run_job(source='xpertauction')

        self.assertEqual(result['sourceStats']['xpertauction.com'], {'scanned': 1, 'netNew': 1, 'enriched': 0})
        prop = self.assert_listed_property('eauc_xpa_930', 'XpertAuction', 'Asset Reconstruction Company (India) Limited', 621000)
        self.assertEqual(int(prop.emd_amount), 62100)
        self.assertIn('Narol', prop.description)
        self.assertEqual(prop.possession_type, 'Physical Possession')

    def test_aggregator_taluka_locality_still_matches_the_stored_property(self):
        make_properties('174938', property_id='eauc_hecta_174938', source='Hecta / Multi-Bank SARFAESI',
                        bank='Equitas Small Finance Bank', reserve_price=1600000, auction_date=FUTURE_11AM,
                        title='2BHK Residential Flat in Laxmi Nivas, Vatva, Ahmedabad')
        item = bankauctiondeals_item('AB-NP-0011', locality='Behrampura', mandal='Maninagar',
                                     bank='Equitas Small Finance Bank Ltd', price=1600000)
        with FakePortals(bankauctiondeals=bankauctiondeals_handler([item])):
            result = run_job(source='bankauctiondeals')

        self.assertEqual(result['sourceStats']['bankauctiondeals.com'], {'scanned': 1, 'netNew': 0, 'enriched': 1})
        self.assertEqual(self.deep_intelligence('eauc_hecta_174938')['bankAuctionDealsId'], 'AB-NP-0011')

    def test_stored_record_with_placeholder_bank_matches_on_same_day_and_locality(self):
        make_properties('891198', source='eAuctionsIndia', bank='Debts Recovery Tribunal', reserve_price=7800000,
                        auction_date=FUTURE.strftime('%d-%m-%Y 04:00 PM'),
                        title='Office No. Gf-1, Krishna Apartment, Paldi, Ahmedabad')
        item = bankauctiondeals_item('AB-NP-0012', locality='Paldi', mandal='Unknown', bank='Punjab National Bank',
                                     price=7800000, subtype='Office Space', property_type='COMMERCIAL')
        with FakePortals(bankauctiondeals=bankauctiondeals_handler([item])):
            run_job(source='bankauctiondeals')

        self.assertEqual(Property.objects.count(), 1)
        self.assertEqual(self.deep_intelligence('eauc_891198')['bankAuctionDealsId'], 'AB-NP-0012')

    def test_listing_fitting_several_identical_stored_units_is_not_added(self):
        for unit in ('504', '505'):
            make_properties(unit, property_id=f'eauc_fci_{unit}', source='foreclosureindia.com',
                            bank='Tata Capital Housing Finance Limited', reserve_price=4372900, auction_date=FUTURE_11AM,
                            title=f'Flat No. A-{unit}, Astha Vihar, Barejdi, Ahmedabad')
        row = auctiontiger_row(469999, 'Residential flat in the scheme known as Astha Vihar, Moje Barejdi, Taluka Daskroi, '
                                       'Ahmedabad', bank='Tata Capital Housing Finance Limited', price=4372900)
        with FakePortals(auctiontiger=auctiontiger_handler([row])):
            result = run_job(source='auctiontiger')

        self.assertEqual(result['sourceStats']['auctiontiger.in']['netNew'], 0)
        self.assertEqual(Property.objects.count(), 2)

    def test_different_lender_at_the_same_price_and_day_is_a_new_property(self):
        make_properties('912325', source='eAuctionsIndia', bank='Indian Bank', reserve_price=4500000,
                        auction_date=FUTURE_11AM, title='Shop at B G Tower, Madhupura, Ahmedabad')
        item = bankauctiondeals_item('AB-NP-0013', locality='Alkapuri', mandal='Ghatlodiya', price=4500000,
                                     bank='Office of the Official Liquidator, High Court of Gujarat',
                                     subtype='Office Space', property_type='COMMERCIAL')
        with FakePortals(bankauctiondeals=bankauctiondeals_handler([item])):
            result = run_job(source='bankauctiondeals')

        self.assertEqual(result['sourceStats']['bankauctiondeals.com']['netNew'], 1)
        self.assertEqual(Property.objects.count(), 2)

    def test_rescraping_an_aggregator_adds_nothing_new(self):
        with FakePortals(bankauctiondeals=bankauctiondeals_handler([bankauctiondeals_item('AB-NP-0001')])):
            run_job(source='bankauctiondeals')
            second = run_job(source='bankauctiondeals')

        self.assertEqual(second['sourceStats']['bankauctiondeals.com']['netNew'], 0)
        self.assertEqual(Property.objects.count(), 1)
