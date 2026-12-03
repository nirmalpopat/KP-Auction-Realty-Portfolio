"""Portal pins that contradict named suburbs must not be treated as PORTAL_PIN."""
from django.test import SimpleTestCase

from auctions.accuracy_engine import portal_pin_agrees_with_listing_text


class PortalPinLocalityVetoTests(SimpleTestCase):
    def test_hecta_gota_pin_rejected_for_naroda_aagman(self):
        # Live hecta.co list GPS for listing 181353 (Aagman Residency, Naroda) — west of Naroda.
        self.assertFalse(
            portal_pin_agrees_with_listing_text(
                23.0955658,
                72.5395235,
                "Flat In, Aagman Residency, Naroda, Ahmedabad",
                "Flat No. B 501, 5th Floor, Aagman Residency, Naroda,Asarva, Ahmedabad",
            )
        )

    def test_aagman_building_pin_accepted_for_naroda(self):
        self.assertTrue(
            portal_pin_agrees_with_listing_text(
                23.076774,
                72.66727,
                "Flat In, Aagman Residency, Naroda, Ahmedabad",
                "Aagman Residency, Naroda, Asarva, Ahmedabad",
            )
        )

    def test_kalol_pin_not_vetoed_by_gandhinagar_city_token(self):
        self.assertTrue(
            portal_pin_agrees_with_listing_text(
                23.242278,
                72.499,
                "Flat No. A/102, Shree Balaji Laxmi Aagral, Kalol, Gandhinagar",
            )
        )
