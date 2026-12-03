import os
import sys
import json
import hashlib
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / 'backend_django'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')

import django
django.setup()

from django.core.management import call_command
from auctions.models import Property

PUBLIC_DIR = PROJECT_ROOT / 'frontend' / 'public'
JSON_PATH = PROJECT_ROOT / 'data' / 'eauctions_properties.json'

CADASTRAL_MAP = {
    'asarwa': '/media/cadastral_asarwa.jpg',
    'asarva': '/media/cadastral_asarwa.jpg',
    'bapunagar': '/media/cadastral_bapunagar.jpg',
    'chandlodiya': '/media/cadastral_chandlodiya.jpg',
    'chandkheda': '/media/cadastral_chandkheda.jpg',
    'daskroi': '/media/cadastral_daskroi.jpg',
    'dascroi': '/media/cadastral_daskroi.jpg',
    'dholka': '/media/cadastral_dholka.jpg',
    'ellisbridge': '/media/cadastral_ellisbridge.jpg',
    'ghatlodia': '/media/cadastral_ghatlodia.jpg',
    'naroda': '/media/cadastral_naroda.jpg',
    'nikol': '/media/cadastral_nikol.jpg',
    'odhav': '/media/cadastral_odhav.jpg',
    'paldi': '/media/cadastral_paldi.jpg',
    'sabarmati': '/media/cadastral_sabarmati.jpg',
    'sanand': '/media/cadastral_sanand.jpg',
    'shilaj': '/media/cadastral_shilaj.jpg',
    'thaltej': '/media/cadastral_thaltej.jpg',
    'vatva': '/media/cadastral_vatva.jpg',
    'viramgam': '/media/cadastral_viramgam.jpg',
}


def classify_property(title: str, desc: str, auction_id: str):
    t = (title or '').lower()
    if auction_id == '891198':
        return 'Residential', 'Residential Flat (DRT Auction)', '/media/blueprint_residential_flat.jpg'
    if auction_id == '903008':
        return 'Residential', 'Residential Flat (14th Floor)', '/media/blueprint_residential_flat.jpg'
    if auction_id == '902190':
        return 'Commercial', 'Commercial Office (3rd Floor)', '/media/blueprint_commercial_office.jpg'

    if 'industrial' in t or 'shed' in t or 'factory' in t:
        return 'Industrial', 'Industrial Shed / Land', '/media/blueprint_industrial_shed.jpg'
    if 'commercial' in t or 'office' in t or 'shop' in t:
        return 'Commercial', 'Commercial Office / Shop', '/media/blueprint_commercial_office.jpg'
    if ('plot' in t or 'land' in t) and 'building' not in t:
        return 'Land', 'NA Plot / Land Parcel', '/media/blueprint_land_plot.jpg'
    if 'house' in t or 'building' in t or 'bungalow' in t or 'tenement' in t:
        return 'Residential', 'Residential House / Tenement', '/media/blueprint_residential_flat.jpg'
    return 'Residential', 'Residential Flat / Apartment', '/media/blueprint_residential_flat.jpg'


def pick_cadastral(title: str, desc: str, current_cadastral: str):
    combined = f"{title or ''} {desc or ''}".lower()
    for loc, path in CADASTRAL_MAP.items():
        if loc in combined:
            if (PUBLIC_DIR / path.lstrip('/')).exists():
                return path
    return current_cadastral or '/media/cadastral_ellisbridge.jpg'


def deduplicate_photos_by_md5(photos: list, blueprint_url: str, title: str, desc: str):
    updated = []
    seen_hashes = set()
    seen_urls = set()

    for ph in photos:
        if not ph:
            continue
        if 'blueprint_' in ph:
            ph = blueprint_url
        elif 'cadastral_' in ph:
            ph = pick_cadastral(title, desc, ph)

        if ph in seen_urls:
            continue

        file_path = PUBLIC_DIR / ph.lstrip('/')
        if file_path.exists() and file_path.is_file():
            h = hashlib.md5(file_path.read_bytes()).hexdigest()
            if h in seen_hashes:
                print(f"  [DEDUP] Removed duplicate binary photo {ph} (MD5 {h[:8]})")
                continue
            seen_hashes.add(h)

        seen_urls.add(ph)
        updated.append(ph)

    return updated


def main():
    with open(JSON_PATH, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)

    # Rule 1 Enforcement: Keep ONLY authentic eAuctionsIndia properties (exclude any hecta_ or simulated 910xxx)
    data = [
        item for item in raw_data
        if not str(item.get('id', '')).startswith('hecta_')
        and 'hecta' not in str(item.get('source', '')).lower()
        and not str(item.get('auctionId', '')).startswith('910')
    ]
    print(f"Filtered to {len(data)} authentic eAuctionsIndia properties (removed {len(raw_data) - len(data)} non-eAuction entries).")

    cat_counts = {}
    for item in data:
        aid = str(item.get('auctionId'))
        title = item.get('title', '')
        desc = item.get('description', '')

        cat, prop_type, blueprint = classify_property(title, desc, aid)
        item['assetCategory'] = cat
        item['propertyType'] = prop_type
        cat_counts[cat] = cat_counts.get(cat, 0) + 1

        photos = item.get('photos') or []
        clean_photos = deduplicate_photos_by_md5(photos, blueprint, title, desc)
        item['photos'] = clean_photos
        if clean_photos:
            item['imageUrl'] = clean_photos[0]

        if 'kachchh' in title.lower():
            if item.get('aiDueDiligence'):
                item['aiDueDiligence']['investmentScore'] = '6.8/10'

    with open(JSON_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    # Clear DB and run load_properties so all 52 have enriched GIS, Jantri & Capital Flow
    Property.objects.all().delete()
    call_command('load_properties')

    print("Updated categories:", cat_counts, "Total in DB:", Property.objects.count())


if __name__ == '__main__':
    main()
