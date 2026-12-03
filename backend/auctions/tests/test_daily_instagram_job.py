from datetime import timedelta
from io import StringIO
from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.utils import timezone
from django.core.management import call_command
from auctions.models import Property, InstagramPost
from auctions.instagram.caption_generator import generate_caption
from auctions.instagram.creative_generator import clean_title_tokens


class DailyInstagramJobTests(TestCase):
    def setUp(self):
        future_date_1 = (timezone.now() + timedelta(days=10)).strftime('%d/%m/%Y')
        future_date_2 = (timezone.now() + timedelta(days=12)).strftime('%d/%m/%Y')
        # Create test properties with photo in photos list
        self.prop1 = Property(
            property_id='test_ig_001',
            title='Royal Heights 3 BHK Flat, SG Highway, Ahmedabad',
            city='Ahmedabad',
            bank='State Bank of India',
            reserve_price=4500000,
            open_market_value=6000000,
            emd_amount=450000,
            auction_date=future_date_1,
            possession_type='Physical Possession',
            property_type='Residential Flat',
            photos=['https://example.com/project-photo-sg-tower.jpg'],
            image_match_type='VERIFIED_SCHEME_PHOTO',
            has_verified_photo=True
        )
        super(Property, self.prop1).save()

        self.prop2 = Property(
            property_id='test_ig_002',
            title='Shivalik Arcade Commercial Office, Prahlad Nagar',
            city='Ahmedabad',
            bank='Bank of Baroda',
            reserve_price=8500000,
            open_market_value=11000000,
            emd_amount=850000,
            auction_date=future_date_2,
            possession_type='Physical Possession',
            property_type='Commercial Office',
            photos=['https://example.com/project-photo-shivalik.jpg'],
            image_match_type='VERIFIED_SCHEME_PHOTO',
            has_verified_photo=True
        )
        super(Property, self.prop2).save()

    @patch('requests.get')
    def test_post_daily_instagram_dry_run_executes_without_errors(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        out = StringIO()
        call_command('post_daily_instagram', '--dry-run', '--limit', '2', stdout=out)
        output = out.getvalue()
        self.assertIn('[Instagram Daily Job]', output)
        self.assertIn('Target: 2 properties', output)

    @patch('requests.get')
    def test_posted_properties_are_excluded_from_future_runs(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        # Mark prop1 as already PUBLISHED
        InstagramPost.objects.create(
            property=self.prop1,
            property_code=self.prop1.property_id,
            title=self.prop1.title,
            status='PUBLISHED',
            instagram_media_id='17899999999'
        )

        out = StringIO()
        call_command('post_daily_instagram', '--dry-run', '--limit', '1', stdout=out)
        output = out.getvalue()
        # prop1 should NOT be evaluated because it's already posted
        self.assertNotIn('test_ig_001', output)
        self.assertIn('test_ig_002', output)

    def test_captions_have_zero_vendor_mentions(self):
        prop_data = {
            'property_id': 'test_ig_003',
            'title': 'Goyal Intercity Flat, Drive-In Road, Ahmedabad',
            'city': 'Ahmedabad',
            'bank': 'Canara Bank',
            'reserve_price': 5200000,
            'emd_amount': 520000,
            'auction_date': '15 Dec 2026',
            'possession_type': 'Physical Possession'
        }
        caption = generate_caption(prop_data)
        self.assertIn('Canara Bank', caption)
        self.assertIn('Ahmedabad', caption)
        self.assertIn('52.00 Lakhs', caption)
        self.assertIn('SARFAESI', caption)

        for vendor in ['hecta', 'eauctionsindia', 'banknet', 'bankauctions.com']:
            self.assertNotIn(vendor, caption.lower())

    def test_clean_title_tokens_produces_readable_lines(self):
        l1, l2, loc = clean_title_tokens(
            'Flat No 402 B Wing Satyam Residency Opp Iscon Temple SG Highway Ahmedabad',
            city='Ahmedabad'
        )
        self.assertTrue(len(l1) > 0)
        self.assertTrue(len(l2) > 0)
        self.assertTrue(len(loc) > 0)
        self.assertIn('Ahmedabad', loc)

    @patch('requests.get')
    def test_category_filter_commercial_selects_commercial_property(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        out = StringIO()
        call_command('post_daily_instagram', '--dry-run', '--limit', '1', '--category', 'commercial', stdout=out)
        output = out.getvalue()
        self.assertIn("Category Filter 'COMMERCIAL'", output)
        self.assertIn('test_ig_002', output)
        self.assertNotIn('test_ig_001', output)

    @patch('requests.get')
    def test_safe_daily_limit_blocks_when_threshold_reached(self, mock_get):
        from django.utils import timezone
        # Create 18 published posts in the last 2 hours
        for i in range(18):
            InstagramPost.objects.create(
                property_code=f'limit_test_{i}',
                title=f'Test Property {i}',
                status='PUBLISHED',
                published_at=timezone.now()
            )

        out = StringIO()
        call_command('post_daily_instagram', '--dry-run', '--limit', '1', stdout=out)
        output = out.getvalue()
        self.assertIn('Safe Daily Limit', output)
        self.assertIn('Capping at 18', output)

    @patch('requests.get')
    def test_area_spotlight_targets_specific_locality(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        out = StringIO()
        call_command('post_daily_instagram', '--dry-run', '--limit', '1', '--category', 'area-spotlight', '--locality', 'sg highway', stdout=out)
        output = out.getvalue()
        self.assertIn('AREA SPOTLIGHT', output)
        self.assertIn('test_ig_001', output)

    @patch('requests.get')
    def test_top_discount_ranks_highest_discount(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        out = StringIO()
        call_command('post_daily_instagram', '--dry-run', '--limit', '1', '--category', 'top-discount', stdout=out)
        output = out.getvalue()
        self.assertIn('[TOP DISCOUNT]', output)
        self.assertIn('Below Market', output)

    @patch('requests.get')
    def test_three_day_cycle_executes(self, mock_get):
        mock_resp = MagicMock()
        mock_resp.status_code = 404
        mock_get.return_value = mock_resp

        out = StringIO()
        call_command('post_daily_instagram', '--dry-run', '--limit', '1', '--category', '3day-cycle', stdout=out)
        output = out.getvalue()
        self.assertIn('3-Day Content Cycle', output)


