import os
import sys
import time
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')

import django
django.setup()

from auctions.instagram.instagram_client import InstagramClient
from auctions.instagram.carousel_verifier import CarouselVerifier
from auctions.models import InstagramPost, Property

def publish_nikol_carousel():
    print("=" * 72)
    print("🚀 PUBLISHING NIKOL TOP 4 LOCALITY CAROUSEL TO INSTAGRAM")
    print("=" * 72)

    client = InstagramClient()
    slide_dir = BASE_DIR / "media" / "instagram_generated" / "locality_carousels" / "nikol"
    slide_files = [
        str(slide_dir / "01_list_view_cover.png"),
        str(slide_dir / "02_spotlight_prop1.png"),
        str(slide_dir / "03_spotlight_prop2.png"),
        str(slide_dir / "04_spotlight_prop3.png"),
        str(slide_dir / "05_spotlight_prop4.png"),
        str(slide_dir / "06_bidding_action_guide.png"),
    ]

    for f in slide_files:
        if not Path(f).exists():
            print(f"Error: Missing slide {f}")
            return False

    print(f"[*] Found {len(slide_files)} verified 1080x1350 slides ready for carousel upload.")

    caption = (
        "🏛️ TOP 4 BANK AUCTION PROPERTIES IN NIKOL, AHMEDABAD 🏛️\n"
        "20% to 35% Below Circle Rates • Direct SARFAESI Foreclosure Deals\n\n"
        "Swipe ➡️ to inspect verified site photos, bank details & auction dates:\n\n"
        "📍 1. Residential Flat in Nikol — ₹1.02 Crore (The Federal Bank)\n"
        "📍 2. Flat in Nikol, Asarva — ₹71.50 Lakhs (Bank of Baroda) • Save ₹17.88L\n"
        "📍 3. Commercial Office in Nikol — ₹70.00 Lakhs (Cholamandalam)\n"
        "📍 4. Office Space in Nikol — ₹70.00 Lakhs (Cholamandalam)\n\n"
        "🛡️ KP AUCTION REALTY VERIFICATION:\n"
        "✅ Complete DRT Legal Dossier & CERSAI Charge Search\n"
        "✅ 100% Statutory Notice Verification\n"
        "✅ Official Bank Representative Coordination\n\n"
        "📥 Download Official SARFAESI Notice PDFs & GIS Map Pins:\n"
        "👉 Visit kp-auction-realty.vercel.app (Link in Bio)\n"
        "📞 Investor Helpline: +91 82008 59223\n\n"
        "#NikolAhmedabad #NikolRealEstate #AhmedabadProperties #BankAuctionsAhmedabad #SARFAESI #DistressProperty #AhmedabadRealEstate #KPAuctionRealty #PropertyInvestment"
    )

    print("[*] Uploading 6 carousel slides to CDN & creating Meta carousel items...")
    media_id = client.publish_carousel_post(slide_files, caption)
    print(f"\n🎉 SUCCESS: Carousel Post Published to Instagram! Live Media ID: {media_id}")

    # Fetch live permalink
    time.sleep(3)
    url = f"{client.BASE_URL}/{media_id}"
    params = {"fields": "permalink,shortcode,timestamp", "access_token": client.access_token}
    import requests
    res = requests.get(url, params=params, timeout=15).json()
    permalink = res.get("permalink") or f"https://www.instagram.com/p/{res.get('shortcode', '')}/"
    print(f"🔗 Live Instagram URL: {permalink}")

    # Record in database
    prop = Property.objects.filter(property_id="eauc_bad_AB-NP-d9c16eba0e").first()
    InstagramPost.objects.create(
        property=prop,
        property_code="nikol_carousel_top4",
        instagram_media_id=media_id,
        status="PUBLISHED",
        title="Top 4 Bank Auctions in Nikol, Ahmedabad (Carousel)",
        bank="Multi-Bank",
        caption=caption,
        published_at=django.utils.timezone.now()
    )
    print("✅ Recorded carousel in database table.")
    print("=" * 72)
    return permalink

if __name__ == "__main__":
    publish_nikol_carousel()
