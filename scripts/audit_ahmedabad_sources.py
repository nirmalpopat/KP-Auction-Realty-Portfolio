"""
Inspect the media URLs and structure of the 156 Ahmedabad properties in baanknet_gujarat_863.json
and check live Baanknet API pagination for districtId=165 (Ahmedabad).
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
guj_path = ROOT / 'data' / 'baanknet_gujarat_863.json'
data = json.loads(guj_path.read_text(encoding='utf-8'))

ahm_items = [
    x for x in data
    if str(x.get('districtId')) == '165'
    or 'ahmedabad' in str(x.get('districtName', '')).lower()
    or 'ahmedabad' in str(x.get('cityName', '')).lower()
]

real_photo_items = []
placeholder_items = []

for x in ahm_items:
    media = x.get('propertyMedia') or []
    real_urls = []
    for m in media:
        u = str(m.get('url') or '')
        if (
            u.startswith('https://cdn.baanknet.com/')
            and not u.lower().endswith('.mp4')
            and 'propertytypes' not in u.lower()
            and 'default' not in u.lower()
            and '/property/images/' in u.lower()
        ):
            real_urls.append(u)
    if real_urls:
        real_photo_items.append((x, real_urls))
    else:
        placeholder_items.append((x, [m.get('url') for m in media]))

print(f"Total Ahmedabad items in baanknet_gujarat_863: {len(ahm_items)}")
print(f"  - With real bank surveyor CDN photos (/Property/Images/...): {len(real_photo_items)}")
print(f"  - With generic PropertyTypes icon / no real photo: {len(placeholder_items)}")

unique_prop_ids = set(x.get('propertyDetailId') for x, _ in real_photo_items)
unique_auc_ids = set(x.get('auctionId') for x, _ in real_photo_items)
print(f"  - Unique propertyDetailId: {len(unique_prop_ids)} | Unique auctionId: {len(unique_auc_ids)}")

for x, urls in real_photo_items[:15]:
    print(f"  + Auction #{x.get('auctionId')} | PropID #{x.get('propertyDetailId')} | Code: {x.get('propertyUniqueId')} | Bank: {x.get('propertyBankName')} | Date: {str(x.get('auctionFrom'))[:10]} | Price: ₹{x.get('reservePrice'):,} | Photos: {len(urls)} | {urls[0][:85]}...")
