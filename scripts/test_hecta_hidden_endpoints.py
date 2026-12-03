import urllib.request
import ssl
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)',
    'accept': 'application/json, text/plain, */*',
    'apikey': '65A53B7C46B23954CF97E2F9D8C5C',
    'origin': 'https://hecta.co',
    'referer': 'https://hecta.co/'
}

# Using sample property from Ahmedabad:
# prop_id: 43642, id: 106203, slug: commercial-shop-in-mahalaxmi-food-and-vegetable-market-iscon-square
test_urls = [
    'https://api.hecta.co/api/propertyDetailsSlug?slug=commercial-shop-in-mahalaxmi-food-and-vegetable-market-iscon-square',
    'https://api.hecta.co/api/propertyDetailsById?id=43642',
    'https://api.hecta.co/api/getDetailsbyId?id=43642',
    'https://api.hecta.co/api/get-notices?entity_id=43642',
    'https://api.hecta.co/api/getBanksForm?entity_id=43642',
    'https://api.hecta.co/api/property/documents?entity_id=43642',
    'https://api.hecta.co/api/get-authorized-officer?city=Ahmedabad',
]

for url in test_urls:
    try:
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            body = r.read().decode('utf-8')
            data = json.loads(body)
            print(f"\n=== SUCCESS: {url} ===")
            print(json.dumps(data, indent=2)[:2000])
    except Exception as e:
        print(f"\n=== ERROR: {url} -> {e} ===")
