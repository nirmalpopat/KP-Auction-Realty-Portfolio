import sqlite3, sys
sys.path.append('repo/backend')
from auctions.instagram.creative_generator import generate_feed_post, generate_story_post

conn = sqlite3.connect('repo/backend/db.sqlite3')
cur = conn.cursor()
cur.execute("SELECT property_id, title, city, reserve_price, emd_amount, bank, auction_date, real_photo_url, image_url, possession_type FROM auctions_property WHERE real_photo_url != '' ORDER BY id DESC LIMIT 1")
r = cur.fetchone()
prop = {
    'property_id': r[0],
    'title': r[1],
    'city': r[2],
    'reserve_price': r[3],
    'emd_amount': r[4],
    'bank': r[5],
    'auction_date': r[6],
    'photo_source': r[7] or r[8],
    'possession_type': r[9]
}
p1 = generate_feed_post(prop, 'repo/backend/auctions/instagram/test_feed.jpg', 'branding/profile_photo.png')
p2 = generate_story_post(prop, 'repo/backend/auctions/instagram/test_story.jpg', 'branding/profile_photo.png')
print('Generated Feed Post:', p1)
print('Generated Story Post:', p2)
