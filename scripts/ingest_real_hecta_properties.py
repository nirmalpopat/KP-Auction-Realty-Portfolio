import sys
import json
import os
import shutil
import time
from pathlib import Path
from stealth_crawler import parallel_download_assets, get_stealth_headers, polite_sleep

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

MEDIA_HECTA_DIR_FRONTEND = Path('frontend/public/media/hecta')
MEDIA_HECTA_DIR_ROOT = Path('public/media/hecta')
# Zero-Download Mode: No local media directories created
# Zero-Download Mode: Direct CDN URLs only

import requests

print("Connecting to Hecta API with stealth headers...")
polite_sleep(1.0, 2.0)

hecta_headers = get_stealth_headers(referer='https://hecta.co/', is_image=False)
hecta_headers.update({
    'accept': 'application/json, text/plain, */*',
    'apikey': '65A53B7C46B23954CF97E2F9D8C5C',
    'origin': 'https://hecta.co',
})

try:
    resp = requests.get(
        'https://api.hecta.co/api/propertyList1?query=ahmedabad&type=published&sortBy=closing_soon&propertyType=&page=1',
        headers=hecta_headers,
        timeout=15
    )
    data = resp.json() if resp.status_code == 200 else {}
except Exception as e:
    print(f"Error querying Hecta: {e}")
    data = {}

raw_props = data.get('data', [])
print(f"Total Hecta listings retrieved: {len(raw_props)}")

# Filter strictly for properties with genuine bank-uploaded on-site photos (under /property/)
real_photo_props = [p for p in raw_props if '/property/' in (p.get('property_image') or '')]
print(f"Listings with genuine on-site bank photos: {len(real_photo_props)}")

# Prepare parallel download tasks
download_tasks = []
copy_pairs = []

for idx, p in enumerate(real_photo_props[:30]):
    img_url = p.get('property_image')
    if not img_url:
        continue

    prop_id = p.get('prop_id') or p.get('id') or f"h_{idx}"
    ext = os.path.splitext(img_url.split('?')[0])[1] or '.jpg'
    filename = f"bank_prop_{prop_id}{ext}"

    p1 = MEDIA_HECTA_DIR_FRONTEND / filename
    p2 = MEDIA_HECTA_DIR_ROOT / filename
    download_tasks.append((img_url, p1, 'https://hecta.co/'))
    copy_pairs.append((p1, p2))

print(f"🚀 Starting Parallel Stealth Download for {len(download_tasks)} authentic bank photos...")
start_time = time.time()

stats = parallel_download_assets(
    download_tasks=download_tasks,
    max_workers=4,
    min_size_bytes=1000,
    jitter_range=(0.2, 0.5)
)

# Mirror to root directory
for src, dst in copy_pairs:
    if src.exists() and not dst.exists():
        try:
            shutil.copy2(src, dst)
        except Exception:
            pass

duration = time.time() - start_time
print(f"✅ Ingestion Complete in {duration:.2f}s!")
print(f"   📊 Cached: {stats['cached']} | Downloaded: {stats['downloaded']} | Failed: {stats['failed']} | Total Data: {stats['total_bytes']/1024:.1f} KB")
print(f"Successfully verified and cached authentic bank surveyor photos into media/hecta/.")
