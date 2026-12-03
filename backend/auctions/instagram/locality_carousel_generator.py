import math
import os
import re
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import requests

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parents[2]
BANK_LOGOS_DIR = BASE_DIR / "bank_logos"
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
    if not Path(path).exists():
        return ImageFont.load_default()
    return ImageFont.truetype(path, max(8, int(round(size))))


def hex_to_rgb(hex_code):
    h = hex_code.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def create_obsidian_canvas(w=1080, h=1350):
    """Creates a deep midnight obsidian canvas with gold gradient and architectural grid."""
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

    yy, xx = np.mgrid[0:h, 0:w]
    cx, cy = w / 2, 0
    dist = np.sqrt(((xx - cx) / (w * 0.75)) ** 2 + ((yy - cy) / (h * 0.45)) ** 2)
    radial_boost = np.clip(1.0 - dist, 0.0, 1.0) * 22.0
    grid[:, :, 0] = np.clip(grid[:, :, 0] + radial_boost * 0.4, 0, 255)
    grid[:, :, 1] = np.clip(grid[:, :, 1] + radial_boost * 0.7, 0, 255)
    grid[:, :, 2] = np.clip(grid[:, :, 2] + radial_boost * 1.0, 0, 255)

    base = Image.fromarray(np.clip(grid, 0, 255).astype(np.uint8), "RGB")
    draw = ImageDraw.Draw(base, "RGBA")

    for gx in range(60, w, 120):
        draw.line([(gx, 0), (gx, h)], fill=(212, 175, 55, 10), width=1)
    for gy in range(80, h, 140):
        draw.line([(0, gy), (w, gy)], fill=(212, 175, 55, 8), width=1)

    return base


def draw_glass_card(draw, box, radius=18, bg_alpha=35, outline_color=(212, 175, 55, 90), outline_width=1):
    x1, y1, x2, y2 = box
    draw.rounded_rectangle(box, radius=radius, fill=(12, 28, 48, bg_alpha), outline=outline_color, width=outline_width)
    draw.line([(x1 + radius, y1 + 1), (x2 - radius, y1 + 1)], fill=(255, 255, 255, 45), width=1)


def draw_gold_stamp(canvas, xy, text="SAVE ₹ 15 LAKHS", subtext="25% BELOW MARKET"):
    x, y = xy
    w, h = 330, 68
    stamp_img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(stamp_img)

    for i in range(h):
        t = i / h
        if t < 0.5:
            r = int(246 - (246 - 212) * (t * 2))
            g = int(220 - (220 - 175) * (t * 2))
            b = int(140 - (140 - 55) * (t * 2))
        else:
            r = int(212 - (212 - 165) * ((t - 0.5) * 2))
            g = int(175 - (175 - 130) * ((t - 0.5) * 2))
            b = int(55 - (55 - 25) * ((t - 0.5) * 2))
        sdraw.line([(0, i), (w, i)], fill=(r, g, b, 255), width=1)

    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=14, fill=255)
    stamp_img.putalpha(mask)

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


def load_bank_logo(bank_name, max_w=240, max_h=52):
    b_lower = str(bank_name or "").lower()
    fn = None
    if "baroda" in b_lower:
        fn = "bank_of_baroda.png"
    elif "state bank" in b_lower or "sbi" in b_lower:
        fn = "sbi.png"
    elif "hdfc" in b_lower:
        fn = "hdfc.png"
    elif "icici" in b_lower:
        fn = "icici.png"
    elif "punjab" in b_lower or "pnb" in b_lower:
        fn = "pnb.png"
    elif "axis" in b_lower:
        fn = "axis.png"
    elif "canara" in b_lower:
        fn = "canara.png"
    elif "union" in b_lower:
        fn = "union_bank.png"

    if fn and (BANK_LOGOS_DIR / fn).exists():
        try:
            img = Image.open(BANK_LOGOS_DIR / fn).convert("RGBA")
            scale = min(max_w / img.width, max_h / img.height)
            nw, nh = int(round(img.width * scale)), int(round(img.height * scale))
            return img.resize((nw, nh), Image.Resampling.LANCZOS)
        except Exception:
            pass
    return None


def load_kp_logo(max_w=190, max_h=46):
    if not KP_LOGO_PATH.exists():
        return None
    try:
        img = Image.open(KP_LOGO_PATH).convert("RGBA")
        scale = min(max_w / img.width, max_h / img.height)
        nw, nh = int(round(img.width * scale)), int(round(img.height * scale))
        return img.resize((nw, nh), Image.Resampling.LANCZOS)
    except Exception:
        return None


def format_inr(val):
    if not val:
        return "₹ 0"
    v = float(val)
    if v >= 10000000:
        cr = v / 10000000.0
        return f"₹ {cr:.2f} Crore" if cr % 1 != 0 else f"₹ {int(cr)} Crore"
    elif v >= 100000:
        lakhs = v / 100000.0
        return f"₹ {lakhs:.2f} Lakhs" if lakhs % 1 != 0 else f"₹ {int(lakhs)} Lakhs"
    return f"₹ {v:,.0f}"


# ---------------------------------------------------------------------------
# SLIDE 1: Executive Locality "List View" Cover Poster
# ---------------------------------------------------------------------------
def generate_list_view_cover_slide(locality_name, properties, out_path, theme_title=None, theme_tag=None, theme_badge=None, subtitle=None):
    canvas = create_obsidian_canvas(1080, 1350).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header Bar
    kp_logo = load_kp_logo(max_w=200, max_h=46)
    if kp_logo:
        draw_glass_card(draw, (40, 28, 260, 86), radius=28, bg_alpha=50, outline_color=(212, 175, 55, 120))
        canvas.alpha_composite(kp_logo, (52, 34))

    # Top Tag
    draw_glass_card(draw, (640, 32, 1040, 82), radius=14, bg_alpha=60, outline_color=(212, 175, 55, 140))
    tag_str = theme_tag or f"📍 {locality_name.upper()} • AHMEDABAD"
    draw.text((656, 46), tag_str, font=get_font(15, "bold"), fill="#F6D16B")

    # Luminous divider
    draw.line([(40, 102), (1040, 102)], fill=(212, 175, 55, 80), width=1)
    draw.line([(380, 102), (700, 102)], fill=(246, 220, 140, 180), width=1)

    # Category Banner
    badge_str = theme_badge or "◆ CURATED INVESTOR RECOVERY BASKET ◆"
    draw_glass_card(draw, (40, 122, 540, 160), radius=12, bg_alpha=60, outline_color=(212, 175, 55, 140))
    draw.text((56, 132), badge_str, font=get_font(15, "bold"), fill="#F6D16B")

    # Title
    f_title = get_font(46 if len(theme_title or "") > 26 else 50, "serif")
    f_sub = get_font(21, "sans")
    loc_clean = locality_name.strip().title()

    main_title = theme_title or f"TOP {len(properties)} BANK AUCTIONS IN {loc_clean.upper()}"
    main_sub = subtitle or "SARFAESI Foreclosure Assets • 20% to 40% Below Market"

    draw.text((40, 176), main_title, font=f_title, fill="#FFFFFF")
    draw.text((40, 240), main_sub, font=f_sub, fill="#D4AF37")
    draw.text((40, 274), "Direct public tender notice & clear title verification dossiers.", font=get_font(16, "sans"), fill="#9EB1C5")

    # 4 Property List Rows
    start_y = 320
    row_h = 195
    row_gap = 18

    for idx, p in enumerate(properties[:4]):
        ry = start_y + idx * (row_h + row_gap)
        box = (40, ry, 1040, ry + row_h)
        draw_glass_card(draw, box, radius=18, bg_alpha=65, outline_color=(212, 175, 55, 140), outline_width=2)

        # Number Badge (e.g. 01, 02)
        draw_glass_card(draw, (56, ry + 16, 115, ry + 75), radius=14, bg_alpha=200, outline_color=(212, 175, 55, 200))
        draw.text((70, ry + 28), f"0{idx+1}", font=get_font(26, "bold"), fill="#F6D16B")

        # Bank info & asset title
        b_name = p.get("bank", "Nationalized Bank")
        clean_b = b_name.split("/")[0].strip().replace("Limited", "").strip()[:24]
        draw.text((130, ry + 20), f"🏛️ {clean_b.upper()}", font=get_font(14, "bold"), fill="#F6D16B")

        title = p.get("title", f"Property #{p.get('property_id')}")
        # Clean title for display
        clean_t = re.sub(r"\s+", " ", title).strip()[:48]
        draw.text((130, ry + 46), clean_t, font=get_font(23, "bold"), fill="#FFFFFF")

        # Location & possession
        pos_type = p.get("possession_type", "Symbolic")
        is_phys = "physical" in pos_type.lower()
        pos_badge = "🔑 Physical Keys Ready" if is_phys else "⚖️ Symbolic Possession"
        pos_color = "#5CE692" if is_phys else "#D4AF37"
        loc_str = p.get("locality", locality_name) or locality_name
        draw.text((130, ry + 82), f"📍 {loc_str} • {pos_badge}", font=get_font(16, "sans"), fill=pos_color)

        # Bottom metric bar inside card
        draw.line([(56, ry + 122), (1024, ry + 122)], fill=(255, 255, 255, 25), width=1)

        res_price = float(p.get("reserve_price") or 0)
        mkt_val = float(p.get("open_market_value") or (res_price * 1.32))
        save_val = max(0, mkt_val - res_price)
        pct = int(round((save_val / mkt_val) * 100)) if mkt_val > 0 else 25

        draw.text((60, ry + 138), "RESERVE PRICE:", font=get_font(13, "bold"), fill="#9EB1C5")
        draw.text((175, ry + 134), format_inr(res_price), font=get_font(22, "bold"), fill="#FFFFFF")

        # Savings badge on right
        draw_glass_card(draw, (700, ry + 130, 1024, ry + 178), radius=12, bg_alpha=180, outline_color=(212, 175, 55, 180))
        draw.text((716, ry + 142), f"SAVE {format_inr(save_val)} ({pct}% OFF)", font=get_font(15, "bold"), fill="#F6D16B")

    # Bottom Swipe CTA Ribbon
    draw_glass_card(draw, (40, 1195, 1040, 1295), radius=18, bg_alpha=90, outline_color=(212, 175, 55, 180), outline_width=2)
    draw.text((95, 1230), "👉 SWIPE LEFT TO INSPECT PHOTOS & AUCTION DATES FOR EACH PROPERTY", font=get_font(20, "bold"), fill="#F6D16B")
    draw.text((95, 1262), "Live SARFAESI Tender Notices • CERSAI Legal Audit • KP Auction Realty", font=get_font(14, "sans"), fill="#9EB1C5")

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=98)
    return out_path


# ---------------------------------------------------------------------------
# SLIDES 2 to 5: Individual Property Spotlight Slide
# ---------------------------------------------------------------------------
def generate_property_spotlight_slide(prop, idx, total, hero_img_path, out_path):
    canvas = create_obsidian_canvas(1080, 1350).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # 1. Header Bar with Bank Logo + KP Logo
    b_logo = load_bank_logo(prop.get("bank", ""), max_w=240, max_h=52)
    if b_logo:
        canvas.alpha_composite(b_logo, (42, 34))
    else:
        # Fallback Bank Badge
        draw_glass_card(draw, (40, 30, 340, 84), radius=14, bg_alpha=120, outline_color=(212, 175, 55, 150))
        b_clean = prop.get("bank", "Bank Auction").split("/")[0][:22]
        draw.text((54, 45), f"🏛️ {b_clean.upper()}", font=get_font(16, "bold"), fill="#FFFFFF")

    # Pagination Pill (e.g. Property 1 of 4)
    draw_glass_card(draw, (740, 28, 1038, 86), radius=28, bg_alpha=60, outline_color=(212, 175, 55, 140))
    draw.text((762, 45), f"PROPERTY {idx} OF {total}", font=get_font(16, "bold"), fill="#F6D16B")

    # Luminous divider
    draw.line([(40, 102), (1040, 102)], fill=(212, 175, 55, 80), width=1)
    draw.line([(380, 102), (700, 102)], fill=(246, 220, 140, 180), width=1)

    # 2. Main Title & Locality
    f_title = get_font(42, "serif")
    f_loc = get_font(19, "sans")

    title = prop.get("title", f"Property #{prop.get('property_id')}")
    clean_title = re.sub(r"\s+", " ", title).strip()[:52]

    draw.text((40, 125), clean_title.upper(), font=f_title, fill="#FFFFFF")
    loc_full = prop.get("location_str") or prop.get("locality") or "Ahmedabad, Gujarat"
    draw.text((40, 185), f"📍 {loc_full[:68]}", font=f_loc, fill="#D4AF37")

    # 3. Hero Building Photo Box
    box_photo = (40, 230, 1040, 830)
    pw, ph = box_photo[2] - box_photo[0], box_photo[3] - box_photo[1]

    if hero_img_path and Path(hero_img_path).exists():
        src_photo = Image.open(hero_img_path).convert("RGBA")
        scale = max(pw / src_photo.width, ph / src_photo.height)
        nw, nh = int(round(src_photo.width * scale)), int(round(src_photo.height * scale))
        src_photo = src_photo.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - pw) // 2
        top = (nh - ph) // 2
        cropped = src_photo.crop((left, top, left + pw, top + ph))

        mask = Image.new("L", (pw, ph), 0)
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=22, fill=255)
        canvas.paste(cropped, (box_photo[0], box_photo[1]), mask)

    draw.rounded_rectangle(box_photo, radius=22, outline=(212, 175, 55, 180), width=2)

    # Floating Badges over Photo
    # Top-Left: SARFAESI VERIFIED
    draw_glass_card(draw, (60, 250, 360, 298), radius=12, bg_alpha=220, outline_color=(212, 175, 55, 180))
    draw.text((78, 264), "🛡️ SARFAESI VERIFIED", font=get_font(15, "bold"), fill="#F6D16B")

    # Top-Right: Possession Type
    is_phys = "physical" in str(prop.get("possession_type", "")).lower()
    p_text = "🔑 PHYSICAL POSSESSION" if is_phys else "⚖️ SYMBOLIC POSSESSION"
    p_color = "#5CE692" if is_phys else "#F6D16B"
    draw_glass_card(draw, (680, 250, 1020, 298), radius=12, bg_alpha=220, outline_color=(50, 180, 100, 160) if is_phys else (212, 175, 55, 160))
    draw.text((700, 264), p_text, font=get_font(15, "bold"), fill=p_color)

    # Bottom-Right Floating Savings Stamp
    res_val = float(prop.get("reserve_price") or 0)
    mkt_val = float(prop.get("open_market_value") or (res_val * 1.30))
    save_val = max(0, mkt_val - res_val)
    pct = int(round((save_val / mkt_val) * 100)) if mkt_val > 0 else 25

    draw_gold_stamp(canvas, (685, 740), text=f"SAVE {format_inr(save_val)}", subtext=f"{pct}% INSTANT EQUITY SPREAD")

    # 4. Financial Deal Cards (3 Columns)
    # Card 1: Reserve Price
    draw_glass_card(draw, (40, 850, 360, 1070), radius=18, bg_alpha=75, outline_color=(212, 175, 55, 160), outline_width=2)
    draw.text((64, 870), "RESERVE PRICE", font=get_font(14, "bold"), fill="#F6D16B")
    draw.text((64, 905), format_inr(res_val), font=get_font(28, "serif"), fill="#FFFFFF")
    draw.text((64, 980), "Auction Starting Bid", font=get_font(14, "sans"), fill="#9EB1C5")
    draw.text((64, 1015), f"Market: {format_inr(mkt_val)}", font=get_font(15, "bold"), fill="#D4AF37")

    # Card 2: 10% EMD Required
    emd_val = float(prop.get("emd_amount") or (res_val * 0.10))
    draw_glass_card(draw, (380, 850, 700, 1070), radius=18, bg_alpha=75, outline_color=(212, 175, 55, 160), outline_width=2)
    draw.text((404, 870), "10% EMD REQUIRED", font=get_font(14, "bold"), fill="#F6D16B")
    draw.text((404, 905), format_inr(emd_val), font=get_font(28, "serif"), fill="#FFFFFF")
    draw.text((404, 980), "Statutory Security", font=get_font(14, "sans"), fill="#9EB1C5")
    draw.text((404, 1015), "100% Refundable", font=get_font(15, "bold"), fill="#5CE692")

    # Card 3: Live Auction Date
    adate = prop.get("auction_date") or "Scheduled"
    clean_d = str(adate)[:11].strip()
    draw_glass_card(draw, (720, 850, 1040, 1070), radius=18, bg_alpha=75, outline_color=(212, 175, 55, 160), outline_width=2)
    draw.text((744, 870), "AUCTION DATE", font=get_font(14, "bold"), fill="#F6D16B")
    draw.text((744, 905), clean_d, font=get_font(24, "bold"), fill="#FFFFFF")
    draw.text((744, 980), "Portal: E-Auction", font=get_font(14, "sans"), fill="#9EB1C5")
    draw.text((744, 1015), "Online Bidding", font=get_font(15, "bold"), fill="#F6D16B")

    # 5. Bottom Swipe Ribbon
    draw_glass_card(draw, (40, 1095, 1040, 1180), radius=16, bg_alpha=90, outline_color=(212, 175, 55, 140))
    next_hint = "SWIPE FOR NEXT DEAL ➡️" if idx < total else "SWIPE FOR BIDDING GUIDE & TENDER KIT ➡️"
    draw.text((80, 1125), next_hint, font=get_font(19, "bold"), fill="#F6D16B")

    # Footer Brand Info
    draw.text((40, 1220), "🏛️ KP AUCTION REALTY • Verified SARFAESI Deal Dossier", font=get_font(16, "bold"), fill="#FFFFFF")
    draw.text((40, 1250), "Web: kp-auction-realty.vercel.app • Direct Link in Bio to Bid & Download Notice PDF", font=get_font(14, "sans"), fill="#9EB1C5")

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=98)
    return out_path


# ---------------------------------------------------------------------------
# SLIDE 6: Summary & Bidding Action Guide (Closing Slide)
# ---------------------------------------------------------------------------
def generate_summary_cta_slide(locality_name, properties, out_path):
    canvas = create_obsidian_canvas(1080, 1350).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header
    kp_logo = load_kp_logo(max_w=200, max_h=46)
    if kp_logo:
        draw_glass_card(draw, (40, 28, 260, 86), radius=28, bg_alpha=50, outline_color=(212, 175, 55, 120))
        canvas.alpha_composite(kp_logo, (52, 34))

    draw_glass_card(draw, (700, 32, 1040, 82), radius=14, bg_alpha=60, outline_color=(212, 175, 55, 140))
    draw.text((740, 46), "FINAL STEP • BIDDING GUIDE", font=get_font(15, "bold"), fill="#F6D16B")

    draw.line([(40, 102), (1040, 102)], fill=(212, 175, 55, 80), width=1)
    draw.line([(380, 102), (700, 102)], fill=(246, 220, 140, 180), width=1)

    # Title
    draw.text((40, 130), f"HOW TO BID ON {locality_name.upper()} PROPERTIES", font=get_font(44, "serif"), fill="#FFFFFF")
    draw.text((40, 190), "4-Step Statutory SARFAESI Participation Sequence", font=get_font(20, "sans"), fill="#D4AF37")

    # 4 Executive SOP Cards
    steps = [
        ("01", "PHYSICAL INSPECTION", "Coordinate with the bank authorized officer to conduct physical inspection of the property before auction day."),
        ("02", "SUBMIT 10% EMD RTGS", "Transfer statutory 10% Earnest Money Deposit via RTGS/NEFT to the bank before the submission cutoff date."),
        ("03", "ONLINE E-AUCTION BIDDING", "Log in to the designated bank auction portal during the live bidding window to place competitive bids."),
        ("04", "DEBT-FREE SALE CERTIFICATE", "Upon successful bidding, bank issues official Certificate of Sale under Rule 9(6) with zero encumbrance."),
    ]

    sy = 240
    sh = 135
    for s_num, s_title, s_desc in steps:
        draw_glass_card(draw, (40, sy, 1040, sy + sh), radius=18, bg_alpha=65, outline_color=(212, 175, 55, 140), outline_width=2)
        # Gold badge
        draw_glass_card(draw, (60, sy + 25, 125, sy + 90), radius=14, bg_alpha=200, outline_color=(212, 175, 55, 200))
        draw.text((74, sy + 38), s_num, font=get_font(24, "bold"), fill="#F6D16B")

        draw.text((150, sy + 25), s_title, font=get_font(21, "bold"), fill="#FFFFFF")
        # Multi-line wrap
        draw.text((150, sy + 62), s_desc[:85], font=get_font(15, "sans"), fill="#9EB1C5")
        if len(s_desc) > 85:
            draw.text((150, sy + 88), s_desc[85:170], font=get_font(15, "sans"), fill="#9EB1C5")
        sy += sh + 18

    # Big CTA Button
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
    canvas.alpha_composite(cta_img, (40, 890))

    draw.text((120, 924), "📥 VISIT KP-AUCTION-REALTY.VERCEL.APP • LINK IN BIO", font=get_font(22, "bold"), fill="#041220")

    # Bottom Contact Card
    draw_glass_card(draw, (40, 1020, 1040, 1260), radius=18, bg_alpha=75, outline_color=(255, 255, 255, 40))
    draw.text((65, 1050), "🏛️ KP AUCTION REALTY • Distressed Asset Advisory Desk", font=get_font(22, "bold"), fill="#FFFFFF")
    draw.text((65, 1095), "• Complete CERSAI Title Search & Municipal Dues Verification", font=get_font(16, "sans"), fill="#F6D16B")
    draw.text((65, 1130), "• Authorized Auction Representative & Legal Tender Documentation", font=get_font(16, "sans"), fill="#F6D16B")
    draw.text((65, 1180), "Helpline: +91 82008 59223 • Ahmedabad, Gujarat • kp-auction-realty.vercel.app", font=get_font(16, "bold"), fill="#9EB1C5")

    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, quality=98)
    return out_path
