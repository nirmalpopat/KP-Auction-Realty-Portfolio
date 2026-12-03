"""
Production Script: Discover Accurate OCR-Verified Photos for All Properties With No Images.

1. Finds properties in db.sqlite3 where photos is empty.
2. Extracts high-confidence society/building name from legal description and title.
3. Groups properties by building so Google is searched only ONCE per building.
4. Searches Google Images using Stealth Playwright (real Edge/Chrome engine).
5. Enforces strict accuracy:
   - ZERO Room / Interior photos (kitchens, bedrooms, halls, furniture).
   - ZERO Promotional flyers, ads, or 2D floor plans.
   - Entrance gate / facade nameboard RapidOCR match >= 70%.
6. Saves verified direct HTTPS CDN URLs in memory (0 bytes stored on disk).
7. Updates auctions_property table in db.sqlite3 with verified photo gallery.
8. If building name is generic or fails signboard OCR, property is honestly kept blank.
"""

import json
import logging
import os
import re
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent / "backend"
sys.path.insert(0, str(BASE_DIR))

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("PhotoDiscovery")

from auctions.google_photo_engine import extract_building_name, find_google_verified_building_photos
from auctions.accuracy_engine import evaluate_photo_provenance_and_accuracy

DB_PATH = BASE_DIR / "db.sqlite3"

def run_discovery():
    conn = sqlite3.connect(str(DB_PATH))
    c = conn.cursor()

    total_props = c.execute("select count(*) from auctions_property where is_website_ready=1").fetchone()[0]
    all_ready = c.execute("select id, property_id, title, description, photos, city from auctions_property where is_website_ready=1").fetchall()

    before_no_photo = []
    for r in all_ready:
        ph_str = r[4]
        has_ph = False
        try:
            has_ph = bool(json.loads(ph_str)) if ph_str else False
        except Exception:
            has_ph = bool(ph_str and len(str(ph_str)) > 2)
        if not has_ph:
            before_no_photo.append(r)

    logger.info(f"=== BASELINE STATUS ===")
    logger.info(f"Total Ready Properties:      {total_props}")
    logger.info(f"Properties WITH Photos:       {total_props - len(before_no_photo)}")
    logger.info(f"Properties WITHOUT Photos:    {len(before_no_photo)}")

    # Extract building names and group properties
    building_map = {}
    for r in before_no_photo:
        pid, pcode, title, desc, ph, city = r
        bldg = extract_building_name(title, desc)
        if bldg:
            building_map.setdefault(bldg, []).append(r)

    logger.info(f"Identified {len(building_map)} distinct building/society names across {sum(len(v) for v in building_map.values())} listings.")

    updated_count = 0

    for bldg_idx, (bldg_name, prop_rows) in enumerate(building_map.items(), 1):
        sample_title = prop_rows[0][2]
        loc_m = re.search(r'\bin\s+([A-Za-z\s]+?)(?:,\s*Ahmedabad|$)', sample_title, re.I)
        locality = loc_m.group(1).strip() if loc_m else "Ahmedabad"

        logger.info(f"\n--- [{bldg_idx}/{len(building_map)}] Processing '{bldg_name}' ({locality}) [Applies to {len(prop_rows)} listings] ---")

        verified = find_google_verified_building_photos(
            building_name=bldg_name,
            locality=locality,
            max_candidates=15,
            max_return_photos=3,
            min_ocr_score=0.70
        )

        if not verified:
            logger.info(f"  [x] Kept blank: No signboard OCR match >= 70% found for '{bldg_name}'.")
            continue

        verified_urls = [
            f"{item['url']}&verified_ocr_match=true" if "?" in item['url'] else f"{item['url']}?verified_ocr_match=true"
            for item in verified
        ]

        logger.info(f"  [+] Found {len(verified_urls)} OCR-Verified Exterior Photos for '{bldg_name}' (Top Score: {verified[0]['score']*100:.0f}%)")

        for p_row in prop_rows:
            db_id = p_row[0]
            pcode = p_row[1]
            title = p_row[2]
            desc = p_row[3]

            eval_res = evaluate_photo_provenance_and_accuracy(
                raw_photos=verified_urls,
                auction_id=str(pcode),
                title=title,
                description=desc,
                scheme_name=bldg_name,
            )

            photos_json = json.dumps(eval_res["cleanPhotos"])
            acc_score = eval_res["accuracyScore"]
            match_type = eval_res["matchType"]
            primary_img = eval_res["cleanPhotos"][0] if eval_res["cleanPhotos"] else ""

            c.execute("""
                update auctions_property
                set photos = ?,
                    image_url = ?,
                    real_photo_url = ?,
                    has_verified_photo = ?,
                    image_accuracy_score = ?,
                    image_match_type = ?
                where id = ?
            """, (
                photos_json,
                primary_img,
                primary_img,
                1 if eval_res["hasVerifiedPhoto"] else 0,
                acc_score,
                match_type,
                db_id
            ))
            updated_count += 1
            logger.info(f"      -> Updated Property ID {db_id} [{pcode}]: {match_type} ({acc_score}%) with {len(eval_res['cleanPhotos'])} photos")

        conn.commit()

    after_ready = c.execute("select photos from auctions_property where is_website_ready=1").fetchall()
    after_with_p = 0
    for r in after_ready:
        ph_str = r[0]
        has_ph = False
        try:
            has_ph = bool(json.loads(ph_str)) if ph_str else False
        except Exception:
            has_ph = bool(ph_str and len(str(ph_str)) > 2)
        if has_ph:
            after_with_p += 1
    after_no_p = total_props - after_with_p

    conn.close()

    print("\n" + "="*65)
    print("           PHOTO DISCOVERY & ACCURACY UPDATE COMPLETE        ")
    print("="*65)
    print(f"Total Ready Properties:        {total_props}")
    print(f"Properties Updated with Photo: +{updated_count}")
    print(f"Properties WITH Photos Now:    {after_with_p}  (was {total_props - len(before_no_photo)})")
    print(f"Properties WITHOUT Photos:     {after_no_p}  (was {len(before_no_photo)})")
    print("="*65)

if __name__ == "__main__":
    run_discovery()
