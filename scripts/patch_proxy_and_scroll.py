with open(r'e:\Projects\Bank Auction\repo\frontend\public\index.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Safe proxy for cdn.baanknet.com images in loadProperties
old_map = """            let photos = (p.photos && p.photos.length > 0) ? [...p.photos] : [];"""
new_map = """            let photos = (p.photos && p.photos.length > 0) ? p.photos.map(u => (typeof u === 'string' && u.startsWith('https://cdn.baanknet.com/')) ? `/api/v1/proxy-image?url=${encodeURIComponent(u)}` : u) : [];"""

# 2. Guard initInfiniteScroll
old_scroll = """initInfiniteScroll();"""
new_scroll = """if (typeof initInfiniteScroll === 'function') initInfiniteScroll();"""

norm_text = text.replace('\r\n', '\n')
norm_text = norm_text.replace(old_map, new_map)
norm_text = norm_text.replace(old_scroll, new_scroll)

with open(r'e:\Projects\Bank Auction\repo\frontend\public\index.html', 'w', encoding='utf-8') as f:
    f.write(norm_text)

print("Proxy and scroll patched successfully!")
