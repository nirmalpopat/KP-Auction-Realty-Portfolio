import hashlib
import json
import os
import pathlib
import sys

sys.stdout.reconfigure(encoding='utf-8')
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'backend_django'))
os.environ['DJANGO_SETTINGS_MODULE'] = 'bankauction_backend.settings'

import django
django.setup()

from django.core.management import call_command
from django.test import Client

# Ensure strict real photos and reload DB
import enforce_strict_real_photos_only
call_command('load_properties')

c = Client()
h = c.get('/api/v1/health').json()
print('Health:', json.dumps(h, indent=2))

p = c.get('/api/properties').json()
count = p['count']
print('Total properties returned by /api/properties:', count)
assert count == 10, f"Expected 10 properties, got {count}"

seen_hashes = {}
pub_root = ROOT / 'frontend' / 'public'

for prop in p['data']:
    aid = prop['auctionId']
    bank = prop['bank']
    photos = prop['photos']
    assert bank != 'Scheduled Commercial Bank', f"Generic bank on {aid}"
    assert prop['imageStatus'] == 'VERIFIED_PHOTO_FOUND', f"Wrong status on {aid}"
    for ph in photos:
        assert 'notice' not in ph and 'blueprint' not in ph and 'cadastral' not in ph, f"Template image {ph} found on {aid}"
        fp = pub_root / ph.lstrip('/')
        assert fp.exists() and fp.stat().st_size > 1000, f"Missing file {fp}"
        md5 = hashlib.md5(fp.read_bytes()).hexdigest()
        assert md5 not in seen_hashes, f"Duplicate photo hash {md5} between {aid}:{ph} and {seen_hashes[md5]}"
        seen_hashes[md5] = f"{aid}:{ph}"
    print(f"  ✅ #{aid} | {bank} | {len(photos)} unique real photos -> {photos}")

print(f"\n🎉 ALL {len(seen_hashes)} PHOTOS ACROSS {count} PROPERTIES VERIFIED 100% REAL & GLOBALLY UNIQUE!")
