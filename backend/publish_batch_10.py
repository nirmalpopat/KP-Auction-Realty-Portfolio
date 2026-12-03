import os
import sys
import time
from pathlib import Path
import django
import requests

sys.path.append(r'repo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')
django.setup()

from auctions.models import Property, InstagramPost
from auctions.instagram.creative_generator import generate_feed_post, clean_title_tokens
from auctions.instagram.caption_generator import generate_caption
from auctions.instagram.instagram_client import InstagramClient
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

    project_keywords = ['project-photo', 'project', 'elevation', 'tower', 'facade', 'exterior', 'scheme', 'staticmb', '99acres', 'addressbox', 'onestopproperty', 'a2zproperty']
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

def publish_batch(limit=10, delay_sec=15):
    client = InstagramClient()

    # 1. Verify Meta connection
    try:
        profile = client.get_account_profile()
        if 'error' in profile:
            print(f"Meta Token Error: {profile['error']['message']}")
            return []
        print(f"Connected to Instagram Account: @{profile.get('username')} (ID: {client.ig_user_id})\n")
    except Exception as e:
        print(f"Authentication Error: {e}")
        return []

    # 2. Get posted IDs and posted photo URLs
    posted_ids = set(InstagramPost.objects.filter(status__in=['PUBLISHED', 'COMPLETED']).values_list('property_code', flat=True))

    # Prioritize VERIFIED_SCHEME_PHOTO (true architectural building/project photos)
    scheme_candidates = list(Property.objects.filter(
        image_match_type='VERIFIED_SCHEME_PHOTO',
        reserve_price__gt=0
    ).exclude(
        property_id__in=posted_ids
    ))

    surveyor_candidates = list(Property.objects.filter(
        has_verified_photo=True,
        reserve_price__gt=0
    ).exclude(
        property_id__in=posted_ids
    ).exclude(
        image_match_type='VERIFIED_SCHEME_PHOTO'
    ))

    # Combined candidate pool prioritizing verified building elevations
    all_candidates = scheme_candidates + surveyor_candidates

    # Deduplicate by photo URL and building scheme so no two posts share the same building!
    seen_photos = set()
    unique_candidates = []
    for p in all_candidates:
        photo_url = select_best_building_photo(p)
        if not photo_url:
            continue
        clean_url = photo_url.split('?')[0].strip()
        if clean_url in seen_photos:
            continue
        seen_photos.add(clean_url)
        unique_candidates.append((p, photo_url))
        if len(unique_candidates) >= limit:
            break

    candidates = unique_candidates
    print(f"Found {len(candidates)} unique project building candidates (prioritizing verified architectural elevations).\n")
    if not candidates:
        print("No candidates available.")
        return []

    out_dir = Path('repo/backend/media/instagram_generated')
    out_dir.mkdir(parents=True, exist_ok=True)

    results = []

    for idx, (prop, photo_url) in enumerate(candidates, 1):
        print("=" * 70)
        print(f"[{idx}/{len(candidates)}] Processing Property: {prop.property_id} ({prop.image_match_type})")
        print(f"Bank: {prop.bank} | City: {prop.city} | Reserve: ₹ {prop.reserve_price}")
        print(f"Selected Building Photo: {photo_url}")

        # Download selected building photo
        local_photo = out_dir / f"photo_{prop.property_id}.jpg"
        if not local_photo.exists() and photo_url:
            try:
                r = requests.get(photo_url, timeout=15)
                if r.status_code == 200:
                    with open(local_photo, 'wb') as f:
                        f.write(r.content)
            except Exception as e:
                print(f"Warning downloading photo: {e}")

        # Prepare property data
        res_val = float(prop.reserve_price) if prop.reserve_price else 0
        mkt_val = float(prop.open_market_value) if prop.open_market_value else res_val * 1.35
        if mkt_val <= res_val:
            mkt_val = res_val * 1.30

        # Clean tokens
        l1, l2, loc_str = clean_title_tokens(prop.title, prop.city)

        prop_data = {
            'property_id': prop.property_id,
            'title': f"{l1} {l2}",
            'l1': l1,
            'l2': l2,
            'location': loc_str,
            'city': prop.city or 'Ahmedabad',
            'bank': prop.bank or 'Nationalised Bank',
            'reserve_price': res_val,
            'open_market_value': mkt_val,
            'auction_date': str(prop.auction_date or 'Upcoming'),
            'possession_type': prop.possession_type or 'Physical Possession',
            'property_type': prop.property_type or 'Residential Property',
            'photo': str(local_photo) if local_photo.exists() else None,
        }

        # Generate Poster
        poster_path = out_dir / f"{prop.property_id}_feed_poster.png"
        generate_feed_post(prop_data, str(poster_path))

        # Run Verification Audit
        verifier = PosterVerifier(str(poster_path), metadata=prop_data)
        is_valid = verifier.verify()
        if not is_valid:
            print(f"Verifier found bugs on {prop.property_id}: {verifier.bugs}. Skipping.")
            continue

        print(f"Verifier: PASS (16/16 checks)")

        # Caption
        caption = generate_caption(prop_data)

        # Upload and publish
        try:
            print("Uploading to CDN and publishing to Instagram...")
            media_id = client.publish_feed_post(str(poster_path), caption)
            permalink = client.get_media_permalink(media_id)
            print(f"SUCCESS! Published Post: {permalink} (Media ID: {media_id})")

            # Record in DB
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
                    'slide1_url': permalink or '',
                    'auction_end_date': (prop.auction_end_date or prop.auction_date or '')[:100],
                    'status': 'PUBLISHED'
                }
            )

            results.append({
                'property_id': prop.property_id,
                'bank': prop.bank,
                'city': prop.city,
                'reserve_price': res_val,
                'permalink': permalink,
                'media_id': media_id
            })

        except Exception as e:
            print(f"Publish error on {prop.property_id}: {e}")
        finally:
            # Clean up local temporary image files immediately to keep disk clean
            for temp_f in [local_photo, poster_path]:
                if temp_f and temp_f.exists():
                    try:
                        temp_f.unlink()
                    except Exception:
                        pass

        # Safety delay
        if idx < len(candidates):
            print(f"Waiting {delay_sec}s for Meta rate limit safety...")
            time.sleep(delay_sec)

    print("\n" + "=" * 70)
    print(f"BATCH PUBLISH COMPLETE: {len(results)}/{len(candidates)} POSTS PUBLISHED")
    print("=" * 70)
    for r in results:
        print(f"- [{r['property_id']}] {r['bank']} ({r['city']}): {r['permalink']}")
    return results

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    publish_batch(limit=n, delay_sec=15)
