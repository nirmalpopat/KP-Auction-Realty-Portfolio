import re
import sys
import urllib3
from pathlib import Path

urllib3.disable_warnings()
sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from stealth_crawler import get_thread_session, get_stealth_headers

s = get_thread_session()
headers = get_stealth_headers(referer="https://findauction.in/bank-property/ahmedabad", is_image=False)

url = "https://findauction.in/auction/bankofindia/factory-land-and-building-and-plant-and-machinery-in-bavla-ahmedabad-1832412"
r = s.get(url, headers=headers, timeout=15, verify=False)
imgs = re.findall(r'src=[\"\']?(//cdn\.findauction\.in/[^\"\'\s>]+|https://cdn\.findauction\.in/[^\"\'\s>]+)', r.text)
print("No-cookie status:", r.status_code, "CDN Imgs count:", len(imgs))
for u in imgs[:5]:
    print("  img:", "https:" + u if u.startswith("//") else u)
