import urllib.request
import ssl
import re
import json

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

for chunk in ['PropertyDetails-7f65b511.js', 'PropertyDetailsRaw-9821fcdc.js', 'PropertyID-f835973c.js']:
    url = 'https://hecta-cdn-fpeqagexf7g6apdj.z03.azurefd.net/assets/' + chunk
    try:
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
            js = r.read().decode('utf-8', errors='ignore')
            urls = re.findall(r'https?://[a-zA-Z0-9_./?=&-]+|/api/[a-zA-Z0-9_./?=&-]+', js)
            print(f'=== Hecta {chunk} ===')
            print('URLs:', sorted(set(urls)))
            # Also find any fetch or axios calls
            fetches = re.findall(r'.{0,60}(?:fetch|axios|api\.hecta).{0,100}', js)
            for f in fetches[:10]:
                print('  call:', f)
    except Exception as e:
        print(chunk, e)

b_url = 'https://baanknet.com/_next/static/chunks/9ddcc316c7e689fe.js'
req = urllib.request.Request(b_url, headers={'User-Agent': 'Mozilla/5.0'})
with urllib.request.urlopen(req, context=ctx, timeout=10) as r:
    js = r.read().decode('utf-8', errors='ignore')
    print('\n=== Baanknet 9ddcc316c7e689fe.js ===')
    for m in re.finditer(r'api/v1/[a-zA-Z0-9_/-]+', js):
        start = max(0, m.start() - 40)
        end = min(len(js), m.end() + 180)
        print(' ', js[start:end])
