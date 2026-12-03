import urllib.request
import json
import hashlib
import os
import re
from collections import Counter

resp = urllib.request.urlopen('http://localhost:8001/api/properties')
props = json.loads(resp.read().decode('utf-8'))['data']
print(f"Total properties from Django API (/api/properties): {len(props)}")

# 1. Check MD5 hash of all primary hero images
pub_dir = 'frontend/public'
hero_hash_map = {}
for p in props:
    aid = p.get('auctionId')
    hero = (p.get('photos') or [p.get('imageUrl')])[0]
    if hero and hero.startswith('/'):
        fpath = os.path.join(pub_dir, hero.lstrip('/'))
        if os.path.exists(fpath):
            h = hashlib.md5(open(fpath, 'rb').read()).hexdigest()
            hero_hash_map.setdefault(h, []).append((aid, hero, p.get('title')))
        else:
            print(f"[MISSING HERO FILE] #{aid}: {hero}")

print("\n=== 1. DUPLICATE HERO IMAGES BY VISUAL CONTENT (MD5 HASH) ===")
dup_hero_groups = {h: items for h, items in hero_hash_map.items() if len(items) > 1}
print(f"Found {len(dup_hero_groups)} visual duplicate hero image groups across properties:")
for h, items in sorted(dup_hero_groups.items(), key=lambda x: -len(x[1])):
    print(f"  Hash {h[:8]} shared by {len(items)} different properties:")
    for aid, url, title in items:
        print(f"    - #{aid} ({url}) -> {title[:55]}")

# 2. Check secondary photos (thumbnails 2, 3, 4)
sec_photos = []
for p in props:
    photos = p.get('photos') or []
    for ph in photos[1:]:
        sec_photos.append(ph)
print("\n=== 2. REPEATED SECONDARY THUMBNAILS (BLUEPRINTS / CADASTRAL / NOTICES) ===")
for ph, cnt in Counter(sec_photos).most_common(12):
    print(f"  {ph}: used on {cnt} cards")

# 3. Check Notice Image MD5 Hashes
notice_hash_map = {}
for p in props:
    aid = p.get('auctionId')
    nurl = p.get('noticeUrl') or p.get('localNoticeUrl') or f"/notices/notice_{aid}.jpg"
    fpath = os.path.join(pub_dir, nurl.lstrip('/'))
    if os.path.exists(fpath):
        h = hashlib.md5(open(fpath, 'rb').read()).hexdigest()
        notice_hash_map.setdefault(h, []).append((aid, nurl))
    else:
        print(f"[MISSING NOTICE FILE] #{aid}: {nurl}")

print("\n=== 3. DUPLICATE NOTICE IMAGES BY CONTENT (MD5 HASH) ===")
for h, items in sorted(notice_hash_map.items(), key=lambda x: -len(x[1])):
    if len(items) > 1:
        print(f"  Hash {h[:8]} shared by {len(items)} notices! Sample IDs: {[x[0] for x in items[:8]]}")

# 4. Check Filter Logic Bugs in Frontend index.html
# In index.html lines 777-787:
# } else if (activeFilter === 'residential') {
#   filtered = filtered.filter(p => {
#     const t = ((p.propertyType || '') + ' ' + p.title).toLowerCase();
#     return t.includes('flat') || t.includes('house') || t.includes('residential');
#   });
# } else if (activeFilter === 'commercial') {
#   filtered = filtered.filter(p => {
#     const t = ((p.propertyType || '') + ' ' + p.title).toLowerCase();
#     return t.includes('office') || t.includes('commercial') || t.includes('shop');
#   });
# }
print("\n=== 4. FRONTEND FILTER MISCLASSIFICATION AUDIT ===")
res_missed = []
com_false_pos = []
for p in props:
    t = ((p.get('propertyType') or '') + ' ' + (p.get('title') or '')).lower()
    cat = (p.get('assetCategory') or '').lower()
    is_fe_res = ('flat' in t or 'house' in t or 'residential' in t)
    is_fe_com = ('office' in t or 'commercial' in t or 'shop' in t)
    if cat == 'residential' and not is_fe_res:
        res_missed.append((p.get('auctionId'), p.get('title'), p.get('propertyType')))
    if is_fe_res and is_fe_com:
        com_false_pos.append((p.get('auctionId'), p.get('title'), p.get('propertyType'), p.get('assetCategory')))

print(f"Residential properties missed by frontend 'Residential' chip: {len(res_missed)}")
for item in res_missed[:10]:
    print(f"  - #{item[0]}: title='{item[1]}', type='{item[2]}'")

print(f"Properties matching BOTH 'Residential' AND 'Commercial' chips in frontend: {len(com_false_pos)}")
for item in com_false_pos[:10]:
    print(f"  - #{item[0]}: title='{item[1]}', type='{item[2]}', actual cat='{item[3]}'")

# 5. Check Detail URLs (External links)
print("\n=== 5. EXTERNAL DETAIL URL AUDIT ===")
detail_patterns = Counter()
dummy_urls = []
for p in props:
    durl = p.get('detailUrl') or ''
    if not durl or durl == '#':
        dummy_urls.append((p.get('auctionId'), durl))
    elif 'eauctionsindia.com/properties/9100' in durl:
        dummy_urls.append((p.get('auctionId'), durl))
print(f"Properties with synthetic/non-existent external URLs (e.g. 9100xx): {len(dummy_urls)}")
if dummy_urls:
    print(f"  Sample: {dummy_urls[:5]}")

# 6. Check Chat View Card vs Active Window Overlap on Desktop
print("\n=== 6. CHECKING DATA FIELDScompleteness ===")
missing_phone = [p.get('auctionId') for p in props if not p.get('primaryPhone')]
missing_borrower = [p.get('auctionId') for p in props if not p.get('borrower') or 'verified in statutory' in (p.get('borrower') or '').lower()]
generic_bank = [p.get('auctionId') for p in props if (p.get('bank') or '').lower() in ('scheduled commercial bank', 'other bank', '')]
print(f"Properties missing primaryPhone: {len(missing_phone)}")
print(f"Properties with placeholder borrower ('Verified in Statutory Notice'): {len(missing_borrower)}")
print(f"Properties with generic bank name ('Scheduled Commercial Bank'): {len(generic_bank)}")
