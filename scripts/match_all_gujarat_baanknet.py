import json
import sys
import re
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from stealth_crawler import get_stealth_headers, get_thread_session, polite_sleep

all_gujarat = []
session = get_thread_session()
for page_no in range(1, 15):
    if page_no > 1:
        polite_sleep(1.2, 2.5)  # Humanized anti-bot jitter
    headers = get_stealth_headers(referer='https://baanknet.com/auction-list')
    headers['Content-Type'] = 'application/json'
    headers['Accept'] = 'application/json'
    body = {'search': {'stateId': 11}, 'page': page_no, 'limit': 100}
    try:
        resp = session.post(
            'https://baanknet.com/api/v1/auction/detail/auction-listing',
            json=body,
            headers=headers,
            timeout=18,
            verify=False
        )
        if resp.status_code != 200:
            print(f"Warning: HTTP {resp.status_code} on page {page_no}")
            break
        d = resp.json()
        hits = d.get('data', {}).get('data', [])
        if not hits:
            break
        for h in hits:
            if '_source' in h:
                all_gujarat.append(h['_source'])
        print(f"  ✓ Retrieved page {page_no}: {len(hits)} records (total: {len(all_gujarat)})")
        if len(hits) < 100:
            break
    except Exception as e:
        print(f"Error fetching page {page_no}: {e}")
        break

print(f"Fetched {len(all_gujarat)} Gujarat listings from Baanknet.")
with open('data/baanknet_gujarat_863.json', 'w', encoding='utf-8') as f:
    json.dump(all_gujarat, f, indent=2)

with open('data/eauctions_properties.json', 'r', encoding='utf-8') as f:
    eauctions = json.load(f)

matched_list = []
unmatched_list = []

for ep in eauctions:
    e_id = str(ep.get('auctionId'))
    if e_id in ['891198', '903008', '902190']:
        matched_list.append((ep, None, 'ALREADY_VERIFIED_STAGE_1_2'))
        continue

    raw_p = str(ep.get('reservePrice', '0')).replace('₹', '').replace(',', '').strip()
    try:
        e_price = float(raw_p)
    except Exception:
        e_price = 0.0

    e_desc = (ep.get('description') or '').lower()
    # Extract key tokens from description after the date/title header
    # e.g. "Flat No. 204, 2nd Floor, Block..."
    price_cands = [b for b in all_gujarat if abs(float(b.get('reservePrice') or 0) - e_price) < 500]

    best_match = None
    best_score = -1
    for cand in price_cands:
        c_addr = str(cand.get('address') or '').lower()
        c_dist = str(cand.get('districtName') or '').lower()
        score = 0
        if 'ahmedabad' in c_dist:
            score += 2
        # Check token overlap
        tokens = [t for t in re.findall(r'[a-z0-9]{3,}', e_desc) if t not in ['flat', 'land', 'plot', 'house', 'ahmedabad', 'eauction', 'auction', 'reserve', 'price', 'view', 'more', 'all', 'that', 'piece', 'and', 'parcel', 'property', 'bearing', 'immovable', 'the', 'floor']]
        for t in set(tokens):
            if t in c_addr:
                score += 3
        if score > best_score:
            best_score = score
            best_match = cand

    if best_match and best_score >= 3:
        matched_list.append((ep, best_match, f'BAANKNET_EXACT_MATCH (score={best_score})'))
    else:
        unmatched_list.append((ep, price_cands))

print(f"\nStrongly matched to Baanknet: {len(matched_list)}/{len(eauctions)}")
for ep, bm, reason in matched_list:
    if bm:
        media_urls = [m.get('url') for m in (bm.get('propertyMedia') or []) if m.get('url')]
        print(f"  + eAuction #{ep['auctionId']} -> Baanknet #{bm.get('auctionId')} ({bm.get('propertyUniqueId')}) | {bm.get('propertyBankName')} | Media: {len(media_urls)} | {reason}")
    else:
        print(f"  + eAuction #{ep['auctionId']} -> {reason}")

print(f"\nRemaining unmatched: {len(unmatched_list)}")
for ep, cands in unmatched_list[:15]:
    print(f"  - eAuction #{ep['auctionId']} | Price: {ep.get('reservePrice')} | Desc: {ep.get('description', '').replace(chr(10), ' ')[:110]} | PriceCands: {len(cands)}")
