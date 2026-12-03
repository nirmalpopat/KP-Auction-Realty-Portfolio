"""Permanent bank authorised-officer contact directory and its Bank Coverage display (TC-ADM-019..021)."""
import io

from django.core.management import call_command
from django.test import SimpleTestCase

from auctions.bank_contacts import clean_person_name, extract_contacts, normalise_mobile
from auctions.models import BankContact, Property
from auctions.tests.helpers import ApiTestCase, bearer, make_properties

URL = '/api/v1/admin/bank-coverage'


def save_property(auction_id, bank, contact_details='', primary_phone='', authorised_officer=None, site_inspection=None,
                  source='baanknet.com'):
    return Property.objects.create(
        property_id=f'eauc_{auction_id}', auction_id=str(auction_id), title=f'Flat #{auction_id} in Bopal, Ahmedabad',
        bank=bank, asset_category='Residential', possession_type='Physical Possession', source=source,
        contact_details=contact_details, primary_phone=primary_phone,
        authorised_officer=authorised_officer or {}, site_inspection=site_inspection or {},
    )


class ContactExtractionTests(SimpleTestCase):

    def test_names_numbers_and_emails_are_paired(self):
        contacts = extract_contacts('Iqbal Alam 9958195453 (iqbal.alam@arcil.co.in), Ankit Barot 9033099456 (ankit.barot@arcil.co.in)')
        self.assertEqual(
            {(c['name'], c['phone'], c['email']) for c in contacts},
            {('Iqbal Alam', '9958195453', 'iqbal.alam@arcil.co.in'), ('Ankit Barot', '9033099456', 'ankit.barot@arcil.co.in')},
        )
        self.assertEqual(extract_contacts('Mr. Anand Kumar Roy (Mob No. 9897521016')[0]['name'], 'Mr. Anand Kumar Roy')
        self.assertEqual(extract_contacts('CHANDRA PRAKASH CHHIPA (+91-82380 91942) | Code: CNRB3247')[0],
                         {'phone': '8238091942', 'name': 'Chandra Prakash Chhipa', 'designation': '', 'email': ''})

    def test_portal_placeholders_and_generic_names_are_not_officers(self):
        self.assertEqual(extract_contacts('C1 India Helpline: +91-7291981124 | support@bankeauctions.com', '9825012345'), [])
        only = extract_contacts('', '9426964578', {'name': 'Authorised Officer, UCO Bank', 'email': 'support@bankeauctions.com'})
        self.assertEqual(only, [{'phone': '9426964578', 'name': '', 'designation': '', 'email': ''}])

    def test_structured_officer_and_inspection_fields(self):
        contacts = extract_contacts(
            primary_phone='7486013985',
            authorised_officer={'name': 'Abdul Khalik Chaudhary', 'designation': 'Chief Manager'},
            site_inspection={'coordinatorName': 'Seema Kumari', 'coordinatorMobile': '7486032609'},
        )
        by_phone = {c['phone']: c for c in contacts}
        self.assertEqual(by_phone['7486013985']['name'], 'Abdul Khalik Chaudhary')
        self.assertEqual(by_phone['7486013985']['designation'], 'Chief Manager')
        self.assertEqual(by_phone['7486032609']['name'], 'Seema Kumari')

    def test_name_and_number_cleanup(self):
        self.assertEqual(clean_person_name('Contact Parakramsinh Jhala'), 'Parakramsinh Jhala')
        self.assertEqual(clean_person_name('Mr. Ajeet Kumar Mo'), 'Mr. Ajeet Kumar')
        self.assertEqual(clean_person_name('through their Centralized Mobile'), '')
        self.assertEqual(clean_person_name('Chandra Prakash Chhipachandra Prakash Chhipa'), 'Chandra Prakash Chhipa')
        self.assertEqual(clean_person_name('Mr SINGH RAKESH KUMAR'), 'Mr Singh Rakesh Kumar')
        self.assertEqual(normalise_mobile('+91 98250-86575'), '9825086575')
        self.assertEqual(normalise_mobile('079-26580000'), '')


class ContactDirectoryPersistenceTests(ApiTestCase):

    def test_tc_adm_019_contacts_are_kept_after_property_is_deleted(self):
        prop = save_property(840001, 'Bank of Baroda / Nikol Branch', 'Seema Kumari (7486032609) | BOB-2953')
        contact = BankContact.objects.get(phone='7486032609')
        self.assertEqual((contact.institution, contact.name, contact.auction_ids), ('Bank of Baroda', 'Seema Kumari', ['840001']))

        prop.delete()
        Property.objects.filter(auction_id='840001').delete()
        self.assertTrue(BankContact.objects.filter(phone='7486032609', institution='Bank of Baroda').exists())

    def test_later_listings_enrich_instead_of_duplicating(self):
        save_property(840002, 'Bank of India', '', '9099931578', {'name': 'Authorised Officer, Bank of India'})
        save_property(840003, 'Bank of India / ARB AHMEDABAD', 'Deepak Pal (9099931578)', source='eAuctionsIndia')
        save_property(840004, 'Bank of India', 'Mr. Deepak Pal at Mobile Number 9099931578')

        contact = BankContact.objects.get(phone='9099931578')
        self.assertEqual(BankContact.objects.filter(phone='9099931578').count(), 1)
        self.assertEqual(contact.name, 'Deepak Pal')
        self.assertEqual(contact.names, ['Deepak Pal', 'Mr. Deepak Pal'])
        self.assertEqual(contact.auction_ids, ['840002', '840003', '840004'])
        self.assertEqual(contact.sources, ['baanknet.com', 'eAuctionsIndia'])
        self.assertEqual(contact.raw_bank_names, ['Bank of India', 'Bank of India / ARB AHMEDABAD'])

    def test_unnamed_bank_is_not_recorded(self):
        save_property(840005, 'Bank', 'Ramesh Jat (9351234567)')
        self.assertFalse(BankContact.objects.exists())

    def test_sync_command_backfills_from_existing_properties(self):
        make_properties('840006', bank='Canara Bank', contact_details='CHANDRA PRAKASH CHHIPA (8238091942)')
        self.assertFalse(BankContact.objects.exists())  # bulk_create skips the save signal
        out = io.StringIO()
        call_command('sync_bank_contacts', stdout=out)
        self.assertIn('1 new', out.getvalue())
        self.assertEqual(BankContact.objects.get().name, 'Chandra Prakash Chhipa')


class BankCoverageContactsReportTests(ApiTestCase):

    def setUp(self):
        super().setUp()
        self.admin = bearer(self.admin_token())

    def institution(self, report, name):
        return next(g for g in report['institutions'] if g['name'] == name)

    def test_tc_adm_020_contacts_listed_per_bank_with_shared_number_warning(self):
        save_property(850001, 'Canara Bank', 'CHANDRA PRAKASH CHHIPA (8238091942)')
        save_property(850002, 'Canara Bank', '', '9981840790')
        save_property(850003, 'Tata Capital Ltd.', 'Chandra Prakash Chhipa (8238091942)')

        report = self.get_json(URL, **self.admin)
        canara = self.institution(report, 'Canara Bank')
        self.assertEqual([(c['name'], c['phone']) for c in canara['contacts']],
                         [('Chandra Prakash Chhipa', '8238091942'), ('', '9981840790')], 'Named contacts first')
        self.assertEqual(canara['contacts'][0]['alsoListedUnder'], ['Tata Capital'])
        self.assertEqual(report['summary']['officerContacts'], 3)
        self.assertEqual(report['summary']['namedOfficerContacts'], 2)
        self.assertEqual(report['summary']['sharedNumbers'], 1)

    def test_tc_adm_021_helplines_excluded_and_expired_lenders_kept(self):
        for n, bank in enumerate(['Canara Bank', 'Bank of India', 'Axis Bank', 'UCO Bank', 'Indian Bank']):
            save_property(860000 + n, bank, f'Call centre 9000000001 | Officer {n}')
        save_property(860010, 'Karur Vysya Bank', 'Vijay Shetty (9123456780)')
        Property.objects.filter(auction_id='860010').delete()

        report = self.get_json(URL, **self.admin)
        self.assertEqual(report['summary']['excludedHelplineNumbers'], [{'phone': '9000000001', 'institutions': 5}])
        self.assertFalse(any(c['phone'] == '9000000001' for g in report['institutions'] for c in g['contacts']))
        kvb = self.institution(report, 'Karur Vysya Bank')
        self.assertEqual(kvb['properties'], 0)
        self.assertEqual(kvb['contacts'][0]['name'], 'Vijay Shetty')
