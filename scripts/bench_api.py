import os
import requests
import time
import uuid
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')
import django
django.setup()

from auctions.security_shield import compute_request_signature

def get_shield_headers(method: str, path: str):
    nonce = uuid.uuid4().hex[:16]
    ts = int(time.time() * 1000)
    sig = compute_request_signature(method, path, ts, nonce)
    return {
        'X-KP-Nonce': nonce,
        'X-KP-Timestamp': str(ts),
        'X-KP-Signature': sig,
        'Accept-Encoding': 'gzip, deflate, br',
    }

# 1. Meta benchmark
t0 = time.perf_counter()
r1 = requests.get('http://127.0.0.1:8001/api/v1/meta', headers={'Accept-Encoding': 'gzip'})
t1 = time.perf_counter()
print(f"/api/v1/meta Initial: {r1.status_code} in {(t1-t0)*1000:.2f}ms | X-Cache: {r1.headers.get('X-Cache')} | Content-Encoding: {r1.headers.get('Content-Encoding')} | Content-Length: {len(r1.content)}")

t0 = time.perf_counter()
r2 = requests.get('http://127.0.0.1:8001/api/v1/meta', headers={'Accept-Encoding': 'gzip'})
t2 = time.perf_counter()
print(f"/api/v1/meta Cached:  {r2.status_code} in {(t2-t0)*1000:.2f}ms | X-Cache: {r2.headers.get('X-Cache')} | Content-Encoding: {r2.headers.get('Content-Encoding')}")

# 2. Properties benchmark (with KP Shield signature and GZip)
headers = get_shield_headers('GET', '/api/properties')
t0 = time.perf_counter()
r3 = requests.get('http://127.0.0.1:8001/api/properties', headers=headers)
t3 = time.perf_counter()
raw_wire = len(r3.raw.read() if hasattr(r3, 'raw') and r3.raw else r3.content)
print(f"/api/properties Initial: {r3.status_code} in {(t3-t0)*1000:.2f}ms | Encoding: {r3.headers.get('Content-Encoding')} | Content-Length: {len(r3.content)}")

headers = get_shield_headers('GET', '/api/properties')
t0 = time.perf_counter()
r4 = requests.get('http://127.0.0.1:8001/api/properties', headers=headers)
t4 = time.perf_counter()
print(f"/api/properties Cached:  {r4.status_code} in {(t4-t0)*1000:.2f}ms | Encoding: {r4.headers.get('Content-Encoding')} | Content-Length: {len(r4.content)}")

headers = get_shield_headers('GET', '/api/properties')
t0 = time.perf_counter()
r5 = requests.get('http://127.0.0.1:8001/api/properties', headers=headers)
t5 = time.perf_counter()
print(f"/api/properties Cached (3rd): {r5.status_code} in {(t5-t0)*1000:.2f}ms | Encoding: {r5.headers.get('Content-Encoding')}")

# 3. Image Proxy Benchmark
img_url = 'http://127.0.0.1:8001/api/v1/proxy-image?url=https://cdn.baanknet.com/Production/Application-Documents/Generic-Instance/Property/Images/2025/08/08/177504/402804.jpg'
t0 = time.perf_counter()
pr1 = requests.get(img_url)
t1 = time.perf_counter()
print(f"/api/v1/proxy-image 1st: {pr1.status_code} in {(t1-t0)*1000:.2f}ms | bytes={len(pr1.content)} | X-Cache={pr1.headers.get('X-Cache')} | Cache-Control={pr1.headers.get('Cache-Control')}")

t0 = time.perf_counter()
pr2 = requests.get(img_url)
t2 = time.perf_counter()
print(f"/api/v1/proxy-image 2nd: {pr2.status_code} in {(t2-t0)*1000:.2f}ms | bytes={len(pr2.content)} | X-Cache={pr2.headers.get('X-Cache')}")
