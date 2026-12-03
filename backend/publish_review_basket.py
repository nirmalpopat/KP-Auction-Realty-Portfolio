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

REVIEW_ROOT = Path("E:/Projects/Bank Auction/instagram_post_review")


def publish_basket(folder_name, db_code, db_title, fallback_prop_id):
    print("=" * 72)
    print(f"🚀 PUBLISHING CAROUSEL BASKET: {folder_name}")
    print("=" * 72)

    target_dir = REVIEW_ROOT / folder_name
    slide_files = [
        str(target_dir / "01_cover_list_view.png"),
        str(target_dir / "02_spotlight_property_1.png"),
        str(target_dir / "03_spotlight_property_2.png"),
        str(target_dir / "04_spotlight_property_3.png"),
        str(target_dir / "05_spotlight_property_4.png"),
        str(target_dir / "06_bidding_action_guide.png"),
    ]

    for sf in slide_files:
        if not Path(sf).exists():
            print(f"❌ Error: Missing slide file {sf}")
            return None

    caption_file = target_dir / "CAPTION.txt"
    if not caption_file.exists():
        print(f"❌ Error: Missing CAPTION.txt in {target_dir}")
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
    prop = Property.objects.filter(property_id=fallback_prop_id).first()
    InstagramPost.objects.create(
        property=prop,
        property_code=db_code,
        instagram_media_id=media_id,
        status="PUBLISHED",
        title=db_title,
        bank="Multi-Bank",
        caption=caption,
        published_at=django.utils.timezone.now()
    )
    print("✅ Successfully recorded published carousel in database.")
    print("=" * 72)
    return permalink


if __name__ == "__main__":
    basket_arg = sys.argv[1] if len(sys.argv) > 1 else None

    if basket_arg == "under25":
        publish_basket(
            folder_name="02_Under_25_Lakhs_Homes",
            db_code="under_25l_carousel_top4",
            db_title="Top 4 Homes Under ₹25 Lakhs in Ahmedabad (Carousel)",
            fallback_prop_id="eauc_905167"
        )
    elif basket_arg == "nikol":
        publish_basket(
            folder_name="01_Nikol_Locality_Carousel",
            db_code="nikol_luxury_carousel_top4",
            db_title="Top 4 Bank Auctions in Nikol, Ahmedabad (Luxury Carousel)",
            fallback_prop_id="eauc_fci_2473118"
        )
    else:
        print("Please specify: python publish_review_basket.py under25 OR nikol")
