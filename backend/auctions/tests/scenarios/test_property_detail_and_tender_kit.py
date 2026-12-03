"""Property detail dossier and tender kit download (TC-PDP-*, API-02-008..010, ERR-002, BOUND-005)."""
from auctions.models import Property
from auctions.tests.helpers import ApiTestCase, make_properties


class PropertyDetailAndTenderKitScenarioTests(ApiTestCase):

    @classmethod
    def setUpTestData(cls):
        make_properties('740001', '740002')
        Property.objects.filter(auction_id='740001').update(
            emd_deadline='20-12-2026 05:00 PM',
            primary_phone='+91 98250 00000',
            borrower='M/s Example Traders',
            service_provider='e-Procurement Technologies',
        )

    def test_api_02_008_tc_pdp_005_to_011_detail_dossier(self):
        by_auction = self.get_json('/api/v1/properties/740001')['data']
        by_property = self.get_json('/api/v1/properties/eauc_740001/')['data']
        self.assertEqual(by_auction['auctionId'], '740001')
        self.assertEqual(by_property['auctionId'], '740001')
        self.assertEqual(by_auction['borrower'], 'M/s Example Traders')
        for key in (
            'reservePrice', 'emd', 'auctionDate', 'emdDeadline', 'serviceProvider',      # TC-PDP-005
            'assetCategory', 'propertyType', 'possessionType', 'city', 'pincode',        # TC-PDP-006
            'bank', 'branch', 'authorisedOfficer', 'contactDetails',                     # TC-PDP-007
            'latitude', 'longitude',                                                     # TC-PDP-008
            'aiDueDiligence',                                                            # TC-PDP-009
            'jantriAnalysis', 'capitalFlow', 'possessionTimeline',                       # TC-PDP-010
            'auctionDocuments', 'statutoryNoticePdf',                                    # TC-PDP-011
        ):
            self.assertIn(key, by_auction)

    def test_api_02_009_err_002_unknown_property_returns_404(self):
        data = self.get_json('/api/v1/properties/INVALID', expected_status=404)
        self.assertFalse(data['success'])
        self.assertIn('not found', data['error'])

    def test_api_02_010_tc_pdp_014_tender_kit_pdf_download(self):
        resp = self.client.get('/api/v1/properties/740001/tender-kit')
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp['Content-Type'], 'application/pdf')
        self.assertIn('attachment; filename="SARFAESI_Tender_Kit_740001.pdf"', resp['Content-Disposition'])
        self.assertTrue(resp.content.startswith(b'%PDF'))

        self.assertEqual(self.client.get('/api/v1/properties/INVALID/tender-kit').status_code, 404)

    def test_bound_005_property_with_blank_optional_fields_still_renders(self):
        prop = Property.objects.get(auction_id='740002')
        self.assertEqual(prop.emd_deadline, '')
        self.assertEqual(prop.primary_phone, '')
        self.assertEqual(prop.borrower, '')

        resp = self.client.get('/api/v1/properties/740002/tender-kit')
        self.assertEqual(resp.status_code, 200)
        self.assertTrue(resp.content.startswith(b'%PDF'))
        self.assertEqual(self.get_json('/api/v1/properties/740002')['data']['auctionId'], '740002')
