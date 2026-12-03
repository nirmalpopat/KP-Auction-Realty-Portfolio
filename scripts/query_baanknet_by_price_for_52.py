import urllib.request
import json
import ssl
import sys
import re

sys.stdout.reconfigure(encoding='utf-8')
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

with open('data/eauctions_properties.json', 'r', encoding='utf-8') as f:
    eauctions = json.load(f)

print(f"Querying Baanknet API by exact reservePrice for all {len(eauctions)} pure eAuctionsIndia properties...\n")

verified_matches = {}

for idx, ep in enumerate(eauctions):
    aid = str(ep.get('auctionId'))
    raw_p = str(ep.get('reservePrice', '0')).replace('₹', '').replace(',', '').strip()
    try:
        e_price = int(float(raw_p))
    except Exception:
        e_price = 0

    e_desc = (ep.get('description') or '').replace('\n', ' ')
    e_desc_lower = e_desc.lower()

    body = {'search': {'reservePrice': e_price}, 'page': 1, 'limit': 50}
    req = urllib.request.Request(
        'https://baanknet.com/api/v1/auction/detail/auction-listing',
        data=json.dumps(body).encode('utf-8'),
        headers={'User-Agent': 'Mozilla/5.0', 'Accept': 'application/json', 'Content-Type': 'application/json'}
    )
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            d = json.loads(r.read().decode('utf-8'))
        hits = [h['_source'] for h in d.get('data', {}).get('data', []) if '_source' in h]
    except Exception as e:
        hits = []

    # Filter hits that are in Gujarat or match address tokens
    best = None
    best_score = -1
    for h in hits:
        addr = str(h.get('address') or '').lower()
        state = str(h.get('stateName') or '').lower()
        dist = str(h.get('districtName') or '').lower()
        city = str(h.get('cityName') or '').lower()
        score = 0
        if 'gujarat' in state or 'ahmedabad' in dist or 'ahmedabad' in city or 'ahmedabad' in addr:
            score += 5
        # Check specific numbers/words from eAuction description
        tokens = [t for t in re.findall(r'[a-z0-9]{2,}', e_desc_lower) if t not in ['flat', 'land', 'plot', 'house', 'ahmedabad', 'eauction', 'auction', 'reserve', 'price', 'view', 'more', 'all', 'that', 'piece', 'and', 'parcel', 'property', 'bearing', 'immovable', 'the', 'floor', '2026', 'pm', 'am']]
        for t in set(tokens):
            if t in addr:
                score += 4
        if score > best_score:
            best_score = score
            best = h

    if best and best_score >= 8:
        media = best.get('propertyMedia') or []
        verified_matches[aid] = best
        print(f"[{idx+1:02d}] MATCH #{aid} (₹{e_price:,}) -> Baanknet #{best.get('auctionId')} ({best.get('propertyUniqueId')}) | {best.get('propertyBankName')} | Media:{len(media)} | Score:{best_score}")
        print(f"     eAuc: {e_desc[:110]}")
        print(f"     BNet: {str(best.get('address')).replace(chr(10), ' ')[:110]}")
    else:
        print(f"[{idx+1:02d}] NO BAANKNET MATCH #{aid} (₹{e_price:,}) | Hits:{len(hits)} (BestScore:{best_score}) | {e_desc[:90]}")

with open('data/verified_baanknet_matches_for_52.json', 'w', encoding='utf-8') as f:
    json.dump(verified_matches, f, indent=2)

print(f"\nTotal Verified Baanknet Matches: {len(verified_matches)}/{len(eauctions)}")
