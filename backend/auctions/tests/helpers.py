"""
Shared fixtures for the scenario and user-journey API test suites.

Named outside the ``test*.py`` discovery pattern so Django does not collect it as a test module.
"""
import io
import re
from pathlib import Path

from django.core.management import call_command
from django.test import Client, TestCase

from auctions.models import Property
from auctions.views import clear_catalog_cache, get_website_ready_queryset

ADMIN_MOBILE = '9999999999'


def rupees(value):
    """Converts an API price such as '₹27,88,000' or '2788000.00' into an int number of rupees."""
    text = str(value or '').split('.')[0]
    digits = re.sub(r'\D', '', text)
    return int(digits) if digits else 0


def bearer(token):
    return {'HTTP_AUTHORIZATION': f'Bearer {token}'}


CATALOG_FIXTURE = Path(__file__).resolve().parent / 'fixtures' / 'eauctions_catalog_52.json'


def load_catalog():
    """Loads the 52-property eAuctionsIndia + Baanknet test catalog (tracked in git, so CI has it too)."""
    call_command('load_properties', file=str(CATALOG_FIXTURE), stdout=io.StringIO())


def ready_queryset():
    return get_website_ready_queryset()


def make_properties(*auction_ids, **overrides):
    """
    Inserts minimal website-ready properties via bulk_create, which skips Property.save() and its
    photo-accuracy engine, so auth / portfolio / admin tests do not pay the full catalog load cost.
    """
    rows = []
    for idx, aid in enumerate(auction_ids):
        fields = {
            'property_id': f'eauc_{aid}',
            'auction_id': str(aid),
            'title': f'Residential Flat #{aid} in Paldi, Ahmedabad',
            'city': 'Ahmedabad',
            'bank': 'Bank of Baroda',
            'branch': 'Paldi Branch',
            'asset_category': 'Residential',
            'possession_type': 'Physical Possession',
            'reserve_price': 2500000 + idx * 100000,
            'emd_amount': 250000 + idx * 10000,
            'auction_date': '30-12-2026 11:00 AM',
            'is_website_ready': True,
        }
        fields.update(overrides)
        rows.append(Property(**fields))
    return Property.objects.bulk_create(rows)


class ApiTestCase(TestCase):
    """
    Base class: views keep a 60-second module-level response cache (_CATALOG_CACHE) that survives
    the per-test transaction rollback, so it must be cleared before every test.
    """

    def setUp(self):
        clear_catalog_cache()
        self.client = Client()

    def get_json(self, path, expected_status=200, **extra):
        resp = self.client.get(path, **extra)
        self.assertEqual(resp.status_code, expected_status, f'GET {path} -> {resp.status_code}: {resp.content[:300]!r}')
        return resp.json()

    def post_json(self, path, payload=None, expected_status=200, **extra):
        resp = self.client.post(path, data=payload or {}, content_type='application/json', **extra)
        self.assertEqual(resp.status_code, expected_status, f'POST {path} -> {resp.status_code}: {resp.content[:300]!r}')
        return resp.json()

    def put_json(self, path, payload=None, expected_status=200, **extra):
        resp = self.client.put(path, data=payload or {}, content_type='application/json', **extra)
        self.assertEqual(resp.status_code, expected_status, f'PUT {path} -> {resp.status_code}: {resp.content[:300]!r}')
        return resp.json()

    def signup(self, mobile, first_name='Test', **extra):
        payload = {'mobile': mobile, 'firstName': first_name, **extra}
        return self.post_json('/api/v1/auth/signup', payload)

    def admin_token(self):
        return self.post_json('/api/v1/auth/admin-login', {'mobile': ADMIN_MOBILE, 'password': 'Kp@11111'})['token']

    def chat(self, message, history=None):
        data = self.post_json('/api/v1/chat', {'message': message, 'history': history or []})
        self.assertTrue(data['success'], f'Chat failed for {message!r}')
        return data

    def all_catalog_pages(self, query=''):
        """Walks every page of /api/v1/properties for a query string and returns the flat list of cards."""
        sep = '&' if query else ''
        first = self.get_json(f'/api/v1/properties/?{query}{sep}page=1&limit=100')
        cards = list(first['data'])
        for page in range(2, first['totalPages'] + 1):
            cards += self.get_json(f'/api/v1/properties/?{query}{sep}page={page}&limit=100')['data']
        return cards
