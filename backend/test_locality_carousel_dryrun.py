import os
import sys
import json
import sqlite3
import hashlib
from pathlib import Path
import requests

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from auctions.instagram.locality_carousel_generator import (
    generate_list_view_cover_slide,
    generate_property_spotlight_slide,
    generate_summary_cta_slide
)
from auctions.instagram.carousel_verifier import CarouselVerifier


def fetch_test_locality_properties(locality="Nikol", limit=4):
    db_path = BASE_DIR / "db.sqlite3"
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        SELECT property_id, title, bank, reserve_price, auction_date, possession_type, real_photo_url, image_url, photos, description
        FROM auctions_property
        WHERE (title LIKE ? OR description LIKE ?)
          AND reserve_price > 0
        ORDER BY reserve_price DESC
        LIMIT ?
    """, (f"%{locality}%", f"%{locality}%", limit))
    rows = c.fetchall()
    properties = []
    for r in rows:
        p_id, title, bank, price, adate, pos, real_p, img_u, photos, desc = r
        photo_list = json.loads(photos) if photos else []
        photo = real_p or img_u or (photo_list[0] if photo_list else None)
        properties.append({
            "property_id": p_id,
            "title": title,
            "bank": bank,
            "reserve_price": float(price),
            "open_market_value": float(price) * 1.32,
            "emd_amount": float(price) * 0.10,
            "auction_date": adate,
            "possession_type": pos or "Symbolic Possession",
            "locality": locality,
            "photo_url": photo,
            "description": desc or ""
        })
    return properties


def ensure_local_photo(url_or_path, cache_dir):
    if not url_or_path:
        # Fallback to test hero
        test_hero = BASE_DIR / "media" / "temp_test" / "test_hero.png"
        return str(test_hero) if test_hero.exists() else None
    if Path(url_or_path).exists():
        return str(url_or_path)
    if url_or_path.startswith(('http://', 'https://')):
        cache_dir = Path(cache_dir)
        cache_dir.mkdir(parents=True, exist_ok=True)
        h = hashlib.md5(url_or_path.encode()).hexdigest()[:12]
        dest = cache_dir / f"img_{h}.jpg"
        if dest.exists() and dest.stat().st_size > 1000:
            return str(dest)
        try:
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
            res = requests.get(url_or_path, headers=headers, timeout=15)
            if res.status_code == 200 and len(res.content) > 1000:
                dest.write_bytes(res.content)
                return str(dest)
        except Exception as e:
            print(f"Warning: Failed downloading {url_or_path[:40]}...: {e}")
    # Fallback
    test_hero = BASE_DIR / "media" / "temp_test" / "test_hero.png"
    return str(test_hero) if test_hero.exists() else None


def run_dryrun(locality="Nikol"):
    print("=" * 72)
    print(f"🚀 RUNNING LOCALITY CAROUSEL DRY-RUN: '{locality.upper()}' (NO INSTAGRAM POSTING)")
    print("=" * 72)

    properties = fetch_test_locality_properties(locality, limit=4)
    if not properties:
        print(f"Error: No properties found for locality '{locality}'")
        return False

    out_dir = BASE_DIR / "media" / "instagram_generated" / "locality_carousels" / locality.lower()
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_dir = BASE_DIR / "media" / "photo_cache"

    slide_paths = []

    # 1. Slide 1: List View Cover
    s1_path = str(out_dir / "01_list_view_cover.png")
    print(f"\n[*] Generating Slide 1 (List View Cover Poster)...")
    generate_list_view_cover_slide(locality, properties, s1_path)
    slide_paths.append(s1_path)
    print(f"    ✅ Saved: {s1_path}")

    # 2. Slides 2 to 5: Property Spotlights
    for i, p in enumerate(properties, start=1):
        sp_path = str(out_dir / f"0{i+1}_spotlight_prop{i}.png")
        print(f"[*] Generating Slide {i+1} (Spotlight Property #{p['property_id']})...")
        local_img = ensure_local_photo(p.get("photo_url"), cache_dir)
        generate_property_spotlight_slide(p, idx=i, total=len(properties), hero_img_path=local_img, out_path=sp_path)
        slide_paths.append(sp_path)
        print(f"    ✅ Saved: {sp_path}")

    # 3. Slide 6: Summary & Bidding Action Guide
    s_end_path = str(out_dir / f"0{len(properties)+2}_bidding_action_guide.png")
    print(f"[*] Generating Slide {len(properties)+2} (Bidding Action Guide & CTA)...")
    generate_summary_cta_slide(locality, properties, s_end_path)
    slide_paths.append(s_end_path)
    print(f"    ✅ Saved: {s_end_path}")

    # 4. Run Comprehensive Multi-Layer Verification
    print("\n" + "=" * 72)
    print("🔍 EXECUTING AUTOMATED PRE-FLIGHT VERIFIER AUDIT SUITE")
    print("=" * 72)
    verifier = CarouselVerifier()
    report = verifier.verify_carousel_album(properties, slide_paths, theme_type="locality", theme_val=locality)

    # Print Property Audits
    print(f"\n[1/3] Property Data Audits ({len(properties)} Properties):")
    for pa in report["property_audits"]:
        status = "✅ PASS" if pa["passed"] else "❌ FAIL"
        print(f"   {status} | Property #{pa['property_id']}")
        for err in pa.get("issues", []):
            print(f"        ⚠️ {err}")

    # Print Slide Image Audits
    print(f"\n[2/3] Slide Image Optical Audits ({len(slide_paths)} Slides):")
    for sa in report["slide_audits"]:
        status = "✅ PASS" if sa["passed"] else "❌ FAIL"
        print(f"   {status} | {sa['slide']} ({sa['type'].upper()} SLIDE)")
        for err in sa.get("issues", []):
            print(f"        ⚠️ {err}")

    # Final Verdict
    print("\n[3/3] Overall Carousel Integrity Verdict:")
    if report["passed"]:
        print("   🎯 VERDICT: 100% VERIFIED & AUDITED. READY FOR INSTAGRAM CAROUSEL.")
    else:
        print(f"   ❌ VERDICT: FAILED with {len(report['errors'])} errors.")
        for e in report["errors"]:
            print(f"      • {e}")

    print("=" * 72)
    return report["passed"]


if __name__ == "__main__":
    loc = sys.argv[1] if len(sys.argv) > 1 else "Nikol"
    success = run_dryrun(loc)
    sys.exit(0 if success else 1)
