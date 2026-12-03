import json
from datetime import datetime
from unittest.mock import MagicMock, patch

from django.core.management import call_command
from django.test import RequestFactory, TestCase

from auctions.instagram.auction_completion import (
    COMPLETED_BANNER,
    IST,
    build_completed_caption,
    build_completed_comment,
    extract_post_auction_end,
    parse_auction_datetime,
    process_completed_auction_posts,
)
from auctions.instagram.webhook_view import instagram_webhook
from auctions.models import InstagramPost, Property


class AuctionCompletionTests(TestCase):
    def setUp(self):
        self.expired_prop = Property.objects.create(
            property_id="test_exp_1",
            auction_id="exp_1",
            title="Expired Flat, Bopal, Ahmedabad",
            city="Ahmedabad",
            bank="State Bank of India",
            asset_category="Residential",
            possession_type="Physical Possession",
            reserve_price=4500000,
            auction_date="17-11-2026 11:00 AM",
            auction_end_date="17-11-2026 04:00 PM",
        )
        self.upcoming_prop = Property.objects.create(
            property_id="test_up_1",
            auction_id="up_1",
            title="Upcoming Office, SG Highway, Ahmedabad",
            city="Ahmedabad",
            bank="Bank of Baroda",
            asset_category="Commercial",
            possession_type="Physical Possession",
            reserve_price=7500000,
            auction_date="28-11-2026 11:00 AM",
            auction_end_date="28-11-2026 05:00 PM",
        )
        self.expired_post = InstagramPost.objects.create(
            property=self.expired_prop,
            property_code=self.expired_prop.property_id,
            title=self.expired_prop.title,
            bank=self.expired_prop.bank,
            city="Ahmedabad",
            media_type="IMAGE",
            instagram_media_id="18000000000000001",
            caption="🚨 UPCOMING BANK AUCTION DEAL 🚨\n\n📅 Auction Date: 17-11-2026 11:00 AM",
            status="PUBLISHED",
        )
        self.orphaned_expired_post = InstagramPost.objects.create(
            property=None,
            property_code="test_orphan_exp",
            title="Purged Property",
            bank="HDFC Bank",
            city="Gandhinagar",
            media_type="IMAGE",
            instagram_media_id="18000000000000002",
            caption="🚨 UPCOMING BANK AUCTION DEAL 🚨\n\n📅 Auction Date: 16-11-2026 10:00 AM",
            status="PUBLISHED",
        )
        self.upcoming_post = InstagramPost.objects.create(
            property=self.upcoming_prop,
            property_code=self.upcoming_prop.property_id,
            title=self.upcoming_prop.title,
            bank=self.upcoming_prop.bank,
            city="Ahmedabad",
            media_type="IMAGE",
            instagram_media_id="18000000000000003",
            caption="🚨 UPCOMING BANK AUCTION DEAL 🚨\n\n📅 Auction Date: 28-11-2026 11:00 AM",
            status="PUBLISHED",
        )

    def test_parse_auction_datetime_formats(self):
        dt1, has_time1 = parse_auction_datetime("25-11-2026 01:00 PM")
        self.assertTrue(has_time1)
        self.assertEqual(dt1, datetime(2026, 11, 25, 13, 0, tzinfo=IST))

        dt2, has_time2 = parse_auction_datetime("2026-11-18")
        self.assertFalse(has_time2)
        self.assertEqual(dt2, datetime(2026, 11, 18, 23, 59, 59, tzinfo=IST))

        dt3, _ = parse_auction_datetime("30 Nov 2026")
        self.assertEqual(dt3, datetime(2026, 11, 30, 23, 59, 59, tzinfo=IST))

        dt4, _ = parse_auction_datetime("25-11-2026 11:00 AM to 04:00 PM")
        self.assertEqual(dt4, datetime(2026, 11, 25, 16, 0, tzinfo=IST))

        dt_bad, _ = parse_auction_datetime("Upcoming")
        self.assertIsNone(dt_bad)

    def test_extract_post_auction_end_uses_property_then_caption_fallback(self):
        raw1, dt1 = extract_post_auction_end(self.expired_post)
        self.assertEqual(raw1, "17-11-2026 04:00 PM")
        self.assertEqual(dt1, datetime(2026, 11, 17, 16, 0, tzinfo=IST))

        raw2, dt2 = extract_post_auction_end(self.orphaned_expired_post)
        self.assertEqual(raw2, "16-11-2026 10:00 AM")
        self.assertEqual(dt2, datetime(2026, 11, 16, 10, 0, tzinfo=IST))

    def test_build_completed_caption_is_idempotent(self):
        c1 = build_completed_caption(self.expired_post.caption, "17-11-2026 04:00 PM")
        self.assertIn(COMPLETED_BANNER, c1)
        self.assertNotIn("UPCOMING BANK AUCTION DEAL", c1)
        self.assertEqual(build_completed_caption(c1, "17-11-2026 04:00 PM"), c1)

    def test_dry_run_makes_no_changes(self):
        now_ist = datetime(2026, 11, 18, 18, 0, tzinfo=IST)
        summary = process_completed_auction_posts(now_ist=now_ist, dry_run=True)
        self.assertEqual(summary["checked"], 3)
        self.assertEqual(summary["expired"], 2)
        self.assertEqual(summary["updated_db"], 0)
        self.assertEqual(summary["skipped_upcoming"], 1)

        self.expired_post.refresh_from_db()
        self.assertEqual(self.expired_post.status, "PUBLISHED")

    def test_marks_expired_posts_completed_and_updates_instagram_idempotently(self):
        now_ist = datetime(2026, 11, 18, 18, 0, tzinfo=IST)
        mock_client = MagicMock()
        mock_client.access_token = "fake_token"
        mock_client.mark_post_auction_completed.side_effect = [
            {"caption_updated": False, "comment_id": "cmt_101", "error": None},
            {"caption_updated": False, "comment_id": "cmt_102", "error": None},
        ]

        summary = process_completed_auction_posts(
            now_ist=now_ist,
            dry_run=False,
            skip_instagram=False,
            delay_sec=0,
            client=mock_client,
        )
        self.assertEqual(summary["expired"], 2)
        self.assertEqual(summary["updated_db"], 2)
        self.assertEqual(summary["updated_instagram"], 2)
        self.assertEqual(summary["skipped_upcoming"], 1)
        self.assertEqual(mock_client.mark_post_auction_completed.call_count, 2)

        self.expired_post.refresh_from_db()
        self.orphaned_expired_post.refresh_from_db()
        self.upcoming_post.refresh_from_db()

        self.assertEqual(self.expired_post.status, "COMPLETED")
        self.assertEqual(self.expired_post.completion_comment_id, "cmt_101")
        self.assertIn(COMPLETED_BANNER, self.expired_post.caption)
        self.assertIsNotNone(self.expired_post.auction_completed_at)

        self.assertEqual(self.orphaned_expired_post.status, "COMPLETED")
        self.assertEqual(self.orphaned_expired_post.completion_comment_id, "cmt_102")

        self.assertEqual(self.upcoming_post.status, "PUBLISHED")
        self.assertEqual(self.upcoming_post.auction_end_date, "28-11-2026 05:00 PM")

        # Second run must be completely idempotent (0 newly expired, 0 extra IG calls)
        summary2 = process_completed_auction_posts(
            now_ist=now_ist,
            dry_run=False,
            skip_instagram=False,
            delay_sec=0,
            client=mock_client,
        )
        self.assertEqual(summary2["expired"], 0)
        self.assertEqual(summary2["updated_db"], 0)
        self.assertEqual(mock_client.mark_post_auction_completed.call_count, 2)

    def test_management_command_skip_instagram(self):
        call_command("update_completed_auctions", "--skip-instagram", "--as-of", "2026-11-18 19:00")
        self.expired_post.refresh_from_db()
        self.upcoming_post.refresh_from_db()
        self.assertEqual(self.expired_post.status, "COMPLETED")
        self.assertEqual(self.upcoming_post.status, "PUBLISHED")

    @patch("auctions.instagram.webhook_view.InstagramClient")
    def test_webhook_replies_with_completed_notice_for_completed_post(self, mock_client_cls):
        self.expired_post.status = "COMPLETED"
        self.expired_post.save(update_fields=["status"])

        mock_client = mock_client_cls.return_value
        payload = {
            "entry": [
                {
                    "changes": [
                        {
                            "field": "comments",
                            "value": {
                                "id": "comment_999",
                                "text": "DEAL",
                                "from": {"username": "investor_raj"},
                                "media": {"id": self.expired_post.instagram_media_id},
                            },
                        }
                    ]
                }
            ]
        }
        req = RequestFactory().post(
            "/api/instagram/webhook",
            data=json.dumps(payload),
            content_type="application/json",
        )
        resp = instagram_webhook(req)
        self.assertEqual(resp.status_code, 200)
        dm_text = mock_client.send_private_dm_to_commenter.call_args[0][1]
        reply_text = mock_client.reply_to_comment.call_args[0][1]
        self.assertIn("completed", dm_text.lower())
        self.assertIn("completed", reply_text.lower())
