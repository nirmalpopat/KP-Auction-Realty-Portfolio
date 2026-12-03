import sys
import json
import requests
from stealth_crawler import get_stealth_headers, polite_sleep

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

body = {'search': {'stateId': 11, 'districtId': 165}, 'page': 1, 'limit': 100}
headers = get_stealth_headers(referer='https://baanknet.com/', is_image=False)
headers.update({
    'Accept': 'application/json, text/plain, */*',
    'Content-Type': 'application/json',
    'Origin': 'https://baanknet.com'
})

polite_sleep(1.0, 2.0)
resp = requests.post(
    'https://baanknet.com/api/v1/auction/detail/auction-listing',
    json=body,
    headers=headers,
    timeout=15
)
d = resp.json() if resp.status_code == 200 else {}

hits = d.get('data', {}).get('data', [])
seen_banks = set()
selected = []
for h in hits:
    s = h.get('_source', {})
    b = s.get('propertyBankName')
    if b not in seen_banks and len(s.get('propertyMedia', [])) > 0:
        seen_banks.add(b)
        selected.append(s)
    if len(selected) >= 4:
        break

bank_portal_map = {
    'State Bank of India': 'https://sbi.co.in/web/eauctions',
    'Bank of Baroda': 'https://www.bankofbaroda.in/eauctions',
    'Canara Bank': 'https://canarabank.com/eauctions',
    'Union Bank of India': 'https://www.unionbankofindia.co.in/english/auction.aspx',
    'Punjab National Bank': 'https://www.pnbindia.in/pnb-eauction.html',
    'Bank of India': 'https://www.bankofindia.co.in/e-auction'
}

for i, p in enumerate(selected):
    b_name = p.get('propertyBankName')
    print(f"=== PROPERTY #{i+1}: {b_name} ===")
    print(f"  Official Bank Portal: {bank_portal_map.get(b_name, 'https://ibapi.in')}")
    print(f"  Service Provider: Baanknet (PSB Alliance Portal)")
    print(f"  Auction ID: {p.get('auctionId')} | Property ID: {p.get('propertyDetailId')}")
    print(f"  Branch: {p.get('propertyBranchName')}")
    print(f"  Borrower: {p.get('borrowerName')}")
    rp = float(p.get('reservePrice', 0))
    print(f"  Reserve Price: Rs. {rp:,.2f}")
    media = p.get('propertyMedia', [])
    print(f"  Photos Count: {len(media)}")
    if media:
        print(f"  Primary Photo URL: {media[0].get('url')}")
    docs = p.get('auctionDocuments', [])
    print(f"  Docs Count: {len(docs)}")
    if docs:
        doc_url = 'https://cdn.baanknet.com/' + docs[0].get('filepath', '')
        print(f"  Statutory Notice PDF: {docs[0].get('filename')} -> {doc_url}")
    addr = str(p.get('address', '')).replace('\n', ' ').strip()
    print(f"  Address: {addr[:140]}...")
    print()
