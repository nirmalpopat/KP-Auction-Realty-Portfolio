import urllib.request
import json
import ssl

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
    data = json.loads(r.read().decode('utf-8'))

items = data.get('data', [])
with_img = [p for p in items if p.get('property_image')]
with_property_blob = [p for p in items if p.get('property_image') and '/property/' in p.get('property_image')]
default_imgs = [p for p in items if p.get('property_image') and '/default/' in p.get('property_image')]

print(f"Total items: {len(items)}")
print(f"Items with property_image: {len(with_img)}")
print(f"Items with real /property/ on-site surveyor image: {len(with_property_blob)}")
print(f"Items with /default/ image: {len(default_imgs)}")

for i, p in enumerate(with_property_blob[:15]):
    print(f"[{i+1}] ID:{p.get('prop_id')} | Title: {p.get('title')[:45]} | Price: {p.get('reserve_price')} | Img: {p.get('property_image')}")
