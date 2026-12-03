import urllib.request
import json
import ssl
import os
import glob

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

req = urllib.request.Request(
    'https://api.hecta.co/api/propertyList1?query=ahmedabad&type=published&sortBy=closing_soon&propertyType=&page=1',
    headers={
        'accept': 'application/json, text/plain, */*',
        'apikey': '65A53B7C46B23954CF97E2F9D8C5C',
        'origin': 'https://hecta.co',
        'referer': 'https://hecta.co/',
        'user-agent': 'Mozilla/5.0'
    }
)
with urllib.request.urlopen(req, context=ctx) as r:
    raw_data = json.loads(r.read().decode('utf-8'))

items = raw_data.get('data', [])
real_props = [p for p in items if p.get('property_image') and '/property/' in p.get('property_image')]

print(f"Total Hecta items: {len(items)}, with real photos: {len(real_props)}")

for i in range(min(5, len(real_props))):
    p = real_props[i]
    print(f"#{i+1}: ID={p.get('prop_id')} | Title={p.get('title')} | Bank={p.get('bank')} | Price={p.get('reserve_price')}")
    print(f"    Possession={p.get('possession_status')} | Image={p.get('property_image')}")
