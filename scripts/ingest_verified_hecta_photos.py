import sys
import json
import os
import shutil
import time
from pathlib import Path
import requests
from stealth_crawler import parallel_download_assets, get_stealth_headers, polite_sleep

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

FRONTEND_MEDIA_DIR = Path('frontend/public/media/hecta')
ROOT_MEDIA_DIR = Path('public/media/hecta')
# Zero-Download Mode: No local media directories created
# Zero-Download Mode: Direct CDN URLs only

print("Fetching properties from Hecta API with stealth headers...")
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
    raw_data = resp.json() if resp.status_code == 200 else {}
except Exception as e:
    print(f"Failed to fetch Hecta catalog: {e}")
    raw_data = {}

items = raw_data.get('data', [])
real_props = [p for p in items if p.get('property_image') and '/property/' in p.get('property_image')]
print(f"Total Hecta items: {len(items)}")
print(f"Properties with real on-site bank photos: {len(real_props)}")

# Prepare parallel download tasks
download_tasks = []
copy_pairs = []

for idx, p in enumerate(real_props[:50]):
    url = p['property_image']
    pid = str(p.get('prop_id') or p.get('id') or idx)
    ext = os.path.splitext(url.split('?')[0])[1] or '.jpg'
    fname = f"bank_prop_{pid}{ext}"

    path_front = FRONTEND_MEDIA_DIR / fname
    path_root = ROOT_MEDIA_DIR / fname
    download_tasks.append((url, path_front, 'https://hecta.co/'))
    copy_pairs.append((path_front, path_root))

print(f"🚀 Starting Parallel Stealth Download for {len(download_tasks)} authentic bank photos...")
start_time = time.time()

stats = parallel_download_assets(
    download_tasks=download_tasks,
    max_workers=5,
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
print(f"Total cached bank surveyor photos ready: {stats['cached'] + stats['downloaded']}")
