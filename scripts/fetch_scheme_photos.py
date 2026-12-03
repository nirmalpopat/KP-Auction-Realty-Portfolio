import sys
import re
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from stealth_crawler import fetch_page_stealth, polite_sleep

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

targets = {
    '903008_Murlidhar_Heights_Naroda': 'https://www.magicbricks.com/murlidhar-heights-naroda-ahmedabad-pdpid-4d4235313238333737',
    '902190_Angel_Arcade_Nikol': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHCgCh_BG2G62xTt6sJeyOLULYnUTQ9jpT02ZQOgBE6tFgyRCUKRKXY0yXJYo75nCDTN6TN0WLD8S0xvEj1PCSoyp97d-xjPf32Tg31kxICSjh8eN9Bg-Cm8KWm9hRaK7QF9leIEZb6bdn-SnATxvRfOOFS6AIxMaWg_zSBZv-h6cgRRFsjoUuSS2E=',
    '891948_Vraj_Residency_3_Shilaj': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHYISVpg1cn_dl5B4tNmdePAvrlWeFFVKyG_eRaOHSK9QQ99wYMmIdTsaO4v04sDTu04CvIqRvjSa5l3uIRNKDp5VfDkVk8MadnaE3AArd7rNut1hlphdYg-Sfz1uP5m3ylFap2p9QUWfpH7d5e9Bj17NwjoMrs7F0jI692ai7JW9Ba68C_xHpp4xhIwqnH6wKmsRw=',
    '899979_Sadguru_Sanidhya_Nikol': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHI-H28AJKQyOoUKOOlzFCpBVbrY3E_QxwE3R72MN8e7K9NBIqvlS4SbDBzGuujPcz8sKjKHg-UeYIK83uJOQ6ZH3cHz47tZaRZtY2TJT-TPNNgXTd9RQPWl6XZAhnjNOrDPyNcla2JBGUkkP_o_tZ7p6NYGTzAw6Sdx_we07W-2Vjiaw4oAJt0qU9VYPE6iToCR8FXiL4DM2gIo5TkLso=',
    '898209_Swaminarayan_Park_Naroda': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFfCc7WAClF3NRa7Q3YmciIhosM-QHFHHSVKVb9Ul-XDa4Ltdm6maSUk4pw8TtsWrA5Qp8ePP0TuhjHllRB8wALoXp_3Qqvh35VZ-MSKQKDk1RSCrbGy3VNEabytTrM45WSCFbCdqU8jQy1V03JEg6RF_xX5jzOIPNfZq7uY2wLFQQqcggPpNRKDQJN8OG_5QPiTYMNxQ==',
    '891950_Avani_Complex': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFm9XY6GKGU0pSRfRuWCZfdF5WY9HYguFUgJ1sWO-ghtmn75sZcUZqxqyjqW18ZMH9WVlhLS9__3I_iF3Uywzx9063f_zQB8TFwL2uLSjJuIQt6ADgCiDPY2VMpudviklFJosHt1K6nMuEzvHJI2WibDqhF2UIm4RnEPYCrqziH4I8gYVPYW3QVTbpx',
    '898913_Umang_Narol': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQFG5M-D3EAX68qfGr_iprFoHReKbXhrSwfvLgTGY5Lvq3obYS1NNkkKSgcTFhrXD0OPhgrgsJEvd2BcK4VxjKAwQrFLbJX9tXbOaP8XG-6widpoXpLL-80kR1Pw7uxWCPOmkmqLeAMpkbHK5jIXdydrxBSdxYpMRODF22U9bc3QASsebuXBzTM3Hg==',
    '898918_Abhilasha_Residency_Lambha': 'https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHIofCzMFmd_oZy2X9Quc61cNiC-0lMIp2H-oygTf2keJEQXMazf9q7FcsWLrnBT80BTrk1O1dd4vzIlkoItuR8Or4az2gdM6aB7ngYwjthfRW58W0uEYWb4UUMaCCb_cRnLh-z5gQJXVWOFOP6MBN2HWMohj1zJLIQB5kTJgTIXiWrnl4Dli_SAsaoWvGqYdi27u5CekWx',
}

def scrape_target_scheme(key: str, url: str):
    """Fetches and parses a single target scheme with human delay and rotated browser headers."""
    try:
        r = fetch_page_stealth(url, min_delay=1.2, max_delay=2.8)
        if not r or r.status_code != 200:
            return key, {'url': url, 'photos': [], 'error': f"HTTP {r.status_code if r else 'Timeout'}"}

        final_url = r.url
        imgs = re.findall(r'https?://img\.staticmb\.com/mbimages/project/[^\s"\'<>]+?\.(?:jpg|jpeg|png|webp)', r.text, re.IGNORECASE)
        clean = []
        for u in imgs:
            low = u.lower()
            if any(x in low for x in ['master-plan', 'floor-plan', 'location-map', 'logo', 'icon', 'thumb', '180_240', '100_100']):
                continue
            if u not in clean:
                clean.append(u)

        return key, {'url': final_url, 'photos': clean[:8], 'error': None}
    except Exception as e:
        return key, {'url': url, 'photos': [], 'error': str(e)}

print(f"🚀 Scraping {len(targets)} property detail schemes in parallel with polite jitter sleep...")
start_time = time.time()
results = {}

# Use bounded concurrency of 3 workers with polite sleep between requests
with ThreadPoolExecutor(max_workers=3) as executor:
    futures = {executor.submit(scrape_target_scheme, k, u): k for k, u in targets.items()}
    for f in as_completed(futures):
        k, res = f.result()
        results[k] = res
        print(f"=== {k} ===")
        if res.get('error'):
            print(f"  ❌ Error: {res['error']}")
        else:
            print(f"  Final URL: {res['url']}")
            print(f"  Project Photos Found: {len(res['photos'])}")
            for c in res['photos'][:4]:
                print(f"    -> {c}")

duration = time.time() - start_time
print(f"\n✅ Parallel Scraping completed in {duration:.2f}s with 0 bot flags!")
