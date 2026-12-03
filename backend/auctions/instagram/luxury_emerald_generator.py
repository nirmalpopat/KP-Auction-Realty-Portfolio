import os
import io
import math
import requests
from PIL import Image, ImageDraw, ImageFont

def format_inr(amount):
    try:
        val = float(amount)
        if val >= 10000000:
            return f"₹ {val / 10000000:.2f} Cr"
        elif val >= 100000:
            return f"₹ {val / 100000:.2f} Lakhs"
        elif val > 0:
            return f"₹ {val:,.0f}"
        return "Price on Request"
    except Exception:
        return str(amount)

# Path to the base master template approved by the user
MASTER_TEMPLATE_PATH = r'C:\Users\popat\.gemini\antigravity\brain\8da427cb-dbaa-408c-91fa-51322e999410\.user_uploaded\media_1794853708161_594b4554.jpg'

def render_luxury_emerald_card(property_data, output_path, photo_path=None):
    """
    Renders the approved Luxury Emerald & Gold composite visual:
    - Real property photograph on the right (feathered into the sky)
    - Untrimmed typography on open daylight sky
    - Dynamic bank ribbon
    - Dynamic reserve price and market value cards
    - 3D Gold rosette below-market value seal
    """
    if os.path.exists(MASTER_TEMPLATE_PATH):
        master_img = Image.open(MASTER_TEMPLATE_PATH).convert('RGB')
    else:
        # Fallback if master image path is missing
        master_img = Image.new('RGB', (571, 1024), color=(241, 245, 249))

    W, H = master_img.size
    composite = master_img.copy()
    draw = ImageDraw.Draw(composite)

    bank_name = property_data.get('bank', 'State Bank of India')
    city_name = (property_data.get('city') or 'Ahmedabad').capitalize()
    title = property_data.get('title') or property_data.get('property_name') or 'Premium Property'
    subtype = property_data.get('subtype') or property_data.get('property_type') or 'Residential Flat'
    reserve_price = float(property_data.get('reserve_price') or 0)
    market_price = float(property_data.get('market_price') or property_data.get('open_market_value') or (reserve_price * 1.35))
    auction_date = str(property_data.get('auction_date') or 'Coming Soon')
    possession = property_data.get('possession') or 'Physical Possession'
    prop_type = property_data.get('prop_type') or property_data.get('property_type') or 'Residential'

    # 1. Bank Ribbon
    for x in range(38, 375):
        factor = (x - 38) / (375 - 38)
        r = int(5 + (14 - 5) * factor)
        g = int(75 + (98 - 75) * factor)
        b = int(48 + (66 - 48) * factor)
        draw.line([(x, 32), (x, 65)], fill=(r, g, b))

    font_bank = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 14)
    draw.text((45, 40), bank_name[:22], fill=(255, 255, 255), font=font_bank)
    bw_len = draw.textlength(bank_name[:22], font=font_bank)
    draw.text((45 + bw_len + 8, 40), '|', fill=(20, 184, 166), font=font_bank)
    draw.text((45 + bw_len + 20, 40), 'Official Bank Auction', fill=(254, 240, 138), font=font_bank)

    # 2. City Pill (Top Right)
    city_text = f"📍 {city_name}"
    draw.rounded_rectangle((415, 24, 555, 75), radius=12, fill=(255, 255, 255), outline=(15, 118, 110), width=2)
    font_city = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 16)
    draw.text((432, 38), city_text, fill=(2, 44, 34), font=font_city)

    # 3. Soft Daylight Sky Area (x: 0..340, y: 85..315)
    sky_patch = Image.new('RGB', (340, 230))
    s_draw = ImageDraw.Draw(sky_patch)
    for y in range(230):
        fac = y / 230
        r = int(226 + (235 - 226) * fac)
        g = int(238 + (245 - 238) * fac)
        b = int(250 + (253 - 250) * fac)
        s_draw.line([(0, y), (340, y)], fill=(r, g, b))

    s_mask = Image.new('L', (340, 230), 255)
    sm_draw = ImageDraw.Draw(s_mask)
    for x in range(300, 340):
        alpha = int(255 * ((340 - x) / 40))
        sm_draw.line([(x, 0), (x, 230)], fill=alpha)

    composite.paste(sky_patch, (0, 85), s_mask)

    # 4. Real Property Photo on Right (X=280..W, Y=80..555)
    real_photo = photo_path or property_data.get('photo') or property_data.get('real_photo_url')
    if real_photo and os.path.exists(str(real_photo)):
        try:
            real_img = Image.open(real_photo).convert('RGB')
            bw = W - 280
            bh = 555 - 80
            ir = real_img.width / real_img.height
            tr = bw / bh
            if ir > tr:
                nh = bh
                nw = int(nh * ir)
            else:
                nw = bw
                nh = int(nw / tr)
            resized_tower = real_img.resize((nw, nh), Image.Resampling.LANCZOS)
            cx = (nw - bw) // 2
            cy = (nh - bh) // 2
            cropped_tower = resized_tower.crop((cx, cy, cx + bw, cy + bh))

            b_mask = Image.new('L', (bw, bh), 255)
            bm_draw = ImageDraw.Draw(b_mask)
            for x in range(35):
                bm_draw.line([(x, 0), (x, bh)], fill=int(255 * (x / 35)))

            composite.paste(cropped_tower, (280, 80), b_mask)
        except Exception as e:
            print(f"Warning: Failed to composite real photo {real_photo}: {e}")

    # 5. Typeset Property Title, Subtype & Address
    draw = ImageDraw.Draw(composite)
    words = title.split()
    if len(words) <= 2 or len(title) <= 14:
        font_title = ImageFont.truetype(r'C:\Windows\Fonts\georgiab.ttf', 32)
        draw.text((35, 125), title, fill=(2, 44, 34), font=font_title)
        sub_y = 175
    else:
        mid = len(words) // 2
        line1 = " ".join(words[:mid])
        line2 = " ".join(words[mid:])
        font_title = ImageFont.truetype(r'C:\Windows\Fonts\georgiab.ttf', 28)
        draw.text((35, 110), line1, fill=(2, 44, 34), font=font_title)
        draw.text((35, 148), line2, fill=(2, 44, 34), font=font_title)
        sub_y = 198

    # Subtype Pill
    font_sub = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 13)
    pw = int(draw.textlength(subtype[:30], font=font_sub)) + 24
    draw.rounded_rectangle((35, sub_y, 35 + pw, sub_y + 28), radius=8, fill=(254, 240, 138))
    draw.text((47, sub_y + 5), subtype[:30], fill=(133, 77, 14), font=font_sub)

    # Location
    loc_raw = property_data.get('location') or f"Prime Location, {city_name}"
    loc_lines = loc_raw.split('\n') if isinstance(loc_raw, str) else loc_raw
    font_loc = ImageFont.truetype(r'C:\Windows\Fonts\segoeui.ttf', 13)
    draw.text((35, sub_y + 36), loc_lines[0][:32], fill=(71, 85, 105), font=font_loc)
    if len(loc_lines) > 1:
        draw.text((35, sub_y + 54), loc_lines[1][:32], fill=(71, 85, 105), font=font_loc)

    # 6. Left Emerald Card Price
    card_patch = Image.new('RGB', (215, 88))
    cp_draw = ImageDraw.Draw(card_patch)
    for y in range(88):
        fac = y / 88
        r = int(10 + (5 - 10) * fac)
        g = int(100 + (60 - 100) * fac)
        b = int(72 + (41 - 72) * fac)
        cp_draw.line([(0, y), (215, y)], fill=(r, g, b))
    composite.paste(card_patch, (53, 642))

    draw = ImageDraw.Draw(composite)
    res_str = format_inr(reserve_price)
    font_price = ImageFont.truetype(r'C:\Windows\Fonts\georgiab.ttf', 32 if len(res_str) < 14 else 27)
    draw.text((58, 655), res_str, fill=(254, 240, 138), font=font_price)

    # 7. Right White Card Market Value
    draw.rounded_rectangle((305, 625, 525, 675), radius=8, fill=(255, 255, 255))
    mkt_str = format_inr(market_price)
    font_mkt = ImageFont.truetype(r'C:\Windows\Fonts\georgiab.ttf', 26)
    draw.text((310, 630), mkt_str, fill=(15, 23, 42), font=font_mkt)

    # Upside
    upside_amt = max(0.0, market_price - reserve_price)
    upside_str = f"Instant Upside: +{format_inr(upside_amt)}"
    draw.rounded_rectangle((305, 678, 515, 712), radius=8, fill=(22, 101, 52))
    font_up = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 13)
    draw.text((320, 686), upside_str, fill=(255, 255, 255), font=font_up)

    # 8. Specs Bar
    draw.rounded_rectangle((40, 818, 530, 855), radius=4, fill=(255, 255, 255))
    font_spec = ImageFont.truetype(r'C:\Windows\Fonts\segoeuib.ttf', 14)
    draw.text((55, 825), str(auction_date)[:11], fill=(15, 23, 42), font=font_spec)
    draw.text((215, 825), "Physical Possession", fill=(22, 101, 52), font=font_spec)
    draw.text((410, 825), str(prop_type)[:12], fill=(15, 23, 42), font=font_spec)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    composite.save(output_path, 'JPEG', quality=95)
    return output_path
