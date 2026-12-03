import json
import shutil
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
FRONTEND_PUBLIC = ROOT / 'frontend' / 'public'
PUBLIC_DIR = ROOT / 'public'
DATA_PATH = ROOT / 'data' / 'eauctions_properties.json'

# 1. Remove any leftover hecta folders so zero Hecta files exist anywhere
for d in [FRONTEND_PUBLIC / 'media' / 'hecta', PUBLIC_DIR / 'media' / 'hecta']:
    if d.exists():
        shutil.rmtree(d)
        print(f"Purged leftover directory: {d}")

LOCALITIES = [
    'asarwa', 'bapunagar', 'chandkheda', 'chandlodiya', 'daskroi',
    'dholka', 'ellisbridge', 'ghatlodia', 'naroda', 'nikol',
    'odhav', 'paldi', 'sabarmati', 'sanand', 'shilaj',
    'thaltej', 'vatva', 'viramgam'
]

def get_cadastral_map_for_prop(p):
    text = f"{p.get('title', '')} {p.get('branch', '')} {p.get('description', '')}".lower()
    if 'dascroi' in text:
        return '/media/cadastral_daskroi.jpg'
    for loc in LOCALITIES:
        if loc in text:
            return f'/media/cadastral_{loc}.jpg'
    return '/media/cadastral_daskroi.jpg'

with open(DATA_PATH, 'r', encoding='utf-8') as f:
    props = json.load(f)

for p in props:
    aid = str(p.get('auctionId'))
    cadastral_url = get_cadastral_map_for_prop(p)
    notice_url = f"/notices/notice_{aid}.jpg"

    # Fix any /media/real_photos/4028xx.jpg -> /media/4028xx.jpg and /maps/tp_ -> cadastral_url
    new_photos = []
    for ph in (p.get('photos') or []):
        if ph.startswith('/media/real_photos/'):
            ph = ph.replace('/media/real_photos/', '/media/')
        elif ph.startswith('/maps/'):
            ph = cadastral_url
        # Ensure file exists on disk
        disk_path = FRONTEND_PUBLIC / ph.lstrip('/')
        if disk_path.exists() and disk_path.stat().st_size > 0:
            if ph not in new_photos:
                new_photos.append(ph)

    if notice_url not in new_photos and (FRONTEND_PUBLIC / notice_url.lstrip('/')).exists():
        new_photos.append(notice_url)
    if cadastral_url not in new_photos and (FRONTEND_PUBLIC / cadastral_url.lstrip('/')).exists():
        new_photos.append(cadastral_url)

    p['photos'] = new_photos
    if p.get('imageUrl', '').startswith('/media/real_photos/'):
        p['imageUrl'] = p['imageUrl'].replace('/media/real_photos/', '/media/')
    if p.get('realPhotoUrl', '').startswith('/media/real_photos/'):
        p['realPhotoUrl'] = p['realPhotoUrl'].replace('/media/real_photos/', '/media/')

    # Verify every asset exists on disk
    for check_url in [p['imageUrl'], p['realPhotoUrl'], p.get('localNoticeUrl', notice_url)] + p['photos']:
        dp = FRONTEND_PUBLIC / check_url.lstrip('/')
        assert dp.exists() and dp.stat().st_size > 0, f"Missing file on disk for #{aid}: {check_url} -> {dp}"

with open(DATA_PATH, 'w', encoding='utf-8') as f:
    json.dump(props, f, indent=2, ensure_ascii=False)

print(f"Verified 100% of media paths across all {len(props)} properties exist on disk with size > 0!")
