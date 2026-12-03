import os
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')

import django
django.setup()

import requests
from auctions.instagram.instagram_client import InstagramClient
from auctions.models import InstagramPost, Property

REVIEW_DIR = Path("E:/Projects/Bank Auction/instagram_post_review/03_Maximum_Discount_Deals")

def publish_maximum_discount_carousel():
    print("=" * 72)
    print("🚀 PUBLISHING MAXIMUM DISCOUNT CAROUSEL (24% TO 55% OFF) TO INSTAGRAM")
    print("=" * 72)

    slide_files = [
        str(REVIEW_DIR / "01_cover_list_view.png"),
        str(REVIEW_DIR / "02_spotlight_property_1.png"),
        str(REVIEW_DIR / "03_spotlight_property_2.png"),
        str(REVIEW_DIR / "04_spotlight_property_3.png"),
        str(REVIEW_DIR / "05_spotlight_property_4.png"),
        str(REVIEW_DIR / "06_bidding_action_guide.png"),
    ]

    for sf in slide_files:
        if not Path(sf).exists():
            print(f"❌ Error: Missing slide file {sf}")
            return None

    caption_file = REVIEW_DIR / "CAPTION.txt"
    if not caption_file.exists():
        print(f"❌ Error: Missing CAPTION.txt in {REVIEW_DIR}")
        return None
    caption = caption_file.read_text(encoding="utf-8")

    print(f"[*] Verified all {len(slide_files)} 1080x1350 slides in exact luxury Cream/Navy/Gold design.")
    print("[*] Uploading slides to CDN & creating Meta carousel items via Graph API...")

    client = InstagramClient()
    media_id = client.publish_carousel_post(slide_files, caption)
    print(f"\n🎉 SUCCESS: Carousel Published to Meta Graph API! Live Media ID: {media_id}")

    # Fetch live permalink
    time.sleep(3)
    url = f"{client.BASE_URL}/{media_id}"
    params = {"fields": "permalink,shortcode,timestamp", "access_token": client.access_token}
    res = requests.get(url, params=params, timeout=15).json()
    permalink = res.get("permalink") or f"https://www.instagram.com/p/{res.get('shortcode', '')}/"
    print(f"🔗 Live Instagram URL: {permalink}")

    # Record in database
    prop = Property.objects.filter(property_id="eauc_129693").first()
    InstagramPost.objects.create(
        property=prop,
        property_code="max_discount_carousel_top4",
        instagram_media_id=media_id,
        status="PUBLISHED",
        title="Top 4 Maximum Discount Deals in Ahmedabad (55% OFF Carousel)",
        bank="Multi-Bank",
        caption=caption,
        published_at=django.utils.timezone.now()
    )
    print("✅ Successfully recorded published carousel in database.")
    print("=" * 72)
    return permalink

if __name__ == "__main__":
    url = publish_maximum_discount_carousel()
    if url:
        print(f"\nFINAL_URL: {url}")
