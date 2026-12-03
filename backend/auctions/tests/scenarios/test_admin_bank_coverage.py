"""Admin 'Bank Coverage' tab: institutions covered and properties per institution (TC-ADM-016..018)."""
from django.test import SimpleTestCase

from auctions.bank_coverage import normalise_institution
from auctions.tests.helpers import ApiTestCase, bearer, make_properties

URL = '/api/v1/admin/bank-coverage'


class InstitutionNormalisationTests(SimpleTestCase):

    def test_branch_suffixes_spellings_and_legal_forms_merge(self):
        for raw in ('Bank of India', 'Bank of India / ARB AHMEDABAD', 'Bank of India / JAWAHAR CHOWK-2027'):
            self.assertEqual(normalise_institution(raw), ('Bank of India', 'Public Sector Bank'))
        for raw in ('LIC HOUSING FINANCE LIMITED', 'LIC Housing Finance Ltd', 'LIC Housing Finance Limited / Narol Branch'):
            self.assertEqual(normalise_institution(raw)[0], 'LIC Housing Finance')
        for raw in ('arcil', 'arcil / Narol Branch', 'Asset Reconstruction Company (India) Ltd. (Arcil)'):
            self.assertEqual(normalise_institution(raw), ('ARCIL (Asset Reconstruction Co. India)', 'Asset Reconstruction (ARC)'))
        for raw in ('Authum Investment& Infrastructure Limited', 'Authum Investment & Infrastructure Ltd / Kali Branch'):
            self.assertEqual(normalise_institution(raw)[0], 'Authum Investment & Infrastructure')
        self.assertEqual(normalise_institution('Indiabulls Housing Finance Ltd')[0],
                         normalise_institution('Sammaan Capital Ltd')[0])

    def test_specific_names_win_over_generic_ones(self):
        self.assertEqual(normalise_institution('Central Bank of India')[0], 'Central Bank of India')
        self.assertEqual(normalise_institution('State Bank of India / SARB AHMEDABAD-05181')[0], 'State Bank of India')
        self.assertEqual(normalise_institution('PNB Housing Finance / Vinzol Branch'), ('PNB Housing Finance', 'Housing Finance'))
        self.assertEqual(normalise_institution('Punjab National Bank / ARMB AHMEDABAD 451700')[0], 'Punjab National Bank')
        self.assertEqual(normalise_institution('Indian Overseas Bank / SPECIALISED ARM BRANCH')[0], 'Indian Overseas Bank')
        self.assertEqual(normalise_institution('Tata Capital Housing Finance Ltd')[0], 'Tata Capital Housing Finance')
        self.assertEqual(normalise_institution('Tata Capital Ltd.'), ('Tata Capital', 'NBFC'))

    def test_placeholders_tribunals_and_unknown_lenders(self):
        for raw in ('', 'Bank', 'Scheduled Bank', 'deb'):
            self.assertEqual(normalise_institution(raw)[1], 'Not specified')
        self.assertEqual(normalise_institution('Debts Recovery Tribunal-II Ahmedabad / Punjab National Bank')[0],
                         'Debts Recovery Tribunal (DRT)')
        self.assertEqual(normalise_institution('nclt ordered assets')[1], 'Tribunal / Court / Liquidator')
        self.assertEqual(normalise_institution('Shivalik Small Finance Bank Ltd'),
                         ('Shivalik Small Finance Bank', 'Small Finance / Co-op / Foreign Bank'))
        self.assertEqual(normalise_institution('RBL Bank Limited'), ('RBL Bank', 'Private Bank'))
        self.assertEqual(normalise_institution('SARASWAT CO-OPERATIVE BANK LTD.'),
                         ('Saraswat Co-Operative Bank', 'Small Finance / Co-op / Foreign Bank'))
        self.assertEqual(normalise_institution('Ashv Finance Private Limited'), ('Ashv Finance', 'NBFC'))


class AdminBankCoverageReportTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('830001', '830002', bank='Bank of Baroda / Nikol Branch', source='baanknet.com',
                        has_verified_photo=True, image_match_type='BANK_SURVEYOR_PHOTO')
        make_properties('830003', bank='Bank of Baroda', source='eAuctionsIndia', possession_type='Symbolic Possession',
                        reserve_price=1500000, auction_date='01-01-2020 11:00 AM')
        make_properties('830004', bank='LIC HOUSING FINANCE LIMITED', source='FindAuction.in')
        make_properties('830005', bank='Debts Recovery Tribunal', source='FindAuction.in')
        make_properties('830006', bank='Bank', source='banksauctions.com')

    def setUp(self):
        super().setUp()
        self.admin = bearer(self.admin_token())

    def institution(self, report, name):
        return next(g for g in report['institutions'] if g['name'] == name)

    def test_tc_adm_016_only_admins_can_view_bank_coverage(self):
        self.get_json(URL, expected_status=403)
        self.get_json(URL, expected_status=403, **bearer(self.signup('9876543210', 'Investor')['token']))

    def test_tc_adm_017_summary_counts_institutions_and_banks(self):
        summary = self.get_json(URL, **self.admin)['summary']
        self.assertEqual(summary['institutionsCovered'], 2, 'Bank of Baroda + LIC HFL; DRT and "Bank" are not lenders')
        self.assertEqual(summary['banksCovered'], 1)
        self.assertEqual(summary['tribunalSellers'], 1)
        self.assertEqual(summary['totalProperties'], 6)
        self.assertEqual(summary['propertiesWithUnspecifiedBank'], 1)
        self.assertEqual(summary['rawNameVariants'], 5)

    def test_tc_adm_018_properties_per_institution(self):
        report = self.get_json(URL, **self.admin)
        self.assertEqual(report['institutions'][0]['name'], 'Bank of Baroda', 'Sorted by property count')
        self.assertEqual(report['institutions'][-1]['type'], 'Not specified', 'Unspecified bank listed last')

        bob = self.institution(report, 'Bank of Baroda')
        self.assertEqual(bob['properties'], 3)
        self.assertEqual(bob['physicalPossession'], 2)
        self.assertEqual(bob['upcomingAuctions'], 2)
        self.assertEqual(bob['noPhoto'], 1)
        self.assertEqual(bob['reserveMin'], 1500000)
        self.assertEqual(bob['reserveMax'], 2600000)
        self.assertEqual(bob['portals'], [{'name': 'Baanknet (PSB Alliance)', 'count': 2}, {'name': 'eAuctionsIndia', 'count': 1}])
        self.assertEqual(bob['nameVariants'], [{'raw': 'Bank of Baroda / Nikol Branch', 'count': 2}, {'raw': 'Bank of Baroda', 'count': 1}])
        self.assertEqual(self.institution(report, 'LIC Housing Finance')['type'], 'Housing Finance')
