import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

WIDTH, HEIGHT = 1080, 1350

def get_font(size, bold=False):
    font_name = 'segoeuib.ttf' if bold else 'segoeui.ttf'
    font_path = os.path.join(r'C:\Windows\Fonts', font_name)
    if os.path.exists(font_path):
        try:
            return ImageFont.truetype(font_path, size)
        except Exception:
            pass
    arial_name = 'arialbd.ttf' if bold else 'arial.ttf'
    font_path = os.path.join(r'C:\Windows\Fonts', arial_name)
    if os.path.exists(font_path):
        try:
            return ImageFont.truetype(font_path, size)
        except Exception:
            pass
    return ImageFont.load_default()

def draw_pill(draw, bbox, fill, outline=None, width=1, radius=None):
    r = radius if radius is not None else (bbox[3] - bbox[1]) // 2
    draw.rounded_rectangle(bbox, radius=r, fill=fill, outline=outline, width=width)

# ==============================================================================
# STYLE 1: CINEMATIC FULL-BLEED (Modern Instagram Real Estate Trend)
# Edge-to-edge photography, deep atmospheric gradient overlay, sleek typography
# ==============================================================================
def render_style_1_cinematic(photo_path, logo_path, out_path):
    canvas = Image.new('RGB', (WIDTH, HEIGHT), color=(10, 15, 29))

    # 1. Full-bleed photo with crop & zoom
    raw_img = Image.open(photo_path).convert('RGB')
    target_h = int(HEIGHT * 0.72)
    img_ratio = raw_img.width / raw_img.height
    target_ratio = WIDTH / target_h

    if img_ratio > target_ratio:
        nh = target_h
        nw = int(nh * img_ratio)
    else:
        nw = WIDTH
        nh = int(nw / img_ratio)

    resized = raw_img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - WIDTH) // 2
    top = (nh - target_h) // 2
    cropped = resized.crop((left, top, left + WIDTH, top + target_h))
    canvas.paste(cropped, (0, 0))

    # 2. Smooth gradient fade from photo to dark slate bottom
    gradient = Image.new('RGBA', (WIDTH, target_h), (0, 0, 0, 0))
    g_draw = ImageDraw.Draw(gradient)
    fade_start = int(target_h * 0.45)
    for y in range(fade_start, target_h):
        alpha = int(255 * ((y - fade_start) / (target_h - fade_start)) ** 1.6)
        g_draw.line([(0, y), (WIDTH, y)], fill=(11, 19, 43, min(255, alpha)))
    canvas.paste(gradient, (0, 0), gradient)

    # Fill lower canvas
    draw = ImageDraw.Draw(canvas)
    draw.rectangle([(0, target_h), (WIDTH, HEIGHT)], fill=(11, 19, 43))

    # 3. Top Floating Badges
    # Official Bank Auction Pill
    draw_pill(draw, (50, 50, 420, 105), fill=(15, 23, 42, 230), outline=(245, 158, 11), width=2, radius=12)
    draw.text((75, 63), "🏛️ OFFICIAL BANK AUCTION", fill=(245, 158, 11), font=get_font(22, bold=True))

    # Location Pill
    draw_pill(draw, (WIDTH - 260, 50, WIDTH - 50, 105), fill=(30, 58, 138), outline=None, radius=12)
    draw.text((WIDTH - 235, 63), "📍 AHMEDABAD", fill=(255, 255, 255), font=get_font(22, bold=True))

    # Urgent / Discount floating badge on photo
    draw_pill(draw, (50, target_h - 130, 360, target_h - 75), fill=(220, 38, 38), radius=10)
    draw.text((70, target_h - 118), "🔥 25% BELOW MARKET VALUE", fill=(255, 255, 255), font=get_font(19, bold=True))

    # 4. Content Area
    content_y = target_h - 40

    # Title
    draw.text((50, content_y), "Devkrupa Glory - 3 BHK Luxury Apartment", fill=(255, 255, 255), font=get_font(42, bold=True))
    draw.text((50, content_y + 55), "Near Vaishno Devi Circle, SG Highway, Ahmedabad", fill=(148, 163, 184), font=get_font(24, bold=False))

    # 5. Price Display Block
    price_y = content_y + 115
    draw.rounded_rectangle((50, price_y, WIDTH - 50, price_y + 130), radius=16, fill=(20, 31, 60), outline=(245, 158, 11), width=2)
    draw.text((80, price_y + 20), "AUCTION RESERVE PRICE", fill=(148, 163, 184), font=get_font(20, bold=True))
    draw.text((80, price_y + 50), "₹ 48.50 LAKHS", fill=(245, 158, 11), font=get_font(56, bold=True))

    # Market Price comparison inside card
    draw.text((WIDTH - 420, price_y + 35), "Est. Market: ₹ 65.00 L", fill=(148, 163, 184), font=get_font(22, bold=False))
    draw.text((WIDTH - 420, price_y + 68), "Instant Upside: +₹ 16.5 L", fill=(52, 211, 153), font=get_font(24, bold=True))

    # 6. Specs Pill Row (Bank | Date | Possession)
    specs_y = price_y + 155
    col_w = (WIDTH - 100 - 30) // 3
    specs = [
        ("BANK", "State Bank of India", (56, 189, 248)),
        ("AUCTION DATE", "28 Nov 2026", (245, 158, 11)),
        ("POSSESSION", "Physical Possession", (52, 211, 153))
    ]
    for i, (lbl, val, col) in enumerate(specs):
        cx = 50 + i * (col_w + 15)
        draw.rounded_rectangle((cx, specs_y, cx + col_w, specs_y + 80), radius=12, fill=(17, 24, 39), outline=(55, 65, 81), width=1)
        draw.text((cx + 15, specs_y + 12), lbl, fill=(156, 163, 175), font=get_font(15, bold=True))
        draw.text((cx + 15, specs_y + 38), val, fill=col, font=get_font(20, bold=True))

    # 7. CTA Footer Strip
    cta_y = HEIGHT - 85
    draw.rectangle([(0, cta_y), (WIDTH, HEIGHT)], fill=(30, 58, 138))
    draw.text((50, cta_y + 28), "💬 COMMENT 'DEAL' OR DM TO GET FULL TENDER NOTICE & MAP", fill=(255, 255, 255), font=get_font(24, bold=True))

    canvas.save(out_path, "JPEG", quality=95)


# ==============================================================================
# STYLE 2: EDITORIAL LUXURY (Clean Ivory & Champagne - Sotheby's / Architectural)
# Elegant, clean, high-contrast, premium real-estate advisory look
# ==============================================================================
def render_style_2_editorial(photo_path, logo_path, out_path):
    canvas = Image.new('RGB', (WIDTH, HEIGHT), color=(250, 250, 249)) # Warm Ivory
    draw = ImageDraw.Draw(canvas)

    # 1. Elegant Header Bar
    draw.rectangle([(0, 0), (WIDTH, 8)], fill=(180, 83, 9)) # Warm Amber Accent

    # Brand Title Header
    draw.text((60, 45), "BANK AUCTION ADVISORY", fill=(120, 53, 15), font=get_font(22, bold=True))
    draw.text((WIDTH - 250, 45), "AHMEDABAD DEALS", fill=(100, 116, 139), font=get_font(20, bold=True))
    draw.line([(60, 85), (WIDTH - 60, 85)], fill=(226, 232, 240), width=1)

    # 2. Framed Hero Photograph with luxury border
    photo_box = (60, 110, WIDTH - 60, 780)
    photo_w = photo_box[2] - photo_box[0]
    photo_h = photo_box[3] - photo_box[1]

    raw_img = Image.open(photo_path).convert('RGB')
    img_ratio = raw_img.width / raw_img.height
    target_ratio = photo_w / photo_h
    if img_ratio > target_ratio:
        nh = photo_h
        nw = int(nh * img_ratio)
    else:
        nw = photo_w
        nh = int(nw / img_ratio)
    resized = raw_img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - photo_w) // 2
    top = (nh - photo_h) // 2
    cropped = resized.crop((left, top, left + photo_w, top + photo_h))

    canvas.paste(cropped, (photo_box[0], photo_box[1]))
    draw.rectangle(photo_box, outline=(214, 211, 209), width=2)

    # Floating Tag on Photo
    draw_pill(draw, (90, 140, 440, 195), fill=(15, 23, 42), radius=8)
    draw.text((115, 152), "SARFAESI PUBLIC AUCTION", fill=(251, 191, 36), font=get_font(20, bold=True))

    draw_pill(draw, (photo_box[2] - 250, photo_box[3] - 70, photo_box[2] - 30, photo_box[3] - 20), fill=(22, 101, 52), radius=8)
    draw.text((photo_box[2] - 235, photo_box[3] - 58), "PHYSICAL POSSESSION", fill=(255, 255, 255), font=get_font(18, bold=True))

    # 3. Property Details (Clean Editorial Typography)
    draw.text((60, 820), "Devkrupa Glory - 3 BHK Premium Residence", fill=(28, 25, 23), font=get_font(40, bold=True))
    draw.text((60, 875), "Near Vaishno Devi Circle, SG Highway • Ahmedabad", fill=(120, 113, 108), font=get_font(24, bold=False))

    # 4. Big Price Card (Forest Emerald & Warm Champagne)
    price_y = 930
    draw.rounded_rectangle((60, price_y, WIDTH - 60, price_y + 145), radius=12, fill=(245, 245, 244), outline=(214, 211, 209), width=2)
    draw.text((95, price_y + 22), "RESERVE PRICE (STARTING BID)", fill=(120, 113, 108), font=get_font(20, bold=True))
    draw.text((95, price_y + 55), "₹ 48,50,000", fill=(21, 128, 61), font=get_font(60, bold=True))

    draw_pill(draw, (WIDTH - 380, price_y + 40, WIDTH - 95, price_y + 105), fill=(254, 243, 199), outline=(245, 158, 11), width=1, radius=8)
    draw.text((WIDTH - 355, price_y + 58), "📉 EST. 25% DISCOUNT", fill=(180, 83, 9), font=get_font(22, bold=True))

    # 5. Detail Row
    info_y = price_y + 170
    specs = [
        ("INSTITUTION", "State Bank of India"),
        ("AUCTION DATE", "28 November 2026"),
        ("EMD AMOUNT (10%)", "₹ 4.85 Lakhs")
    ]
    card_w = (WIDTH - 120 - 40) // 3
    for i, (label, val) in enumerate(specs):
        cx = 60 + i * (card_w + 20)
        draw.rounded_rectangle((cx, info_y, cx + card_w, info_y + 85), radius=8, fill=(255, 255, 255), outline=(226, 232, 240), width=1)
        draw.text((cx + 15, info_y + 15), label, fill=(120, 113, 108), font=get_font(16, bold=True))
        draw.text((cx + 15, info_y + 45), val, fill=(28, 25, 23), font=get_font(21, bold=True))

    # 6. Bottom Banner CTA
    cta_y = HEIGHT - 110
    draw.rounded_rectangle((60, cta_y, WIDTH - 60, cta_y + 75), radius=10, fill=(15, 23, 42))
    draw.text((100, cta_y + 24), "💬 Comment 'DEAL' or DM for Verified Legal Notice & Bid Assistance", fill=(255, 255, 255), font=get_font(24, bold=True))

    canvas.save(out_path, "JPEG", quality=95)


# ==============================================================================
# STYLE 3: HIGH-TECH INVESTMENT DECK (Cyber Navy & Electric Cyan)
# Punchy financial metrics, ROI / Equity highlight, dynamic investor look
# ==============================================================================
def render_style_3_investment(photo_path, logo_path, out_path):
    canvas = Image.new('RGB', (WIDTH, HEIGHT), color=(6, 11, 25)) # Deep Cyber Navy
    draw = ImageDraw.Draw(canvas)

    # 1. Glowing Header Badge
    draw.rectangle([(0, 0), (WIDTH, 10)], fill=(6, 182, 212)) # Electric Cyan
    draw_pill(draw, (50, 45, 380, 100), fill=(15, 23, 42), outline=(6, 182, 212), width=2, radius=12)
    draw.text((75, 58), "⚡ DISTRESSED ASSET DEAL", fill=(6, 182, 212), font=get_font(22, bold=True))

    draw_pill(draw, (WIDTH - 280, 45, WIDTH - 50, 100), fill=(15, 23, 42), outline=(147, 51, 234), width=1, radius=12)
    draw.text((WIDTH - 250, 58), "📍 AHMEDABAD", fill=(216, 180, 254), font=get_font(22, bold=True))

    # 2. Main Photo Showcase with Rounded Frame & Neon Border
    photo_box = (50, 120, WIDTH - 50, 730)
    photo_w = photo_box[2] - photo_box[0]
    photo_h = photo_box[3] - photo_box[1]

    raw_img = Image.open(photo_path).convert('RGB')
    img_ratio = raw_img.width / raw_img.height
    target_ratio = photo_w / photo_h
    if img_ratio > target_ratio:
        nh = photo_h
        nw = int(nh * img_ratio)
    else:
        nw = photo_w
        nh = int(nw / img_ratio)
    resized = raw_img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - photo_w) // 2
    top = (nh - photo_h) // 2
    cropped = resized.crop((left, top, left + photo_w, top + photo_h))

    mask = Image.new('L', (photo_w, photo_h), 0)
    mask_draw = ImageDraw.Draw(mask)
    mask_draw.rounded_rectangle((0, 0, photo_w, photo_h), radius=20, fill=255)
    canvas.paste(cropped, (photo_box[0], photo_box[1]), mask)
    draw.rounded_rectangle(photo_box, radius=20, fill=None, outline=(51, 65, 85), width=2)

    # Possession & Verified Badge on Image
    draw_pill(draw, (75, 655, 340, 705), fill=(16, 185, 129), radius=10)
    draw.text((95, 667), "✓ PHYSICAL POSSESSION", fill=(255, 255, 255), font=get_font(20, bold=True))

    # 3. Property Name
    draw.text((50, 760), "Devkrupa Glory - 3 BHK Apartment", fill=(255, 255, 255), font=get_font(42, bold=True))
    draw.text((50, 815), "Near Vaishno Devi Circle, SG Highway, Ahmedabad", fill=(148, 163, 184), font=get_font(24, bold=False))

    # 4. Financial Deal Card (Split 2-Column: Reserve vs Market)
    card_y = 865
    draw.rounded_rectangle((50, card_y, WIDTH - 50, card_y + 175), radius=18, fill=(15, 23, 42), outline=(6, 182, 212), width=2)

    # Left: Reserve Price
    draw.text((80, card_y + 25), "STARTING AUCTION BID", fill=(148, 163, 184), font=get_font(20, bold=True))
    draw.text((80, card_y + 60), "₹ 48.50 L", fill=(245, 158, 11), font=get_font(64, bold=True))

    # Divider line
    draw.line([(WIDTH // 2 + 30, card_y + 25), (WIDTH // 2 + 30, card_y + 150)], fill=(51, 65, 85), width=2)

    # Right: ROI & Market Upside
    rx = WIDTH // 2 + 65
    draw.text((rx, card_y + 25), "MARKET VALUATION", fill=(148, 163, 184), font=get_font(20, bold=True))
    draw.text((rx, card_y + 55), "₹ 65.00 L", fill=(255, 255, 255), font=get_font(36, bold=True))
    draw.text((rx, card_y + 105), "⚡ Save ₹ 16.5 L (25% Margin)", fill=(52, 211, 153), font=get_font(24, bold=True))

    # 5. Metadata Badges
    meta_y = card_y + 195
    col_w = (WIDTH - 100 - 30) // 3
    stats = [
        ("LENDER BANK", "State Bank of India", (56, 189, 248)),
        ("AUCTION DATE", "28 Nov 2026", (245, 158, 11)),
        ("10% EMD AMOUNT", "₹ 4,85,000", (167, 139, 250))
    ]
    for i, (label, val, text_col) in enumerate(stats):
        cx = 50 + i * (col_w + 15)
        draw.rounded_rectangle((cx, meta_y, cx + col_w, meta_y + 85), radius=12, fill=(15, 23, 42), outline=(51, 65, 85), width=1)
        draw.text((cx + 15, meta_y + 15), label, fill=(148, 163, 184), font=get_font(15, bold=True))
        draw.text((cx + 15, meta_y + 45), val, fill=text_col, font=get_font(21, bold=True))

    # 6. Bottom Banner
    cta_y = HEIGHT - 120
    draw.rounded_rectangle((50, cta_y, WIDTH - 50, cta_y + 85), radius=14, fill=(6, 182, 212))
    draw.text((80, cta_y + 25), "💬 COMMENT 'DEAL' TO RECEIVE STATUTORY SARFAESI NOTICE & MAP", fill=(10, 15, 29), font=get_font(22, bold=True))

    canvas.save(out_path, "JPEG", quality=95)


if __name__ == '__main__':
    photo = 'verified_property_images/03_eauc_900023_Devkrupa_Glory_Tower.jpg'
    logo = 'branding/profile_photo.png'
    out_dir = 'branding/design_styles'
    os.makedirs(out_dir, exist_ok=True)

    print("Rendering Style 1 (Cinematic Dark Full-Bleed)...")
    render_style_1_cinematic(photo, logo, os.path.join(out_dir, 'style_1_cinematic.jpg'))

    print("Rendering Style 2 (Editorial Luxury Ivory)...")
    render_style_2_editorial(photo, logo, os.path.join(out_dir, 'style_2_editorial.jpg'))

    print("Rendering Style 3 (High-Tech Investment Deck)...")
    render_style_3_investment(photo, logo, os.path.join(out_dir, 'style_3_investment.jpg'))

    print("All 3 designs generated in:", out_dir)
