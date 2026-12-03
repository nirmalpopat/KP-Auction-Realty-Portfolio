import os
import sys
from pathlib import Path
import django
import requests

sys.path.append(r'repo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')
django.setup()

from auctions.models import Property, InstagramPost
from auctions.instagram.creative_generator import generate_feed_post
from auctions.instagram.caption_generator import generate_caption
from auctions.instagram.instagram_client import InstagramClient
from verify_auction_poster import PosterVerifier

def publish_property_to_instagram(property_id='eauc_1833285', token=None):
    if token:
        os.environ['BANK_AUCTION_AUTO_META_TOKEN'] = token

    client = InstagramClient()

    # 1. Verify token
    try:
        profile = client.get_account_profile()
        if 'error' in profile:
            raise Exception(f"Meta Token Error: {profile['error']['message']}")
        print(f"Connected to Instagram Account: @{profile.get('username', 'bankauctions_deals')} (ID: {client.ig_user_id})")
    except Exception as e:
        print(f"Authentication Failure: {e}")
        return False, str(e)

    # 2. Get property from DB
    try:
        prop = Property.objects.get(property_id=property_id)
    except Property.DoesNotExist:
        print(f"Property with ID {property_id} not found in database.")
        return False, "Property not found"

    print(f"\nPreparing publication for Property: {prop.property_id}")
    print(f"Title: {prop.title}")
    print(f"Bank: {prop.bank} | City: {prop.city}")

    # 3. Ensure local photo exists
    out_dir = Path('repo/backend/media/instagram_generated')
    out_dir.mkdir(parents=True, exist_ok=True)
    local_photo = out_dir / f"photo_{prop.property_id}.jpg"

    if not local_photo.exists() and prop.real_photo_url:
        print(f"Downloading real inspection photo from {prop.real_photo_url[:60]}...")
        try:
            headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
            r = requests.get(prop.real_photo_url, headers=headers, timeout=15)
            if r.status_code == 200:
                with open(local_photo, 'wb') as f:
                    f.write(r.content)
        except Exception as e:
            print(f"Photo download error: {e}")

    # 4. Generate the branded 4:5 poster
    poster_path = out_dir / f"{prop.property_id}_feed_poster.png"
    prop_data = {
        'property_id': prop.property_id,
        'title': prop.title,
        'city': prop.city,
        'bank': prop.bank,
        'reserve_price': float(prop.reserve_price) if prop.reserve_price else 0,
        'open_market_value': float(prop.open_market_value) if prop.open_market_value else float(prop.reserve_price or 0) * 1.35,
        'auction_date': str(prop.auction_date),
        'possession_type': prop.possession_type or 'Physical Possession',
        'property_type': prop.property_type or 'Residential Property',
        'photo': str(local_photo) if local_photo.exists() else None,
    }

    generate_feed_post(prop_data, str(poster_path))
    print(f"Generated poster: {poster_path} ({poster_path.stat().st_size} bytes)")

    # 5. Run Verification Audit
    print("Running automated verification audit...")
    verifier = PosterVerifier(str(poster_path), metadata=prop_data)
    is_valid = verifier.verify()
    verifier.print_summary()
    if not is_valid:
        print("Bugs detected by automated verifier! Aborting publish.")
        return False, "Verifier failed"

    # 6. Generate Caption
    caption = generate_caption(prop_data)

    # 7. Upload & Publish to Instagram
    print("Uploading image to CDN and publishing to Instagram...")
    try:
        media_id = client.publish_feed_post(str(poster_path), caption)
        print(f"SUCCESS! Published to Instagram with Media ID: {media_id}")

        # Fetch permalink
        permalink = client.get_media_permalink(media_id)
        print(f"Instagram Live Permalink: {permalink}")

        # 8. Record in DB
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
        print("Logged published post in Django database table `InstagramPost`.")
        return True, permalink or media_id
    except Exception as e:
        print(f"Publish failed: {e}")
        return False, str(e)
    finally:
        for temp_f in [local_photo, poster_path]:
            if temp_f and temp_f.exists():
                try:
                    temp_f.unlink()
                except Exception:
                    pass

if __name__ == '__main__':
    pid = sys.argv[1] if len(sys.argv) > 1 else 'eauc_1833285'
    tok = sys.argv[2] if len(sys.argv) > 2 else None
    publish_property_to_instagram(pid, tok)
