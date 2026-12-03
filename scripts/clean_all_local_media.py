import os
import shutil
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 1. Update index.html fallbacks
html_paths = [
    ROOT / 'frontend' / 'public' / 'index.html',
    ROOT / 'index.html',
]

for hp in html_paths:
    if hp.exists():
        text = hp.read_text(encoding='utf-8')
        text = text.replace("this.src='/notices/notice_${p.auctionId}.jpg'", "this.src='/kp_logo.png'")
        text = text.replace("this.src='/notices/notice_${p.auctionId}.jpg';", "this.src='/kp_logo.png';")
        text = text.replace("`/notices/notice_${p.auctionId}.jpg`", "'/kp_logo.png'")
        text = text.replace("`/notices/notice_${currentDetailProp.auctionId}.jpg`", "'/kp_logo.png'")
        text = text.replace("`/notices/notice_${item.auctionId}.jpg`", "'/kp_logo.png'")
        hp.write_text(text, encoding='utf-8')
        print(f"Updated fallbacks in {hp}")

# 2. Update properties data to clear localNoticeUrl and ensure direct CDN PDFs
data_paths = [
    ROOT / 'data' / 'eauctions_properties.json',
    ROOT.parent / 'data' / 'eauctions_properties.json',
]

for dp in data_paths:
    if dp.exists():
        data = json.load(open(dp, encoding='utf-8'))
        for p in data:
            p['localNoticeUrl'] = ''
            if p.get('auctionId') == '891198':
                p['noticeUrl'] = 'https://cdn.baanknet.com/Production/Application-Documents/Generic-Instance/Auction/Auctioneer/auction-document/44/370292/485823.pdf'
                p['auctionDocuments'] = [{
                    'url': 'https://cdn.baanknet.com/Production/Application-Documents/Generic-Instance/Auction/Auctioneer/auction-document/44/370292/485823.pdf',
                    'filename': 'sale notice Unity Car auc dt 20.09.2026.pdf',
                    'description': 'Official Bank Sale Notice PDF'
                }]
                if 'aiDueDiligence' in p and isinstance(p['aiDueDiligence'], dict):
                    p['aiDueDiligence']['statutoryNoticePdf'] = p['noticeUrl']
        json.dump(data, open(dp, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
        print(f"Updated properties data in {dp}")

# 3. Delete notices folders
target_notices = [
    ROOT / 'frontend' / 'public' / 'notices',
    ROOT / 'public' / 'notices',
    ROOT.parent / 'public' / 'notices',
    ROOT.parent / 'frontend' / 'public' / 'notices',
]

for nd in target_notices:
    if nd.exists():
        shutil.rmtree(nd)
        print(f"Deleted folder: {nd}")

print("All local notices removed and replaced with direct CDN PDF links!")
