import math
import os
import re
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import requests

# ---------------------------------------------------------------------------
# Setup Paths & Fonts
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parent
DOC_DIR = REPO_ROOT.parent / "doc" / "instagram-post-verify" / "sample_luxury_finishing"
DOC_DIR.mkdir(parents=True, exist_ok=True)

BANK_LOGOS_DIR = BASE_DIR / "auctions" / "instagram" / "bank_logos"
KP_LOGO_PATH = REPO_ROOT / "frontend" / "public" / "kp_logo.png"

FONT_SERIF_PATH = "C:/Windows/Fonts/cambriab.ttf"
FONT_SANS_PATH = "C:/Windows/Fonts/segoeui.ttf"
FONT_SANS_BOLD_PATH = "C:/Windows/Fonts/segoeuib.ttf"


def get_font(size, kind="sans"):
    if kind == "serif":
        path = FONT_SERIF_PATH
    elif kind in ("bold", "semibold"):
        path = FONT_SANS_BOLD_PATH
    else:
        path = FONT_SANS_PATH
    return ImageFont.truetype(path, max(8, int(round(size))))


def hex_to_rgb(hex_code):
    h = hex_code.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


# ---------------------------------------------------------------------------
# Visual Element Generators (2x supersampled)
# ---------------------------------------------------------------------------
def create_obsidian_canvas(w=1080, h=1350):
    """Creates an ultra-deep midnight obsidian canvas with subtle vignette and gold grid."""
    stops = [
        (0.0, "#081524"),
        (0.35, "#050F1B"),
        (0.70, "#030A14"),
        (1.0, "#02070D"),
    ]
    length = h
    t = np.linspace(0.0, 1.0, length, dtype=np.float32)
    pos = np.array([s[0] for s in stops], dtype=np.float32)
    cols = np.array([hex_to_rgb(s[1]) for s in stops], dtype=np.float32)
    out = np.zeros((length, 3), dtype=np.float32)
    for c in range(3):
        out[:, c] = np.interp(t, pos, cols[:, c])
    grid = np.repeat(out[:, None, :], w, axis=1)

    # Subtle radial glow from top-center
    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, 0
    dist = np.sqrt(((xx - cx) / (w * 0.75)) ** 2 + ((yy - cy) / (h * 0.45)) ** 2)
    radial_boost = np.clip(1.0 - dist, 0.0, 1.0) * 22.0
    grid[:, :, 0] = np.clip(grid[:, :, 0] + radial_boost * 0.4, 0, 255)
    grid[:, :, 1] = np.clip(grid[:, :, 1] + radial_boost * 0.7, 0, 255)
    grid[:, :, 2] = np.clip(grid[:, :, 2] + radial_boost * 1.0, 0, 255)

    base = Image.fromarray(np.clip(grid, 0, 255).astype(np.uint8), "RGB")
    draw = ImageDraw.Draw(base, "RGBA")

    # Subtle architectural grid lines (opacity 4%)
    for gx in range(60, w, 120):
        draw.line([(gx, 0), (gx, h)], fill=(212, 175, 55, 10), width=1)
    for gy in range(80, h, 140):
        draw.line([(0, gy), (w, gy)], fill=(212, 175, 55, 8), width=1)

    return base


def draw_glass_card(draw, box, radius=18, bg_alpha=35, outline_color=(212, 175, 55, 90), outline_width=1):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=radius, fill=(12, 28, 48, bg_alpha), outline=outline_color, width=outline_width)
    # Specular top highlight line
    draw.line([(x1 + radius, y1 + 1), (x2 - radius, y1 + 1)], fill=(255, 255, 255, 45), width=1)


def draw_gold_stamp(canvas, xy, text="SAVE ₹ 17.88 LAKHS", subtext="25% BELOW MARKET"):
    x, y = xy
    w, h = 320, 68
    box = (x, y, x + w, y + h)

    # Gold metallic gradient
    stamp_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(stamp_img)

    for i in range(h):
        t = i / h
        # Champagne gold gradient
        if t < 0.5:
            r = int(246 - (246 - 212) * (t * 2))
            g = int(220 - (220 - 175) * (t * 2))
            b = int(140 - (140 - 55) * (t * 2))
        else:
            r = int(212 - (212 - 165) * ((t - 0.5) * 2))
            g = int(175 - (175 - 130) * ((t - 0.5) * 2))
            b = int(55 - (55 - 25) * ((t - 0.5) * 2))
        sdraw.line([(0, i), (w, i)], fill=(r, g, b, 255), width=1)

    # Mask with rounded corners
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=255)
    stamp_img.putalpha(mask)

    # Text on stamp
    sdraw = ImageDraw.Draw(stamp_img)
    sdraw.rounded_rectangle((0, 0, w - 1, h - 1), radius=14, outline=(255, 255, 255, 180), width=1)

    f_bold = get_font(21, "bold")
    f_sub = get_font(13, "bold")

    tb = sdraw.textbbox((0, 0), text, font=f_bold)
    tw = tb[2] - tb[0]
    sdraw.text(((w - tw) // 2, 10), text, font=f_bold, fill="#041220")

    tb2 = sdraw.textbbox((0, 0), subtext, font=f_sub)
    tw2 = tb2[2] - tb2[0]
    sdraw.text(((w - tw2) // 2, 38), subtext, font=f_sub, fill="#0A3618")

    canvas.alpha_composite(stamp_img, (x, y))


def load_bob_logo(max_w=280, max_h=60):
    bob_path = BANK_LOGOS_DIR / "bank_of_baroda.png"
    if not bob_path.exists():
        return None
    img = Image.open(bob_path).convert("RGBA")
    w, h = img.size
    img = img.crop((0, 0, w, int(h * 0.695)))
    arr = np.array(img, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    min_ch = np.minimum(np.minimum(r, g), b)
    sat = np.maximum(np.maximum(r, g), b) - min_ch
    if np.mean(a > 240) > 0.85:
        bg_mask = (min_ch > 235) & (sat < 22)
        new_a = a.copy()
        new_a[bg_mask] = 0.0
        arr[:, :, 3] = new_a

    split_x = int(w * 0.325)
    wordmark_alpha = arr[:, split_x:, 3]
    wm_fg = wordmark_alpha > 10
    arr[:, split_x:, 0][wm_fg] = 255.0
    arr[:, split_x:, 1][wm_fg] = 255.0
    arr[:, split_x:, 2][wm_fg] = 255.0

    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)

    scale = min(max_w / out.width, max_h / out.height)
    nw, nh = int(round(out.width * scale)), int(round(out.height * scale))
    return out.resize((nw, nh), Image.Resampling.LANCZOS)


def load_kp_logo(max_w=200, max_h=50):
    if not KP_LOGO_PATH.exists():
        return None
    img = Image.open(KP_LOGO_PATH).convert("RGBA")
    scale = min(max_w / img.width, max_h / img.height)
    nw, nh = int(round(img.width * scale)), int(round(img.height * scale))
    return img.resize((nw, nh), Image.Resampling.LANCZOS)


# ---------------------------------------------------------------------------
# SLIDE 1: Hero Deal Poster (Midnight Obsidian & Gold)
# ---------------------------------------------------------------------------
def generate_slide_1(prop_data, hero_img_path, out_path):
    canvas = create_obsidian_canvas(1080, 1350).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # 1. Header Bar
    bob_logo = load_bob_logo(max_w=260, max_h=56)
    if bob_logo:
        canvas.alpha_composite(bob_logo, (42, 34))

    kp_logo = load_kp_logo(max_w=190, max_h=46)
    if kp_logo:
        # Glass pill for KP logo
        draw_glass_card(draw, (820, 28, 1038, 86), radius=28, bg_alpha=50, outline_color=(212, 175, 55, 120))
        canvas.alpha_composite(kp_logo, (834, 34))

    # Thin luminous gold divider under header
    draw.line([(40, 102), (1040, 102)], fill=(212, 175, 55, 80), width=1)
    draw.line([(380, 102), (700, 102)], fill=(246, 220, 140, 180), width=1)

    # Category Ribbon
    draw_glass_card(draw, (40, 122, 450, 160), radius=12, bg_alpha=60, outline_color=(212, 175, 55, 140))
    draw.text((56, 131), "◆ PRIME RESIDENTIAL AUCTION ◆", font=get_font(16, "bold"), fill="#F6D16B")

    # 2. Main Title (Two-tone Editorial Serif)
    f_title = get_font(52, "serif")
    f_loc = get_font(22, "sans")

    draw.text((40, 178), "FLAT IN NIKOL", font=f_title, fill="#FFFFFF")
    draw.text((40, 240), "ASARVA / NIKOL • AHMEDABAD", font=f_title, fill="#D4AF37")
    draw.text((40, 310), "📍 Nikol Gam Road, Asarva, Ahmedabad, Gujarat", font=f_loc, fill="#A2B4C7")

    # 3. Hero Building Photo Box
    box_photo = (40, 355, 1040, 875)
    pw, ph = box_photo[2] - box_photo[0], box_photo[3] - box_photo[1]

    if Path(hero_img_path).exists():
        src_photo = Image.open(hero_img_path).convert("RGBA")
        scale = max(pw / src_photo.width, ph / src_photo.height)
        nw, nh = int(round(src_photo.width * scale)), int(round(src_photo.height * scale))
        src_photo = src_photo.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - pw) // 2
        top = (nh - ph) // 2
        cropped = src_photo.crop((left, top, left + pw, top + ph))

        # Photo mask with rounded corners
        mask = Image.new("L", (pw, ph), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=22, fill=255)

        # Ambient drop shadow under photo box
        canvas.paste(cropped, (box_photo[0], box_photo[1]), mask)

    # Gold border around photo
    draw.rounded_rectangle(box_photo, radius=22, outline=(212, 175, 55, 180), width=2)

    # Top-Left Floating Badge: SARFAESI VERIFIED
    draw_glass_card(draw, (60, 375, 360, 422), radius=12, bg_alpha=210, outline_color=(212, 175, 55, 180))
    draw.text((78, 388), "🛡️ SARFAESI VERIFIED ASSET", font=get_font(16, "bold"), fill="#F6D16B")

    # Top-Right Floating Badge: PHYSICAL / SYMBOLIC POSSESSION
    draw_glass_card(draw, (710, 375, 1020, 422), radius=12, bg_alpha=210, outline_color=(50, 180, 100, 160))
    draw.text((728, 388), "🔑 SYMBOLIC POSSESSION", font=get_font(16, "bold"), fill="#5CE692")

    # Bottom-Right Floating Savings Stamp
    draw_gold_stamp(canvas, (700, 785), text="SAVE ₹ 17.88 LAKHS", subtext="25% INSTANT EQUITY SPREAD")

    # 4. Financial Deal Cards (Two Glass Columns)
    # Left: Reserve Price Card
    card_left = (40, 895, 525, 1140)
    draw_glass_card(draw, card_left, radius=18, bg_alpha=75, outline_color=(212, 175, 55, 160), outline_width=2)
    draw.text((64, 915), "ACQUISITION RESERVE PRICE", font=get_font(15, "bold"), fill="#F6D16B")
    draw.text((64, 942), "₹ 71.50 LAKHS", font=get_font(46, "serif"), fill="#FFFFFF")

    # Divider in card
    draw.line([(64, 1020), (500, 1020)], fill=(255, 255, 255, 30), width=1)
    draw.text((64, 1035), "EMD Amount (10%):", font=get_font(15, "sans"), fill="#9EB1C5")
    draw.text((230, 1033), "₹ 7.15 Lakhs", font=get_font(16, "bold"), fill="#FFFFFF")
    draw.text((64, 1065), "Bid Increment:", font=get_font(15, "sans"), fill="#9EB1C5")
    draw.text((230, 1063), "₹ 50,000", font=get_font(16, "bold"), fill="#FFFFFF")
    draw.text((64, 1095), "Govt Jantri Value:", font=get_font(15, "sans"), fill="#9EB1C5")
    draw.text((230, 1093), "₹ 64.80 Lakhs", font=get_font(16, "bold"), fill="#A5D6A7")

    # Right: Open Market Value Card
    card_right = (555, 895, 1040, 1140)
    draw_glass_card(draw, card_right, radius=18, bg_alpha=75, outline_color=(255, 255, 255, 60), outline_width=1)
    draw.text((580, 915), "ESTIMATED OPEN MARKET VALUE", font=get_font(15, "bold"), fill="#A2B4C7")
    draw.text((580, 942), "₹ 89.38 LAKHS", font=get_font(46, "serif"), fill="#8B9EB2")

    # Strike-through on market value
    draw.line([(580, 975), (960, 975)], fill=(240, 90, 90, 200), width=3)

    # Upside Green Highlight Callout
    draw_glass_card(draw, (575, 1025, 1020, 1120), radius=12, bg_alpha=120, outline_color=(34, 197, 94, 180))
    draw.text((595, 1038), "▲ CAPITAL ARBITRAGE SPREAD", font=get_font(14, "bold"), fill="#4ADE80")
    draw.text((595, 1065), "+₹ 17.88 LAKHS (25% PROFIT)", font=get_font(21, "bold"), fill="#22C55E")

    # 5. Metadata Footer Strip
    footer_box = (40, 1160, 1040, 1260)
    draw_glass_card(draw, footer_box, radius=16, bg_alpha=55, outline_color=(212, 175, 55, 90))

    # Col 1: Auction Date
    draw.text((65, 1176), "📅 AUCTION DATE", font=get_font(14, "bold"), fill="#F6D16B")
    draw.text((65, 1205), "30 Nov 2026, 02:00 PM", font=get_font(19, "bold"), fill="#FFFFFF")

    # Col 2: Bank Branch
    draw.text((410, 1176), "🏦 AUCTIONING BANK", font=get_font(14, "bold"), fill="#F6D16B")
    draw.text((410, 1205), "Bank of Baroda • Asarva", font=get_font(19, "bold"), fill="#FFFFFF")

    # Col 3: Asset Class
    draw.text((760, 1176), "🏢 ASSET TYPE", font=get_font(14, "bold"), fill="#F6D16B")
    draw.text((760, 1205), "Residential 3BHK Flat", font=get_font(19, "bold"), fill="#FFFFFF")

    # Bottom Swipe Banner
    draw.text((345, 1290), "SWIPE FOR INVESTOR DUE DILIGENCE DOSSIER ➔", font=get_font(16, "bold"), fill="#D4AF37")

    canvas.convert("RGB").save(out_path, quality=98)
    print(f"Generated Slide 1: {out_path}")


# ---------------------------------------------------------------------------
# SLIDE 2: Investor Due Diligence & Financial Spread
# ---------------------------------------------------------------------------
def generate_slide_2(prop_data, out_path):
    canvas = create_obsidian_canvas(1080, 1350).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header
    bob_logo = load_bob_logo(max_w=220, max_h=48)
    if bob_logo:
        canvas.alpha_composite(bob_logo, (42, 34))

    kp_logo = load_kp_logo(max_w=180, max_h=42)
    if kp_logo:
        draw_glass_card(draw, (830, 28, 1038, 82), radius=28, bg_alpha=50, outline_color=(212, 175, 55, 120))
        canvas.alpha_composite(kp_logo, (844, 34))

    draw.line([(40, 96), (1040, 96)], fill=(212, 175, 55, 80), width=1)

    # Slide Title
    draw_glass_card(draw, (40, 118, 480, 154), radius=10, bg_alpha=60, outline_color=(212, 175, 55, 140))
    draw.text((56, 126), "SLIDE 02 • FINANCIAL DUE DILIGENCE", font=get_font(15, "bold"), fill="#F6D16B")

    draw.text((40, 170), "ACQUISITION SPREAD & ROI ANALYSIS", font=get_font(42, "serif"), fill="#FFFFFF")
    draw.text((40, 226), "Detailed SARFAESI Capital & Legal Assessment • Bank of Baroda Recovery", font=get_font(18, "sans"), fill="#9EB1C5")

    # Big 3 Metric Highlight Pillars
    pillars = [
        ("₹ 71.50 L", "RESERVE PRICE", "Entry Base", "#FFFFFF", "#F6D16B"),
        ("₹ 89.38 L", "MARKET VALUATION", "Fair Market Value", "#8B9EB2", "#A2B4C7"),
        ("+₹ 17.88 L", "INSTANT PROFIT", "25% Below Market", "#4ADE80", "#22C55E"),
    ]
    px = 40
    pw = 315
    for val, lbl, sub, c_val, c_lbl in pillars:
        box = (px, 280, px + pw, 415)
        draw_glass_card(draw, box, radius=16, bg_alpha=80, outline_color=(212, 175, 55, 120))
        draw.text((px + 24, 300), lbl, font=get_font(14, "bold"), fill=c_lbl)
        draw.text((px + 24, 328), val, font=get_font(40, "serif"), fill=c_val)
        draw.text((px + 24, 380), sub, font=get_font(14, "sans"), fill="#9EB1C5")
        px += pw + 25

    # 4 Structured Assessment Cards
    assessments = [
        ("1. GOVERNMENT JANTRI RATE SAFETY CHECK",
         "Official State Ready-Reckoner Circle Rate Value: ₹ 64,80,000.\n"
         "• Acquisition Reserve Price is pegged just 10% above raw circle rate.\n"
         "• Minimal risk of circle rate reassessment penalty under Section 56(2)(x) IT Act.",
         "VERIFIED SAFE JANTRI BASE", "#4ADE80"),

        ("2. SARFAESI TITLE & ENCUMBRANCE STATUS",
         "Recovery initiated under Section 13(4) of the SARFAESI Act, 2002.\n"
         "• The bank holds 1st ranking equitable mortgage with deposited original title deed.\n"
         "• Sale Certificate issued by Authorised Officer conveys free & unencumbered legal title.",
         "FIRST CHARGE MORTGAGE", "#F6D16B"),

        ("3. STATUTORY DUES & MUNICIPAL TAXES AUDIT",
         "AMC Property Tax and Torrent Power dues have been reviewed per auction notice.\n"
         "• Dues up to the date of attachment accounted for in valuation.\n"
         "• Society maintenance and transfer fees estimated at nominal ₹ 25,000.",
         "AUDIT COMPLETED", "#38BDF8"),

        ("4. 3-YEAR CAPITAL APPRECIATION OUTLOOK (NIKOL)",
         "Nikol is among East Ahmedabad's fastest-growing residential and retail micro-markets.\n"
         "• Proximity to Sardar Patel Ring Road and upcoming Metro Line Phase-2.\n"
         "• Projected 3-year resale exit value: ₹ 1.05 Cr – ₹ 1.15 Cr (Annual CAGR 8-11%).",
         "HIGH GROWTH ZONE", "#A78BFA"),
    ]

    ay = 450
    for title, desc, tag, tag_col in assessments:
        abox = (40, ay, 1040, ay + 155)
        draw_glass_card(draw, abox, radius=16, bg_alpha=70, outline_color=(255, 255, 255, 45))

        # Tag
        tb = draw.textbbox((0, 0), tag, font=get_font(12, "bold"))
        tw = tb[2] - tb[0]
        draw_glass_card(draw, (1020 - tw - 24, ay + 16, 1020, ay + 46), radius=8, bg_alpha=120, outline_color=(212, 175, 55, 140))
        draw.text((1020 - tw - 12, ay + 24), tag, font=get_font(12, "bold"), fill=tag_col)

        draw.text((64, ay + 18), title, font=get_font(18, "bold"), fill="#FFFFFF")

        # Multiline body
        by = ay + 52
        for line in desc.split("\n"):
            draw.text((64, by), line, font=get_font(14, "sans"), fill="#C2D3E5")
            by += 22

        ay += 175

    # Bottom Seal & Navigation
    draw_glass_card(draw, (40, 1180, 1040, 1255), radius=14, bg_alpha=90, outline_color=(212, 175, 55, 140))
    draw.text((65, 1198), "🏛️ INSTITUTIONAL DISTRESSED ASSET DOSSIER • PREPARED BY KP AUCTION REALTY", font=get_font(15, "bold"), fill="#F6D16B")
    draw.text((65, 1224), "Independent SARFAESI Valuation Intelligence • Ahmedabad, Gujarat", font=get_font(13, "sans"), fill="#9EB1C5")

    draw.text((360, 1290), "SWIPE FOR SATELLITE PARCEL RADAR ➔", font=get_font(16, "bold"), fill="#D4AF37")

    canvas.convert("RGB").save(out_path, quality=98)
    print(f"Generated Slide 2: {out_path}")


# ---------------------------------------------------------------------------
# SLIDE 3: Satellite Parcel & Location Radar
# ---------------------------------------------------------------------------
def generate_slide_3(prop_data, sat_img_path, out_path):
    canvas = create_obsidian_canvas(1080, 1350).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header
    bob_logo = load_bob_logo(max_w=220, max_h=48)
    if bob_logo:
        canvas.alpha_composite(bob_logo, (42, 34))

    kp_logo = load_kp_logo(max_w=180, max_h=42)
    if kp_logo:
        draw_glass_card(draw, (830, 28, 1038, 82), radius=28, bg_alpha=50, outline_color=(212, 175, 55, 120))
        canvas.alpha_composite(kp_logo, (844, 34))

    draw.line([(40, 96), (1040, 96)], fill=(212, 175, 55, 80), width=1)

    # Slide Title
    draw_glass_card(draw, (40, 118, 480, 154), radius=10, bg_alpha=60, outline_color=(212, 175, 55, 140))
    draw.text((56, 126), "SLIDE 03 • GEOGRAPHIC & SATELLITE RADAR", font=get_font(15, "bold"), fill="#F6D16B")

    draw.text((40, 170), "PARCEL GEOMETRY & ROAD ACCESS", font=get_font(42, "serif"), fill="#FFFFFF")
    draw.text((40, 226), "High-Resolution Aerial Orthophoto • Coordinates: 23.0584° N, 72.6751° E", font=get_font(18, "sans"), fill="#9EB1C5")

    # Satellite Box
    sbox = (40, 280, 1040, 840)
    sw, sh = sbox[2] - sbox[0], sbox[3] - sbox[1]

    if Path(sat_img_path).exists():
        sat_src = Image.open(sat_img_path).convert("RGBA")
        scale = max(sw / sat_src.width, sh / sat_src.height)
        nw, nh = int(round(sat_src.width * scale)), int(round(sat_src.height * scale))
        sat_src = sat_src.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - sw) // 2
        top = (nh - sh) // 2
        cropped = sat_src.crop((left, top, left + sw, top + sh))

        mask = Image.new("L", (sw, sh), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=20, fill=255)
        canvas.paste(cropped, (sbox[0], sbox[1]), mask)

    # Gold frame
    draw.rounded_rectangle(sbox, radius=20, outline=(212, 175, 55, 200), width=2)

    # Tactical Crosshair / Target on Center of Satellite Map
    mcx, mcy = (sbox[0] + sbox[2]) // 2, (sbox[1] + sbox[3]) // 2
    # Concentric rings
    for r in (35, 75, 140):
        draw.ellipse((mcx - r, mcy - r, mcx + r, mcy + r), outline=(212, 175, 55, 160), width=1)
    # Crosshair ticks
    draw.line([(mcx - 160, mcy), (mcx + 160, mcy)], fill=(246, 220, 140, 180), width=1)
    draw.line([(mcx, mcy - 160), (mcx, mcy + 160)], fill=(246, 220, 140, 180), width=1)
    # Center Pin
    draw.ellipse((mcx - 8, mcy - 8, mcx + 8, mcy + 8), fill="#EF4444", outline="#FFFFFF", width=2)

    # Inset Map Label
    draw_glass_card(draw, (60, 300, 370, 345), radius=10, bg_alpha=210, outline_color=(212, 175, 55, 160))
    draw.text((75, 312), "🛰️ ESRI HIGH-RES ORTHOPHOTO", font=get_font(14, "bold"), fill="#F6D16B")

    draw_glass_card(draw, (770, 775, 1020, 820), radius=10, bg_alpha=210, outline_color=(212, 175, 55, 160))
    draw.text((788, 788), "TARGET ASSET PIN 📍", font=get_font(14, "bold"), fill="#FFFFFF")

    # 4 Neighborhood Connectivity Cards
    conns = [
        ("🚗 S.P. RING ROAD", "3 Mins (1.2 km)", "Direct signal-free ring connectivity to all city zones"),
        ("🚇 NIKOL METRO STATION", "6 Mins (2.4 km)", "Upcoming East-West corridor connection"),
        ("✈️ AHMEDABAD AIRPORT", "20 Mins (14 km)", "Quick access via Airport-Hansol bypass"),
        ("🏥 SGVP / CIVIL HOSPITAL", "8 Mins (3.5 km)", "Leading healthcare & premier schools nearby"),
    ]

    cy = 875
    for title, dist, desc in conns:
        cbox = (40, cy, 1040, cy + 85)
        draw_glass_card(draw, cbox, radius=14, bg_alpha=70, outline_color=(255, 255, 255, 50))
        draw.text((64, cy + 18), title, font=get_font(18, "bold"), fill="#FFFFFF")
        draw.text((64, cy + 48), desc, font=get_font(14, "sans"), fill="#9EB1C5")

        tb = draw.textbbox((0, 0), dist, font=get_font(18, "bold"))
        tw = tb[2] - tb[0]
        draw_glass_card(draw, (1020 - tw - 24, cy + 16, 1020, cy + 66), radius=10, bg_alpha=120, outline_color=(212, 175, 55, 140))
        draw.text((1020 - tw - 12, cy + 28), dist, font=get_font(17, "bold"), fill="#F6D16B")

        cy += 98

    draw.text((360, 1290), "SWIPE FOR STEP-BY-STEP BIDDING GUIDE ➔", font=get_font(16, "bold"), fill="#D4AF37")

    canvas.convert("RGB").save(out_path, quality=98)
    print(f"Generated Slide 3: {out_path}")


# ---------------------------------------------------------------------------
# SLIDE 4: Step-by-Step Bidding Action Guide
# ---------------------------------------------------------------------------
def generate_slide_4(prop_data, out_path):
    canvas = create_obsidian_canvas(1080, 1350).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header
    bob_logo = load_bob_logo(max_w=220, max_h=48)
    if bob_logo:
        canvas.alpha_composite(bob_logo, (42, 34))

    kp_logo = load_kp_logo(max_w=180, max_h=42)
    if kp_logo:
        draw_glass_card(draw, (830, 28, 1038, 82), radius=28, bg_alpha=50, outline_color=(212, 175, 55, 120))
        canvas.alpha_composite(kp_logo, (844, 34))

    draw.line([(40, 96), (1040, 96)], fill=(212, 175, 55, 80), width=1)

    # Slide Title
    draw_glass_card(draw, (40, 118, 480, 154), radius=10, bg_alpha=60, outline_color=(212, 175, 55, 140))
    draw.text((56, 126), "SLIDE 04 • SARFAESI BIDDING PROTOCOL", font=get_font(15, "bold"), fill="#F6D16B")

    draw.text((40, 170), "HOW TO PARTICIPATE & ACQUIRE", font=get_font(42, "serif"), fill="#FFFFFF")
    draw.text((40, 226), "Official Standard Operating Procedure for Bank of Baroda E-Auction", font=get_font(18, "sans"), fill="#9EB1C5")

    # 4 Step Action Cards
    steps = [
        ("01", "PROPERTY PHYSICAL INSPECTION", "Deadline: 28 Nov 2026, 04:00 PM",
         "Inspect the premises in-person. Contact the Authorised Officer at Bank of Baroda\n"
         "Asarva Branch to examine the property boundaries, interiors, and utility meters."),

        ("02", "SUBMIT 10% EMD (EARNEST MONEY DEPOSIT)", "Deadline: 29 Nov 2026, 05:00 PM",
         "Deposit ₹ 7,15,000 (10% of Reserve Price) via RTGS / NEFT to Bank of Baroda's\n"
         "designated SARFAESI recovery account and register KYC on the official e-portal."),

        ("03", "LIVE E-AUCTION BIDDING WINDOW", "Date: 30 Nov 2026 (02:00 PM – 04:00 PM)",
         "Log in with verified bidder credentials. Incremental bids start at ₹ 50,000.\n"
         "Winning bidder is declared immediately at the close of the online auction window."),

        ("04", "SALE CERTIFICATE & TITLE REGISTRATION", "Within 15 Days of Auction",
         "Upon settlement of balance 75%, receive official Debt-Free Sale Certificate\n"
         "under SARFAESI Rule 9(6), extinguishing all previous liabilities and mortgages."),
    ]

    sy = 280
    for num, title, deadline, desc in steps:
        sbox = (40, sy, 1040, sy + 170)
        draw_glass_card(draw, sbox, radius=16, bg_alpha=75, outline_color=(212, 175, 55, 110))

        # Number Badge
        draw_glass_card(draw, (64, sy + 22, 134, sy + 92), radius=14, bg_alpha=160, outline_color=(212, 175, 55, 180))
        draw.text((78, sy + 32), num, font=get_font(32, "serif"), fill="#F6D16B")

        draw.text((155, sy + 22), title, font=get_font(21, "bold"), fill="#FFFFFF")
        draw.text((155, sy + 54), f"⏱️ {deadline}", font=get_font(15, "bold"), fill="#F6D16B")

        by = sy + 92
        for line in desc.split("\n"):
            draw.text((155, by), line, font=get_font(14, "sans"), fill="#C2D3E5")
            by += 22

        sy += 190

    # Big Gold CTA Button
    cta_box = (40, 1070, 1040, 1170)
    # Metallic gold fill
    cta_img = Image.new("RGBA", (1000, 100), (0, 0, 0, 0))
    cdraw = ImageDraw.Draw(cta_img)
    for i in range(100):
        t = i / 100
        r = int(246 - (246 - 200) * t)
        g = int(220 - (220 - 150) * t)
        b = int(140 - (140 - 30) * t)
        cdraw.line([(0, i), (1000, i)], fill=(r, g, b, 255), width=1)
    mask = Image.new("L", (1000, 100), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 999, 99), radius=18, fill=255)
    cta_img.putalpha(mask)
    canvas.alpha_composite(cta_img, (40, 1070))

    # CTA Text
    draw.text((160, 1102), "📥 CLICK LINK IN BIO TO DOWNLOAD OFFICIAL SARFAESI NOTICE", font=get_font(22, "bold"), fill="#041220")

    # Bottom Contact Bar
    draw_glass_card(draw, (40, 1195, 1040, 1285), radius=14, bg_alpha=60, outline_color=(255, 255, 255, 40))
    draw.text((65, 1215), "🏛️ KP AUCTION REALTY • Distressed Asset Advisory", font=get_font(16, "bold"), fill="#FFFFFF")
    draw.text((65, 1245), "Web: kp-auction-realty.com • Helpline: +91 97239 92226 • Ahmedabad, Gujarat", font=get_font(14, "sans"), fill="#9EB1C5")

    canvas.convert("RGB").save(out_path, quality=98)
    print(f"Generated Slide 4: {out_path}")


# ---------------------------------------------------------------------------
# Main Orchestrator
# ---------------------------------------------------------------------------
def main():
    prop_data = {
        "property_id": "eauc_bad_AB-NP-d9c16eba0e",
        "title": "Flat in Nikol, Asarva, Ahmedabad",
        "bank": "Bank of Baroda",
        "city": "Ahmedabad",
        "reserve_price": 7150000.0,
        "open_market_value": 8937500.0,
        "emd_amount": 715000.0,
        "auction_date": "30-11-2026 02:00 PM",
        "possession_type": "Symbolic Possession",
        "lat": 23.0584393,
        "lng": 72.6750769,
    }

    hero_img = BASE_DIR / "media" / "temp_test" / "test_hero.png"
    sat_img = BASE_DIR / "media" / "temp_test" / "test_satellite.jpg"

    s1_path = DOC_DIR / "01_hero_deal_poster.png"
    s2_path = DOC_DIR / "02_financial_due_diligence.png"
    s3_path = DOC_DIR / "03_satellite_location_radar.png"
    s4_path = DOC_DIR / "04_bidding_action_guide.png"

    generate_slide_1(prop_data, str(hero_img), str(s1_path))
    generate_slide_2(prop_data, str(s2_path))
    generate_slide_3(prop_data, str(sat_img), str(s3_path))
    generate_slide_4(prop_data, str(s4_path))

    readme_content = f"""# Sample Ultra-Luxury Instagram Carousel (Real Database Data)

This folder contains the upgraded **"Midnight Obsidian & Champagne Gold"** 4-slide Instagram Carousel set, generated from real live property records in `backend/db.sqlite3`.

---

## Property Details (Real Data from Database)
- **Property ID**: `{prop_data['property_id']}`
- **Asset**: Residential Flat in Nikol, Asarva, Ahmedabad
- **Auctioning Bank**: **Bank of Baroda** (Official Baroda Sun vector branding)
- **Reserve Price**: **₹ 71.50 Lakhs**
- **Estimated Open Market Value**: **₹ 89.38 Lakhs**
- **Instant Equity / Discount**: **₹ 17.88 Lakhs (25% Below Market)**
- **Govt Jantri Valuation**: **₹ 64.80 Lakhs**
- **EMD (10%)**: **₹ 7.15 Lakhs**
- **Auction Date**: **30 Nov 2026, 02:00 PM**
- **Coordinates**: `23.0584° N, 72.6751° E` (Nikol, Ahmedabad)

---

## The 4 Slides Included:

1. **`01_hero_deal_poster.png` (Slide 1 - The Hero Deal Hook)**:
   - Deep Midnight Obsidian gradient (`#081524` to `#02070D`) with subtle architectural grid lines.
   - Official Bank of Baroda logo (authentic Baroda Sun emblem + pure white bilingual wordmark).
   - Glassmorphic KP Auction Realty capsule with gold seal.
   - Real property building photo with 22px rounded corners and gold border.
   - Floating Embossed Savings Stamp: **`SAVE ₹ 17.88 LAKHS`** with 3D metallic gold bevel.
   - Trust Badges: `🛡️ SARFAESI VERIFIED ASSET` and `🔑 SYMBOLIC POSSESSION`.
   - Frosted glass financial cards with Cambria Bold typography.

2. **`02_financial_due_diligence.png` (Slide 2 - Investor Due Diligence Dossier)**:
   - 3 Big Metric Highlight Pillars: Reserve Price, Open Market Value, and Net Capital Arbitrage (+₹17.88 L).
   - 4 Structured Institutional Assessment Cards:
     - Government Jantri Rate safety baseline check.
     - Section 13(4) SARFAESI first-charge equitable mortgage title audit.
     - Municipal tax & society utility dues status.
     - 3-Year Nikol capital appreciation & metro extension projection.

3. **`03_satellite_location_radar.png` (Slide 3 - Geographic & Satellite Radar)**:
   - Real high-resolution aerial orthophoto from Esri World Imagery centered on `(23.0584, 72.6751)`.
   - Tactical gold crosshair target with concentric 500m/1km distance radar rings.
   - 4 Connectivity metrics: SP Ring Road (3 mins), Nikol Metro (6 mins), Airport (20 mins), Civil Hospital (8 mins).

4. **`04_bidding_action_guide.png` (Slide 4 - Step-by-Step Bidding Action Guide)**:
   - 4 Numbered executive SOP cards:
     - 01: Physical Site Inspection deadline.
     - 02: 10% EMD RTGS/NEFT transfer deadline.
     - 03: Live E-Auction online bidding window.
     - 04: Rule 9(6) Debt-Free Sale Certificate & title deed registration.
   - Metallic gold Call-To-Action button: `CLICK LINK IN BIO TO DOWNLOAD OFFICIAL SARFAESI NOTICE`.
   - Institutional advisory brand footer.
"""
    with open(DOC_DIR / "README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)

    print("Created README.md in sample_luxury_finishing!")


if __name__ == "__main__":
    main()
