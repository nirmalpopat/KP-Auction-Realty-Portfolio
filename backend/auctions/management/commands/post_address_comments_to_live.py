import time
from django.core.management.base import BaseCommand
from auctions.models import InstagramPost
from auctions.instagram.deal_enricher import extract_rich_deal_metadata
from auctions.instagram.instagram_client import InstagramClient


class Command(BaseCommand):
    help = "Injects an official pinned address & tender kit comment on already published Instagram posts."

    def add_arguments(self, parser):
        parser.add_argument('--limit', type=int, default=15, help='Number of posts to update (default: 15)')
        parser.add_argument('--dry-run', action='store_true', help='Preview comments without posting to Instagram')

    def handle(self, *args, **options):
        limit = options.get('limit', 15)
        dry_run = options.get('dry_run', False)

        client = InstagramClient()
        if not client.access_token:
            self.stdout.write(self.style.ERROR("No valid Meta access token found."))
            return

        posts = list(
            InstagramPost.objects.filter(status='PUBLISHED')
            .exclude(property__isnull=True)
            .exclude(instagram_media_id__isnull=True)
            .exclude(instagram_media_id='')
            .order_by('-published_at')[:limit]
        )

        self.stdout.write(f"Evaluating {len(posts)} published posts for address comment enhancement...\n")

        for idx, p in enumerate(posts, start=1):
            prop = p.property
            rich = extract_rich_deal_metadata(prop)
            scheme = rich.get('scheme') or (prop.property_type or 'Asset')
            unit = rich.get('unit') or ''
            loc_str = rich.get('location_str') or f"{prop.city}, Gujarat"
            res_val = float(prop.reserve_price or 0)
            price_text = f"₹ {res_val/100000:.2f} Lakhs" if res_val >= 100000 else f"₹ {res_val:,.0f}"

            comment_msg = (
                f"📍 VERIFIED PROPERTY DETAILS & ADDRESS:\n"
                f"🏢 Project / Scheme: {scheme}\n"
                f"{'🚪 Unit / Flat: ' + unit + chr(10) if unit else ''}"
                f"🗺️ Exact Address: {loc_str}\n"
                f"🏦 Bank: {prop.bank}\n"
                f"💰 Reserve Price: {price_text}\n"
                f"────────────────────\n"
                f"💬 Comment 'DEAL' or DM us to receive the full statutory SARFAESI notice PDF & Google Maps location pin!"
            )

            self.stdout.write("=" * 65)
            self.stdout.write(f"[{idx}/{len(posts)}] Post ID {p.id} (Media ID: {p.instagram_media_id})")
            self.stdout.write(f"Link: {p.slide1_url or 'https://instagram.com/p/' + str(p.instagram_media_id)}")
            self.stdout.write(f"Comment Preview:\n{comment_msg}\n")

            if dry_run:
                self.stdout.write(self.style.SUCCESS("  [DRY RUN] Skipped posting comment."))
            else:
                res = client.post_comment(p.instagram_media_id, comment_msg)
                if 'id' in res:
                    self.stdout.write(self.style.SUCCESS(f"  ✅ Comment Posted! (Comment ID: {res['id']})"))
                else:
                    self.stdout.write(self.style.WARNING(f"  ⚠️ Could not post comment: {res}"))
                time.sleep(3)
