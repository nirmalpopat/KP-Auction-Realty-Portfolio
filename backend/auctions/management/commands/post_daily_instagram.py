import os
import sys
import time
import requests
from datetime import datetime, date
from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.conf import settings
from django.utils import timezone

from auctions.models import Property, InstagramPost
from auctions.instagram.creative_generator import generate_feed_post, clean_title_tokens
from auctions.instagram.caption_generator import generate_caption
from auctions.instagram.instagram_client import InstagramClient
from auctions.instagram.deal_enricher import extract_rich_deal_metadata
from auctions.instagram.preflight_verifier import InstagramPreFlightVerifier

try:
    from verify_auction_poster import PosterVerifier
except ImportError:
    # If not on sys.path, resolve from backend base dir
    sys.path.append(str(settings.BASE_DIR))
    from verify_auction_poster import PosterVerifier


def select_best_building_photo(prop):
    """
    Selects the authentic architectural project/building elevation photo.
    Prioritizes:
    1. Verified Scheme / Project Elevation Photos from portals (Magicbricks, 99acres, AddressBox, OneStopProperty)
    2. Photos with explicit project/elevation keywords in filename.
    3. Rejects small door locks, electricity meters, legal notices, and street gates.
    """
    photos = prop.photos if isinstance(prop.photos, list) else []

    project_keywords = [
        'project-photo', 'project', 'elevation', 'tower', 'facade',
        'exterior', 'scheme', 'staticmb', '99acres', 'addressbox',
        'onestopproperty', 'a2zproperty'
    ]
    negative_keywords = ['seal', 'lock', 'meter', 'notice', 'document', 'floor_plan', 'screenshot']

    # 1. Search photo list for true architectural project photos
    for p_url in photos:
        p_lower = str(p_url).lower()
        if any(kw in p_lower for kw in project_keywords) and not any(neg in p_lower for neg in negative_keywords):
            return p_url

    # 2. If property has VERIFIED_SCHEME_PHOTO, use real_photo_url
    if prop.image_match_type == 'VERIFIED_SCHEME_PHOTO' and prop.real_photo_url:
        return prop.real_photo_url

    # 3. Otherwise return real_photo_url or image_url
    return prop.real_photo_url or prop.image_url or (photos[0] if photos else None)


def is_auction_active_or_upcoming(prop):
    """
    Checks if an auction date is in the future or within upcoming schedule.
    Filters out properties where auction date is clearly in the past.
    """
    raw_date = prop.auction_date
    if not raw_date:
        return True  # If not specified, assume upcoming

    today = date.today()
    s = str(raw_date).strip()

    # Try common formats: 'DD/MM/YYYY', 'YYYY-MM-DD', 'DD-MM-YYYY'
    for fmt in ('%d/%m/%Y', '%Y-%m-%d', '%d-%m-%Y', '%d %b %Y', '%d %B %Y'):
        try:
            d = datetime.strptime(s[:11].strip(), fmt).date()
            if d < today:
                return False
            return True
        except (ValueError, TypeError):
            continue

    return True


CATEGORY_PILLARS = ['residential', 'commercial', 'industrial', 'plot', 'budget']

POPULAR_LOCALITIES = [
    'Thaltej', 'Gota', 'Bopal', 'Bodakdev', 'Satellite', 'Prahlad Nagar',
    'Navrangpura', 'Paldi', 'Vastral', 'Naroda', 'Maninagar', 'Chandkheda',
    'Motera', 'Sanand', 'Vatva'
]


def classify_property_category(prop):
    """
    Classifies property into a canonical Instagram marketing pillar:
    - 'plot': Land, Plot, Agriculture, NA Plot
    - 'commercial': Shop, Showroom, Office, Retail
    - 'industrial': Shed, Factory, Warehouse, Godown, GIDC
    - 'budget': Residential deals <= 35 Lakhs
    - 'residential': Flats, Villas, Tenements, Apartments (> 35 Lakhs)
    """
    comb = f"{prop.title or ''} {prop.property_type or ''} {prop.description or ''}".lower()
    res_val = float(prop.reserve_price or 0)

    if any(k in comb for k in ['plot', 'land', 'fp no', 'agricultural', 'survey no']):
        return 'plot'
    if any(k in comb for k in ['shop', 'showroom', 'retail', 'office', 'commercial']):
        return 'commercial'
    if any(k in comb for k in ['industrial', 'shed', 'factory', 'godown', 'warehouse', 'gidc']):
        return 'industrial'
    if 0 < res_val <= 3500000:
        return 'budget'
    return 'residential'



class Command(BaseCommand):
    help = (
        "Publishes Bank Auction deals to Instagram as luxury 1080x1350 feed posters with official bank logos, "
        "verified building photos, market upside calculations, and tracks all history in the InstagramPost database table."
    )

    def add_arguments(self, parser):
        parser.add_argument('--property-id', type=str, help='Specific property ID to post')
        parser.add_argument('--limit', type=int, default=1, help='Number of new properties to publish per run (default: 1)')
        parser.add_argument('--delay', type=int, default=60, help='Seconds to wait between posts for Meta safety (default: 60)')
        parser.add_argument('--dry-run', action='store_true', help='Generate creatives and captions without publishing to Meta API')
        parser.add_argument('--force', action='store_true', help='Force posting even if property was previously published or throttled')
        parser.add_argument('--token', type=str, default=None, help='Custom Meta access token to override environment')
        parser.add_argument(
            '--category',
            type=str,
            default='round-robin',
            choices=[
                'round-robin', 'auto', '3day-cycle',
                'area-spotlight', 'locality-spotlight', 'locality',
                'top-discount', 'discount',
                'residential', 'commercial', 'industrial', 'plot', 'budget', 'any'
            ],
            help='Filter deals by 3-day cycle, area spotlight, top discount, asset category, or round-robin rotation'
        )
        parser.add_argument(
            '--locality',
            type=str,
            default=None,
            help='Target specific locality for area-spotlight (e.g. thaltej, gota, bopal, paldi, vastral)'
        )

    def get_posted_ids(self):
        """Query posted property IDs directly from the database table."""
        posted_codes = set(
            InstagramPost.objects.filter(
                status__in=['PUBLISHED', 'COMPLETED']
            ).values_list('property_code', flat=True)
        )
        posted_props = set(
            InstagramPost.objects.filter(
                status__in=['PUBLISHED', 'COMPLETED'],
                property__isnull=False
            ).values_list('property__property_id', flat=True)
        )
        with_media = set(
            InstagramPost.objects.filter(
                instagram_media_id__isnull=False
            ).exclude(instagram_media_id='').values_list('property_code', flat=True)
        )
        return posted_codes | posted_props | with_media

    def record_published_post(self, prop, media_id, permalink, caption, slide1_url=None, slide2_url=None, story_url=None):
        """Record the publication audit log in the Django DB table."""
        end_date_val = (prop.auction_end_date or prop.auction_date or '')[:100]
        InstagramPost.objects.update_or_create(
            property_code=prop.property_id,
            defaults={
                'property': prop,
                'title': prop.title[:255] if prop.title else '',
                'bank': prop.bank[:150] if prop.bank else '',
                'city': prop.city[:100] if prop.city else 'Ahmedabad',
                'media_type': 'IMAGE',
                'instagram_media_id': media_id,
                'caption': caption,
                'slide1_url': slide1_url or permalink or '',
                'slide2_url': slide2_url or '',
                'story_url': story_url or '',
                'auction_end_date': end_date_val,
                'status': 'PUBLISHED',
                'published_at': timezone.now(),
                'error_message': None
            }
        )

    def record_failed_post(self, prop, error_msg):
        InstagramPost.objects.update_or_create(
            property_code=prop.property_id,
            defaults={
                'property': prop,
                'title': prop.title[:255] if prop.title else '',
                'bank': prop.bank[:150] if prop.bank else '',
                'city': prop.city[:100] if prop.city else 'Ahmedabad',
                'media_type': 'IMAGE',
                'status': 'FAILED',
                'published_at': timezone.now(),
                'error_message': str(error_msg)[:500]
            }
        )

    def handle(self, *args, **options):
        limit = options.get('limit', 1)
        delay = options.get('delay', 60)
        dry_run = options.get('dry_run', False)
        force = options.get('force', False)
        target_prop_id = options.get('property_id')
        custom_token = options.get('token')
        category_opt = (options.get('category') or 'round-robin').lower()
        target_locality = (options.get('locality') or '').strip()

        # 3-Day Rotating Content Cadence:
        # Day 0: Locality Area Spotlight — Top Discount Property (e.g. Best in Naroda / Vastral / Thaltej / Gota / etc.)
        # Day 1 & Day 2: Regular Asset Pillar Round-Robin (Commercial / Industrial / Residential / Budget)
        if category_opt in ['3day-cycle', '3day', 'cycle']:
            cycle_idx = (timezone.now().date() - date(2026, 1, 1)).days % 3
            if cycle_idx == 0:
                category_opt = 'area-spotlight'
                self.stdout.write(self.style.NOTICE(f"📅 3-Day Content Cycle [Day #1 of 3]: Special Feature Day -> 'AREA-SPOTLIGHT (TOP DISCOUNT)'"))
            else:
                category_opt = 'round-robin'
                self.stdout.write(self.style.NOTICE(f"📅 3-Day Content Cycle [Day #{cycle_idx + 1} of 3]: Regular Deal Flow Day -> 'ROUND-ROBIN (ASSET PILLARS)'"))

        if custom_token:
            os.environ['BANK_AUCTION_AUTO_META_TOKEN'] = custom_token

        self.stdout.write(self.style.SUCCESS(f"\n🚀 [Instagram Daily Job] Starting batch publication (Target: {limit} properties, Category: {category_opt})..."))

        # Internal Rate Limit Guard: Safe Daily Limit below Meta 25-post hard ceiling
        from datetime import timedelta
        recent_24h_posts = InstagramPost.objects.filter(
            status='PUBLISHED',
            published_at__gte=timezone.now() - timedelta(hours=24)
        ).count()
        last_post = InstagramPost.objects.filter(
            status='PUBLISHED'
        ).order_by('-published_at').first()

        self.stdout.write(f"📊 Rolling 24-Hour Published History: {recent_24h_posts} posts published.")
        SAFE_24H_CAP = 18
        if recent_24h_posts >= SAFE_24H_CAP and not force:
            self.stdout.write(self.style.WARNING(
                f"🛑 Safe Daily Limit: {recent_24h_posts} posts already published in the last 24 hours. "
                f"Capping at {SAFE_24H_CAP} posts/day to guarantee safety from Meta spam detection. Use --force to override."
            ))
            return

        out_dir = Path(settings.BASE_DIR) / 'media' / 'instagram_generated'
        out_dir.mkdir(parents=True, exist_ok=True)

        posted_ids = set() if force else self.get_posted_ids()
        self.stdout.write(f"Database reports {len(posted_ids)} properties previously published.")

        client = None
        if not dry_run:
            try:
                client = InstagramClient(access_token=custom_token)
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Could not initialize InstagramClient: {e}"))
                raise CommandError(f"Could not initialize InstagramClient: {e}")

            profile = client.get_account_profile()
            if 'error' in profile:
                err_dict = profile['error']
                err_msg = err_dict.get('message', 'Unknown Meta API error')
                err_code = err_dict.get('code', 'N/A')
                err_subcode = err_dict.get('error_subcode', 'N/A')
                err_type = err_dict.get('type', 'OAuthException')
                full_error = (
                    f"Meta Instagram API Auth Error [{err_type} code={err_code} subcode={err_subcode}]: {err_msg}"
                )
                self.stdout.write(self.style.ERROR(f"\n❌ {full_error}\n"))
                raise CommandError(full_error)

            username = profile.get('username') or profile.get('name') or 'Verified Account'
            self.stdout.write(self.style.SUCCESS(
                f"✅ Connected to Meta Instagram Account: @{username} (ID: {client.ig_user_id})"
            ))

        live_published_captions = []
        if client and not force:
            try:
                live_media = client.get_recent_media(limit=50)
                live_published_captions = [m.get('caption', '') for m in live_media if m.get('caption')]
                self.stdout.write(self.style.SUCCESS(
                    f"🛡️ Fetched {len(live_published_captions)} recent posts from live Instagram feed for deduplication guard."
                ))
            except Exception as e:
                self.stdout.write(self.style.WARNING(f"  Warning fetching live Instagram media for deduplication: {e}"))

            # Meta Policy Compliance Check: Rolling 24h Quota & Velocity Protection
            quota_usage, quota_total = client.get_publishing_quota()
            self.stdout.write(f"📊 Meta 24-Hour Publishing Quota: {quota_usage}/{quota_total} posts used.")
            if quota_usage >= quota_total:
                self.stdout.write(self.style.WARNING(
                    f"🛑 Meta 24-hour publishing quota reached ({quota_usage}/{quota_total}). "
                    f"Halting job safely until rolling window frees up to respect Meta limits."
                ))
                return

            last_post = InstagramPost.objects.filter(
                status='PUBLISHED'
            ).order_by('-published_at').first()
            if last_post and last_post.published_at and not dry_run:
                elapsed_mins = (timezone.now() - last_post.published_at).total_seconds() / 60.0
                if elapsed_mins < 30.0:
                    self.stdout.write(self.style.WARNING(
                        f"⏳ Meta Velocity Protection: Last post was published {elapsed_mins:.1f} minutes ago ({last_post.property_code}). "
                        f"Meta anti-spam policy requires spacing posts apart (minimum 30 minutes). "
                        f"Skipping this run to protect account reputation. Use --force to override."
                    ))
                    return

        # 1. Query candidate properties
        if target_prop_id:
            raw_candidates = list(Property.objects.filter(property_id=target_prop_id))
            if not raw_candidates:
                self.stdout.write(self.style.ERROR(f"Property with ID '{target_prop_id}' not found."))
                return
        else:
            # Query properties with positive reserve price and photo availability
            scheme_candidates = list(Property.objects.filter(
                image_match_type='VERIFIED_SCHEME_PHOTO',
                reserve_price__gt=0
            ).exclude(property_id__in=posted_ids).order_by('-id'))

            verified_candidates = list(Property.objects.filter(
                has_verified_photo=True,
                reserve_price__gt=0
            ).exclude(property_id__in=posted_ids).exclude(image_match_type='VERIFIED_SCHEME_PHOTO').order_by('-id'))

            other_candidates = list(Property.objects.filter(
                reserve_price__gt=0
            ).exclude(real_photo_url='').exclude(property_id__in=posted_ids).exclude(
                id__in=[p.id for p in scheme_candidates + verified_candidates]
            ).order_by('-id'))

            raw_candidates = scheme_candidates + verified_candidates + other_candidates

        # 2. Filter for active/upcoming auctions & deduplicate by photo URL and asset signature
        seen_photos = set()
        seen_assets = set()
        all_valid_candidates = []
        for p in raw_candidates:
            if not target_prop_id and not is_auction_active_or_upcoming(p):
                continue
            photo_url = select_best_building_photo(p)
            if not photo_url:
                continue
            clean_url = photo_url.split('?')[0].strip()
            if clean_url in seen_photos:
                continue

            asset_key = (str(p.title).strip().lower()[:35], float(p.reserve_price or 0))
            if asset_key in seen_assets:
                continue

            seen_photos.add(clean_url)
            seen_assets.add(asset_key)
            all_valid_candidates.append((p, photo_url))
            if len(all_valid_candidates) >= 150:
                break

        if not all_valid_candidates:
            self.stdout.write(self.style.WARNING("No new unposted properties with verified photos found matching criteria."))
            return

        # 3. Apply Category Filtering or Balanced Round-Robin Selection
        candidate_pool = []
        campaign_metadata = {}
        if target_prop_id:
            candidate_pool = all_valid_candidates[:limit]
        elif category_opt in ['area-spotlight', 'locality-spotlight', 'locality']:
            # Dynamically extract all distinct micro-market areas present across valid candidates
            area_candidates = {}
            for (p, url) in all_valid_candidates:
                meta = extract_rich_deal_metadata(p)
                loc = meta.get('locality')
                if loc and loc.lower() not in ['central', 'ahmedabad', 'gujarat', 'property', 'asset']:
                    area_candidates.setdefault(loc.title(), []).append((p, url, meta))

            ordered_areas = []
            if target_locality:
                for k in area_candidates.keys():
                    if target_locality.lower() in k.lower():
                        ordered_areas.append(k)
                        break
                if not ordered_areas:
                    for (p, url) in all_valid_candidates:
                        comb = f"{p.title or ''} {p.description or ''} {p.sub_district or ''}".lower()
                        if target_locality.lower() in comb:
                            chosen_area = target_locality.title()
                            area_candidates.setdefault(chosen_area, []).append((p, url, extract_rich_deal_metadata(p)))
                            ordered_areas.append(chosen_area)
                            break

            # If no target locality or fallback, shuffle all available areas deterministically by date seed
            all_areas = sorted(list(area_candidates.keys()))
            if not ordered_areas and all_areas:
                import random
                today_seed = int(timezone.now().strftime("%Y%m%d"))
                rng = random.Random(today_seed)
                shuffled_areas = list(all_areas)
                rng.shuffle(shuffled_areas)
                ordered_areas = shuffled_areas
            elif not ordered_areas:
                ordered_areas = ["Ahmedabad"]

            self.stdout.write(self.style.SUCCESS(
                f"📍 [AREA SPOTLIGHT — TOP DISCOUNT] Primary Target: '{ordered_areas[0].upper()}'. {len(all_areas)} micro-market areas active in catalog."
            ))

            candidate_pool = []
            for area_name in ordered_areas:
                tuples = area_candidates.get(area_name, [])
                scored_in_area = []
                for (p, url, meta) in tuples:
                    res = float(p.reserve_price or 0)
                    mkt = float(p.open_market_value or (res * 1.35))
                    if mkt <= res:
                        mkt = res * 1.30
                    disc_pct = int(round((mkt - res) / mkt * 100))
                    scored_in_area.append((disc_pct, p, url, meta))

                # Rank by highest discount percentage descending
                scored_in_area.sort(key=lambda x: (x[0], float(x[1].reserve_price or 0)), reverse=True)
                for (disc, p, url, _) in scored_in_area:
                    candidate_pool.append((p, url))
                    campaign_metadata[p.property_id] = {
                        'campaign': 'area_spotlight',
                        'spotlight_area': area_name,
                        'discount_pct': disc,
                        'ribbon_text': f"BEST IN {area_name.upper()}"[:28]
                    }
                if len(candidate_pool) >= max(limit * 4, 15):
                    break

        elif category_opt in ['top-discount', 'discount']:
            discount_scored = []
            for (p, url) in all_valid_candidates:
                res = float(p.reserve_price or 0)
                mkt = float(p.open_market_value or (res * 1.35))
                if mkt <= res:
                    mkt = res * 1.30
                disc_pct = int(round((mkt - res) / mkt * 100))
                discount_scored.append((disc_pct, p, url))

            discount_scored.sort(key=lambda x: (x[0], x[1].id), reverse=True)
            top_deal = discount_scored[0] if discount_scored else None
            top_disc = top_deal[0] if top_deal else 25
            self.stdout.write(self.style.SUCCESS(
                f"🔥 [TOP DISCOUNT] Ranked {len(discount_scored)} properties. Top discount deal: Save {top_disc}% Below Market!"
            ))
            candidate_pool = [(p, url) for (_, p, url) in discount_scored[:max(limit * 3, 10)]]
            for (disc, p, _) in discount_scored:
                campaign_metadata[p.property_id] = {
                    'campaign': 'top_discount',
                    'discount_pct': disc,
                    'ribbon_text': f"SAVE {disc}% BELOW MKT"
                }

        elif category_opt in ['residential', 'commercial', 'industrial', 'plot', 'budget']:
            matched = [
                (p, url) for (p, url) in all_valid_candidates
                if classify_property_category(p) == category_opt
            ]
            self.stdout.write(self.style.SUCCESS(
                f"🎯 Category Filter '{category_opt.upper()}': {len(matched)} matching properties available."
            ))
            candidate_pool = matched[:max(limit * 3, 10)]
        elif category_opt in ['round-robin', 'auto']:
            # Inspect last published post to determine next category in sequence
            last_cat = None
            if last_post and last_post.property:
                last_cat = classify_property_category(last_post.property)

            start_idx = 0
            if last_cat and last_cat in CATEGORY_PILLARS:
                start_idx = (CATEGORY_PILLARS.index(last_cat) + 1) % len(CATEGORY_PILLARS)

            ordered_pillars = CATEGORY_PILLARS[start_idx:] + CATEGORY_PILLARS[:start_idx]
            self.stdout.write(self.style.NOTICE(
                f"🔄 Category Round-Robin (Last: '{last_cat or 'None'}'): Next priority order -> {' -> '.join(p.upper() for p in ordered_pillars)}"
            ))

            buckets = {c: [] for c in CATEGORY_PILLARS}
            for (p, url) in all_valid_candidates:
                cat = classify_property_category(p)
                buckets[cat].append((p, url))

            summary_str = " | ".join(f"{c.capitalize()}: {len(buckets[c])}" for c in CATEGORY_PILLARS)
            self.stdout.write(f"📊 Available Pillars in Pool: {summary_str}")

            interleaved = []
            max_bucket = max(len(b) for b in buckets.values()) if buckets else 0
            for i in range(max_bucket):
                for pillar in ordered_pillars:
                    if i < len(buckets[pillar]):
                        interleaved.append(buckets[pillar][i])

            candidate_pool = interleaved[:max(limit * 4, 15)]
        else:
            candidate_pool = all_valid_candidates[:max(limit * 4, 15)]

        if not candidate_pool:
            self.stdout.write(self.style.WARNING(f"No properties found for category '{category_opt}'."))
            return

        self.stdout.write(self.style.NOTICE(
            f"Candidate pool prepared with {len(candidate_pool)} properties. Target to publish: {limit} properties.\n"
        ))

        published_count = 0
        failed_count = 0
        preflight = InstagramPreFlightVerifier()

        for idx, (prop, photo_url) in enumerate(candidate_pool, start=1):
            if published_count >= limit:
                break

            self.stdout.write("=" * 65)
            self.stdout.write(self.style.NOTICE(
                f"[{published_count + 1}/{limit}] Evaluating candidate #{idx}: {prop.property_id} | {prop.title[:45]} ({prop.city})"
            ))
            self.stdout.write(f"Bank: {prop.bank} | Reserve Price: ₹ {prop.reserve_price:,.0f} | Match: {prop.image_match_type}")
            self.stdout.write(f"Photo: {photo_url}")

            # -------------------------------------------------------------
            # PRE-FLIGHT VERIFICATION: LAYERS 1, 2, & 3 GATES
            # (Strict Anti-Duplicate, Address Quality, & Auction Sanity)
            # -------------------------------------------------------------
            rich_meta = extract_rich_deal_metadata(prop)
            audit_res = preflight.audit_candidate(prop, rich_meta, photo_url=photo_url, live_captions=live_published_captions)
            if not audit_res.passed:
                self.stdout.write(self.style.WARNING(f"  🛑 Pre-Flight Verification Gate REJECTED {prop.property_id}:"))
                for reason in audit_res.rejection_reasons:
                    self.stdout.write(self.style.WARNING(f"     ❌ {reason}"))
                    if "DUPLICATE_LIVE_INSTAGRAM" in reason:
                        self.record_published_post(prop, "SYNCED_FROM_LIVE_FEED", "", "Synced from Live Instagram Feed Guard")
                continue

            self.stdout.write(self.style.SUCCESS(
                f"  🛡️ Pre-Flight Verification PASSED: Scheme='{rich_meta.get('scheme')}', Unit='{rich_meta.get('unit')}', Locality='{rich_meta.get('locality')}'"
            ))

            local_photo = out_dir / f"photo_{prop.property_id}.jpg"
            poster_path = out_dir / f"{prop.property_id}_feed_poster.png"

            try:
                # A. Download photo if needed
                if not local_photo.exists() and photo_url:
                    try:
                        headers = {
                            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                        }
                        r = requests.get(photo_url, headers=headers, timeout=15)
                        if r.status_code == 200:
                            with open(local_photo, 'wb') as f:
                                f.write(r.content)
                    except Exception as e:
                        self.stdout.write(self.style.WARNING(f"  Warning downloading photo: {e}"))

                # B. Prepare property data with deep scheme and locality enrichment
                res_val = float(prop.reserve_price) if prop.reserve_price else 0
                mkt_val = float(prop.open_market_value) if prop.open_market_value else res_val * 1.35
                if mkt_val <= res_val:
                    mkt_val = res_val * 1.30

                l1 = rich_meta['l1']
                l2 = rich_meta['l2']
                loc_str = rich_meta['location_str']

                extra_campaign = campaign_metadata.get(prop.property_id, {})
                c_disc_pct = int(round(max(0.0, mkt_val - res_val) / mkt_val * 100)) if mkt_val > 0 else 25

                prop_data = {
                    'property_id': prop.property_id,
                    'auction_id': prop.auction_id,
                    'title': f"{l1} {l2}".strip(),
                    'l1': l1,
                    'l2': l2,
                    'scheme': rich_meta.get('scheme'),
                    'unit': rich_meta.get('unit'),
                    'locality': rich_meta.get('locality'),
                    'location': loc_str,
                    'location_str': loc_str,
                    'caption_location': rich_meta['caption_location'],
                    'asset_title': rich_meta['asset_title'],
                    'city': prop.city or 'Ahmedabad',
                    'bank': prop.bank or 'Nationalised Bank',
                    'reserve_price': res_val,
                    'open_market_value': mkt_val,
                    'auction_date': str(prop.auction_date or 'Upcoming'),
                    'possession_type': prop.possession_type or 'Physical Possession',
                    'property_type': rich_meta.get('category') or rich_meta.get('subtype') or prop.property_type or 'Residential Property',
                    'photo': str(local_photo) if local_photo.exists() else None,
                    'campaign': extra_campaign.get('campaign'),
                    'spotlight_area': extra_campaign.get('spotlight_area'),
                    'discount_pct': extra_campaign.get('discount_pct') or c_disc_pct,
                    'ribbon_text': extra_campaign.get('ribbon_text'),
                    'badge': extra_campaign.get('ribbon_text'),
                }

                # C. Generate 1080x1350 Feed Poster
                generate_feed_post(prop_data, str(poster_path))

                # D. Run 16-point Visual & Data Verification Audit
                verifier = PosterVerifier(str(poster_path), metadata=prop_data)
                if not verifier.verify():
                    self.stdout.write(self.style.ERROR(
                        f"  ❌ Poster verification failed on {prop.property_id}: {verifier.bugs}. Skipping."
                    ))
                    self.record_failed_post(prop, f"Verifier failed: {verifier.bugs}")
                    failed_count += 1
                    continue

                self.stdout.write(self.style.SUCCESS("  ✅ Verifier Passed (16/16 structural and optical checks)"))

                # E. Generate Caption
                caption = generate_caption(prop_data)

                if dry_run:
                    self.stdout.write(self.style.SUCCESS(f"  [DRY RUN] Generated creative: {poster_path}"))
                    self.stdout.write(f"  [DRY RUN] Caption preview:\n{caption[:160]}...\n")
                    published_count += 1
                    continue

                # F. Upload to Meta API
                self.stdout.write("  Publishing Feed Poster to Meta Instagram Graph API...")
                media_id = client.publish_feed_post(str(poster_path), caption)
                permalink = client.get_media_permalink(media_id)
                self.stdout.write(self.style.SUCCESS(f"  🎉 SUCCESS! Published Post: {permalink} (Media ID: {media_id})"))

                # G. Record in Database
                self.record_published_post(prop, media_id, permalink, caption)
                self.stdout.write(self.style.SUCCESS(f"  💾 Recorded publication in auctions_instagrampost"))
                published_count += 1

            except Exception as e:
                err_str = str(e)
                self.stdout.write(self.style.ERROR(f"  ❌ Error processing {prop.property_id}: {err_str}"))
                self.record_failed_post(prop, err_str)
                failed_count += 1
                if '2207051' in err_str or 'Application request limit reached' in err_str:
                    self.stdout.write(self.style.ERROR(
                        "\n🚨 Meta API Action Block Detected (Code 4 / Subcode 2207051: Application request limit reached).\n"
                        "Meta has temporarily restricted posting on this account. Halting batch immediately to protect account reputation."
                    ))
                    break

            finally:
                # Clean up local temporary image files to preserve storage
                if not dry_run:
                    for temp_f in [local_photo, poster_path]:
                        if temp_f and temp_f.exists():
                            try:
                                temp_f.unlink()
                            except Exception:
                                pass

            # Anti-Spam Safety Throttle with Humanized Jitter
            if not dry_run and published_count > 0 and published_count < limit and idx < len(candidate_pool):
                import random
                actual_delay = delay + random.randint(5, 20)
                self.stdout.write(f"  ⏳ Waiting {actual_delay}s (Meta Anti-Spam pacing with randomized human jitter)...")
                time.sleep(actual_delay)

        self.stdout.write("=" * 65)
        self.stdout.write(self.style.SUCCESS(
            f"\n🎯 Instagram Daily Automation Complete! Successfully processed {published_count} properties ({failed_count} failed)."
        ))

        if not dry_run and published_count == 0:
            raise CommandError(
                f"Instagram publication job completed with 0 successful posts out of {len(candidate_pool)} evaluated candidates ({failed_count} failed)."
            )
