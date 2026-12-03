import json
import sys
import re
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'scripts'))
from stealth_crawler import get_stealth_headers, get_thread_session, polite_sleep

# 1. Fetch all Ahmedabad auction listings from Baanknet API using stealth crawler
all_baanknet = []
session = get_thread_session()
for page_no in range(1, 10):
    if page_no > 1:
        polite_sleep(1.2, 2.5)  # Humanized anti-bot jitter
    headers = get_stealth_headers(referer='https://baanknet.com/auction-list')
    headers['Content-Type'] = 'application/json'
    headers['Accept'] = 'application/json'
    body = {'search': {'stateId': 11, 'districtId': 165}, 'page': page_no, 'limit': 100}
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
                all_baanknet.append(h['_source'])
        print(f"  ✓ Retrieved Ahmedabad page {page_no}: {len(hits)} records")
        if len(hits) < 100:
            break
    except Exception as e:
        print(f"Error fetching Ahmedabad page {page_no}: {e}")
        break

print(f"Total Ahmedabad listings fetched from Baanknet API: {len(all_baanknet)}")

# Save full Baanknet Ahmedabad dump for provenance & reference
with open('data/baanknet_ahmedabad_full_catalogue.json', 'w', encoding='utf-8') as f:
    json.dump(all_baanknet, f, indent=2)

with_media = [b for b in all_baanknet if b.get('propertyMedia')]
print(f"Listings with propertyMedia: {len(with_media)}")

for i, s in enumerate(with_media[:8]):
    aid = s.get('auctionId')
    pid = s.get('propertyDetailId')
    uid = s.get('propertyUniqueId')
    bank = s.get('propertyBankName')
    price = s.get('reservePrice')
    borrower = s.get('borrowerName')
    addr = str(s.get('address'))[:70]
    media_cnt = len(s.get('propertyMedia', []))
    print(f"[{i+1}] Auction:{aid} | PropID:{pid} | Code:{uid} | Bank:{bank} | Price:{price} | Borrower:{borrower} | Media:{media_cnt}")
    if i == 0:
        print("   Sample Media Entry:", json.dumps(s.get('propertyMedia')[0]))

# 2. Now cross-match our 52 eAuctionsIndia properties against all_baanknet!
with open('data/eauctions_properties.json', 'r', encoding='utf-8') as f:
    eauctions = json.load(f)

print(f"\nCross-matching {len(eauctions)} eAuctionsIndia properties against {len(all_baanknet)} Baanknet Ahmedabad records...")

matches = 0
for ep in eauctions:
    e_id = ep.get('auctionId')
    raw_p = str(ep.get('reservePrice', '0')).replace('₹', '').replace(',', '').strip()
    try:
        e_price = float(raw_p)
    except Exception:
        e_price = 0.0
    e_desc = (ep.get('description') or '').lower()
    e_title = (ep.get('title') or '').lower()

    # Find Baanknet records with matching reservePrice
    price_candidates = [b for b in all_baanknet if abs(float(b.get('reservePrice') or 0) - e_price) < 100]
    if price_candidates:
        matches += 1
        best = price_candidates[0]
        # If multiple, try matching text tokens (flat no, survey no, locality)
        for cand in price_candidates:
            c_addr = str(cand.get('address') or '').lower()
            # extract numbers like flat no 415, 304, 503, 102, 204
            nums = re.findall(r'\b\d{2,4}\b', e_desc)
            if any(n in c_addr for n in nums):
                best = cand
                break
        media = best.get('propertyMedia') or []
        docs = best.get('auctionDocuments') or []
        print(f"  MATCH for eAuction #{e_id} (₹{e_price:,.0f}):")
        print(f"    -> Baanknet AuctionID: {best.get('auctionId')} | PropID: {best.get('propertyDetailId')} | Code: {best.get('propertyUniqueId')}")
        print(f"    -> Bank: {best.get('propertyBankName')} ({best.get('propertyBranchName')})")
        print(f"    -> Borrower: {best.get('borrowerName')}")
        print(f"    -> Address: {str(best.get('address'))[:100]}")
        print(f"    -> Media count: {len(media)} | Docs count: {len(docs)}")

print(f"\nTotal eAuctionsIndia properties matched directly to Baanknet API: {matches}/{len(eauctions)}")
