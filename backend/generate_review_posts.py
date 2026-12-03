import os
import sys
import json
import time
import requests
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')

import django
django.setup()

from auctions.models import Property
from auctions.instagram.creative_generator import generate_feed_post
from auctions.instagram.deal_enricher import extract_rich_deal_metadata
from auctions.instagram.luxury_carousel_builder import (
    render_luxury_cover_slide,
    render_luxury_guide_slide
)

REVIEW_ROOT = Path("E:/Projects/Bank Auction/instagram_post_review")
CACHE_DIR = BASE_DIR / "media" / "photo_cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


def download_photo_if_needed(photo_url, cache_dir):
    if not photo_url:
        return None
    if Path(photo_url).exists():
        return str(photo_url)
    import hashlib
    h = hashlib.md5(photo_url.encode()).hexdigest()[:12]
    ext = ".jpg"
    dest = Path(cache_dir) / f"img_{h}{ext}"
    if dest.exists() and dest.stat().st_size > 1000:
        return str(dest)
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        }
        r = requests.get(photo_url, headers=headers, timeout=15)
        if r.status_code == 200 and len(r.content) > 1000:
            dest.write_bytes(r.content)
            return str(dest)
    except Exception as e:
        print(f"Warning downloading photo: {e}")
    return None


def prepare_prop_data(prop, local_photo_path):
    rich_meta = extract_rich_deal_metadata(prop)
    res_val = float(prop.reserve_price) if prop.reserve_price else 0
    mkt_val = float(prop.open_market_value) if prop.open_market_value else res_val * 1.35
    if mkt_val <= res_val:
        mkt_val = res_val * 1.30

    l1 = rich_meta.get('l1') or prop.title[:24]
    l2 = rich_meta.get('l2') or ''
    loc_str = rich_meta.get('location_str') or f"{prop.city or 'Ahmedabad'}, Gujarat"

    return {
        'property_id': prop.property_id,
        'title': f"{l1} {l2}".strip(),
        'l1': l1,
        'l2': l2,
        'scheme': rich_meta.get('scheme'),
        'unit': rich_meta.get('unit'),
        'locality': rich_meta.get('locality') or prop.sub_district or 'Ahmedabad',
        'location': loc_str,
        'location_str': loc_str,
        'caption_location': rich_meta.get('caption_location') or loc_str,
        'asset_title': rich_meta.get('asset_title') or prop.title,
        'city': prop.city or 'Ahmedabad',
        'bank': prop.bank or 'Nationalised Bank',
        'reserve_price': res_val,
        'open_market_value': mkt_val,
        'auction_date': str(prop.auction_date or 'Upcoming'),
        'possession_type': prop.possession_type or 'Physical Possession',
        'property_type': rich_meta.get('category') or rich_meta.get('subtype') or prop.property_type or 'Residential Property',
        'photo': str(local_photo_path) if local_photo_path else None,
    }


def build_carousel_folder(folder_name, title, subtitle, tag_text, badge_text, guide_title, prop_ids, caption_text):
    print("=" * 72)
    print(f"📁 GENERATING REVIEW CAROUSEL: {folder_name}")
    print("=" * 72)

    target_dir = REVIEW_ROOT / folder_name
    target_dir.mkdir(parents=True, exist_ok=True)

    props = []
    prop_data_list = []

    for pid in prop_ids:
        p = Property.objects.filter(property_id=pid).first()
        if not p:
            print(f"Error: Property {pid} not found")
            continue
        photo_url = p.real_photo_url or p.image_url or (p.photos[0] if p.photos else None)
        local_photo = download_photo_if_needed(photo_url, CACHE_DIR)
        p_data = prepare_prop_data(p, local_photo)
        props.append(p)
        prop_data_list.append(p_data)

    if len(prop_data_list) < 2:
        print(f"Error: Not enough valid properties for {folder_name}")
        return

    # 1. Slide 1: Cover Slide
    cover_path = target_dir / "01_cover_list_view.png"
    print(f"[*] Rendering Slide 1 (Cover List View) -> {cover_path.name}")
    render_luxury_cover_slide(title, subtitle, tag_text, badge_text, prop_data_list, str(cover_path))

    # 2. Slides 2 to 5: Property Spotlight Posts
    for i, p_data in enumerate(prop_data_list, start=1):
        spotlight_path = target_dir / f"0{i+1}_spotlight_property_{i}.png"
        print(f"[*] Rendering Slide {i+1} (Spotlight #{p_data['property_id']}) -> {spotlight_path.name}")
        generate_feed_post(p_data, str(spotlight_path))

    # 3. Slide 6: Summary Bidding Action Guide
    guide_path = target_dir / f"0{len(prop_data_list)+2}_bidding_action_guide.png"
    print(f"[*] Rendering Slide {len(prop_data_list)+2} (Bidding Action Guide) -> {guide_path.name}")
    render_luxury_guide_slide(guide_title, str(guide_path))

    # 4. Save Caption
    caption_path = target_dir / "CAPTION.txt"
    caption_path.write_text(caption_text, encoding="utf-8")
    print(f"[*] Saved Caption text -> {caption_path.name}")
    print(f"✅ Finished: {folder_name} (Total 6 slides saved in exact Cream/Navy/Gold luxury aesthetic)")


def run_all():
    REVIEW_ROOT.mkdir(parents=True, exist_ok=True)

    # 1. Nikol Locality Carousel
    nikol_ids = [
        "eauc_fci_2473118",          # Flat in Nikol, 1.02 Cr
        "eauc_hecta_109577",         # Sahitya Residency, Nikol, 60.00L
        "eauc_bad_AB-NP-e237444941", # Independent House, Nikol, 40.40L
        "eauc_bnet_387856",          # Shyam Villa, Nikol, 31.68L
    ]
    nikol_caption = (
        "🏛️ TOP 4 BANK AUCTION PROPERTIES IN NIKOL, AHMEDABAD 🏛️\n"
        "20% to 35% Below Circle Rates • Direct SARFAESI Foreclosure Assets\n\n"
        "Swipe ➡️ to inspect official verified photos, reserve prices & live auction dates:\n\n"
        "📍 1. Residential Flat in Nikol — ₹1.02 Crore (Federal Bank)\n"
        "📍 2. Sahitya Residency, Nikol — ₹60.00 Lakhs (Canara Bank)\n"
        "📍 3. Independent House in Nikol — ₹40.40 Lakhs (State Bank of India)\n"
        "📍 4. Flat in Shyam Villa, Nikol — ₹31.68 Lakhs (Bank of Baroda)\n\n"
        "🛡️ KP AUCTION REALTY VERIFICATION:\n"
        "✅ Complete DRT Legal Dossier & CERSAI Charge Search\n"
        "✅ 100% Statutory Notice Verification\n"
        "✅ Official Bank Representative Coordination\n\n"
        "📥 Download Official SARFAESI Notice PDFs & GIS Map Pins:\n"
        "👉 Visit kp-auction-realty.vercel.app (Link in Bio)\n"
        "📞 Investor Helpline: +91 82008 59223\n\n"
        "#NikolAhmedabad #NikolRealEstate #AhmedabadProperties #BankAuctionsAhmedabad #SARFAESI #DistressProperty #AhmedabadRealEstate #KPAuctionRealty"
    )
    build_carousel_folder(
        folder_name="01_Nikol_Locality_Carousel",
        title="TOP 4 BANK AUCTIONS IN NIKOL",
        subtitle="SARFAESI Foreclosure Assets • 20% to 35% Below Circle Rates",
        tag_text="📍 NIKOL • AHMEDABAD",
        badge_text="◆ CURATED INVESTOR RECOVERY BASKET ◆",
        guide_title="NIKOL PROPERTIES",
        prop_ids=nikol_ids,
        caption_text=nikol_caption
    )

    # 2. Budget Starter Homes Under 25 Lakhs
    budget_ids = [
        "eauc_905167",        # Vinayak City, Kotak Bank, 22.95L
        "eauc_bnet_376821",   # Naiya Apt, Vastral, Bank of Baroda, 22.95L
        "eauc_bnet_389850",   # India Colony, SBI, 20.54L
        "eauc_fa_1851408"     # Pushkar Residency, LIC HFL, 19.50L
    ]
    budget_caption = (
        "🏷️ TOP 4 HOMES UNDER ₹25 LAKHS IN AHMEDABAD 🏷️\n"
        "Affordable 1BHK & 2BHK Starter Homes • Save ₹5L to ₹10L Below Market\n\n"
        "Swipe ➡️ to inspect real project photos, bank details & live auction dates:\n\n"
        "📍 1. Flat in Vinayak City — ₹22.95 Lakhs (Kotak Mahindra Bank) • 🔑 Physical Keys\n"
        "📍 2. Flat in Naiya Apartment, Vastral — ₹22.95 Lakhs (Bank of Baroda)\n"
        "📍 3. Flat in India Colony, Daskroi — ₹20.54 Lakhs (State Bank of India) • 🔑 Physical Keys\n"
        "📍 4. Flat in Pushkar Residency, Khokhra — ₹19.50 Lakhs (LIC Housing Finance) • 🔑 Physical Keys\n\n"
        "🛡️ KP AUCTION REALTY ADVANTAGE:\n"
        "✅ Clean Title Search with Zero Pending Municipal Dues\n"
        "✅ Up to 80% Home Loan Facilitation Available\n"
        "✅ Direct Bank Authorized Officer Handover\n\n"
        "📥 Visit kp-auction-realty.vercel.app (Link in Bio)\n"
        "📞 Investor Helpline: +91 82008 59223\n\n"
        "#AffordableHousingAhmedabad #AhmedabadHomes #HomesUnder25L #BankAuctionsAhmedabad #SARFAESI #FirstTimeHomeBuyer #KPAuctionRealty"
    )
    build_carousel_folder(
        folder_name="02_Under_25_Lakhs_Homes",
        title="TOP 4 HOMES UNDER ₹25 LAKHS",
        subtitle="Affordable Starter Homes in Ahmedabad • Save ₹5L to ₹10L",
        tag_text="🏷️ UNDER ₹25 LAKHS • AHMEDABAD",
        badge_text="◆ AFFORDABLE HOUSING AUCTION BASKET ◆",
        guide_title="AFFORDABLE HOMES",
        prop_ids=budget_ids,
        caption_text=budget_caption
    )

    # 3. Maximum Discount / Highest Percentage Savings
    discount_ids = [
        "eauc_129693",        # Sumel Business Park, HDFC Bank, 54.8% OFF (Save 11.50L)
        "eauc_1833285",       # Galaxy Business Park, Nikol, BOB, 28.7% OFF (Save 12.32L)
        "eauc_68694",         # Alay Apartment, Indian Bank, 25.2% OFF (Save 12.58L)
        "eauc_bauct_5409273", # Flat A-505, Tata Capital, 23.5% OFF (Save 13.42L)
    ]
    discount_caption = (
        "🔥 TOP 4 MAXIMUM DISCOUNT STEAL DEALS IN AHMEDABAD 🔥\n"
        "Up to 55% Below Market Valuation • Unmatched Capital Margin SARFAESI Assets\n\n"
        "Swipe ➡️ to inspect real project photos, bank details & live auction dates:\n\n"
        "📍 1. Unit in Sumel Business Park — ₹9.50 Lakhs (HDFC Bank) • 🔥 55% OFF (Save ₹11.50L)\n"
        "📍 2. Flat in Galaxy Business Park, Nikol — ₹30.61 Lakhs (Bank of Baroda) • 🔥 29% OFF (Save ₹12.32L)\n"
        "📍 3. Flat in Alay Apartment — ₹37.42 Lakhs (Indian Bank) • 🔥 25% OFF (Save ₹12.58L)\n"
        "📍 4. Flat in Ahmedabad — ₹43.73 Lakhs (Tata Capital Housing) • 🔥 24% OFF (Save ₹13.42L)\n\n"
        "🛡️ KP AUCTION REALTY ADVANTAGE:\n"
        "✅ Highest Capital Gain & Instant Equity Margin Assets\n"
        "✅ 100% CERSAI Charge Search & Legal Clearance\n"
        "✅ Authorized Officer Coordination & Title Dossier\n\n"
        "📥 Visit kp-auction-realty.vercel.app (Link in Bio)\n"
        "📞 Investor Helpline: +91 82008 59223\n\n"
        "#AhmedabadStealDeals #HighYieldRealEstate #BankAuctionsAhmedabad #SARFAESI #AhmedabadRealEstate #KPAuctionRealty"
    )
    build_carousel_folder(
        folder_name="03_Maximum_Discount_Deals",
        title="TOP 4 MAXIMUM DISCOUNT DEALS",
        subtitle="Up to 55% Below Market • Massive Capital Gain Spread",
        tag_text="🔥 25% TO 55% OFF • AHMEDABAD",
        badge_text="◆ HIGHEST DISCOUNT % BASKET ◆",
        guide_title="MAXIMUM DISCOUNT DEALS",
        prop_ids=discount_ids,
        caption_text=discount_caption
    )

    print("\n" + "=" * 72)
    print("🎉 ALL 3 CAROUSEL BASKETS GENERATED IN REVIEW FOLDER!")
    print(f"📂 Review Path: {REVIEW_ROOT}")
    print("=" * 72)


if __name__ == "__main__":
    run_all()
