import math
import os
import re
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from auctions.instagram.creative_generator import (
    _make_linear_gradient,
    _make_diagonal_gradient,
    _draw_drop_shadow,
    _paste_gradient_rounded,
    _paste_gradient_polygon,
    _draw_faint_skyline_watermark,
    _resolve_kp_logo_path,
    _load_clean_logo,
    clean_bank_display_name,
    format_inr,
    get_font,
    generate_feed_post,
    BANK_LOGOS_DIR,
    FONT_SERIF_BOLD,
    FONT_SANS_BOLD,
    FONT_SANS_SEMIBOLD,
    FONT_SANS,
)

BASE_DIR = Path(__file__).resolve().parent
REPO_ROOT = BASE_DIR.parents[2]

# Colors matching creative_generator.py
NAVY = "#07203A"
NAVY_DEEP = "#041426"
GOLD = "#CFA034"
GOLD_LIGHT = "#F6D16B"
GOLD_TEXT = "#A8771E"
GOLD_DARK = "#8E6316"
GREEN = "#0E7432"
WHITE = "#FFFFFF"
GREY = "#6B7888"
LINE = "#E0D7C8"

CREAM_STOPS = [
    (0.0, "#FBF7F0"),
    (0.50, "#F6F0E5"),
    (1.0, "#EFE6D6"),
]
NAVY_STOPS = [
    (0.0, "#0A2B4C"),
    (0.55, "#061E37"),
    (1.0, "#031222"),
]
GOLD_RIBBON_STOPS = [
    (0.0, "#EBC053"),
    (0.45, "#F6DA86"),
    (1.0, "#DBA93A"),
]
GOLD_CTA_STOPS = [
    (0.0, "#FCE292"),
    (0.38, "#E9BC4A"),
    (0.85, "#D19721"),
    (1.0, "#DFAA36"),
]
GREEN_PILL_STOPS = [
    (0.0, "#128A3F"),
    (1.0, "#085C25"),
]


def render_luxury_cover_slide(title, subtitle, tag_text, badge_text, properties, output_path):
    """
    Renders Slide 1: Executive List View Cover Poster in the signature Cream + Navy + Gold aesthetic.
    Exact dimensions: 1080x1350 (4:5 vertical feed).
    """
    W, H = 1080, 1350
    S = 2
    SW, SH = W * S, H * S

    def sc(v):
        return int(round(v * S))

    def sbox(box):
        return (sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3]))

    # Base Cream luxury gradient
    canvas2x = _make_linear_gradient((SW, SH), CREAM_STOPS, vertical=True).convert("RGBA")
    draw2x = ImageDraw.Draw(canvas2x)

    # Architectural skyline watermark
    _draw_faint_skyline_watermark(canvas2x, sc)

    # Sweeping curved Navy header banner
    curve_pts = [(sc(776), sc(0))]
    p0, p1, p2, p3 = (776.0, 0.0), (744.0, 74.0), (722.0, 108.0), (656.0, 108.0)
    for i in range(1, 51):
        t = i / 50.0
        mt = 1.0 - t
        bx = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        by = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        curve_pts.append((sc(bx), sc(by)))
    curve_pts.append((sc(0), sc(108)))

    gold_sweep_pts = [(sc(786), sc(0))] + [(px + sc(8), py + sc(4.5)) for px, py in curve_pts[1:-1]] + [(sc(0), sc(112.5))]
    gold_band = _make_linear_gradient((sc(795), sc(118)), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    gold_mask = Image.new("L", (sc(795), sc(118)), 0)
    ImageDraw.Draw(gold_mask).polygon([(0, 0)] + gold_sweep_pts + [(0, sc(118))], fill=255)
    gold_band.putalpha(gold_mask)
    canvas2x.alpha_composite(gold_band, (0, 0))

    navy_band = _make_linear_gradient((sc(782), sc(112)), NAVY_STOPS, vertical=True).convert("RGBA")
    navy_mask = Image.new("L", (sc(782), sc(112)), 0)
    ImageDraw.Draw(navy_mask).polygon([(0, 0)] + curve_pts + [(0, sc(108))], fill=255)
    navy_band.putalpha(navy_mask)
    canvas2x.alpha_composite(navy_band, (0, 0))
    draw2x = ImageDraw.Draw(canvas2x)

    # Header left: Gavel icon & Bank Auction recovery basket text
    gx, gy = sc(62), sc(54)
    k = 0.9 * S
    draw2x.line((gx - 18 * k, gy + 17 * k, gx + 6 * k, gy - 7 * k), fill=GOLD_LIGHT, width=max(2, int(6 * k)))
    draw2x.line((gx - 5 * k, gy - 20 * k, gx + 19 * k, gy + 4 * k), fill=GOLD_LIGHT, width=max(3, int(12 * k)))

    # Top-right floating KP Auction Realty capsule
    pill_box = (804, 18, 1048, 88)
    _draw_drop_shadow(canvas2x, sbox(pill_box), radius=sc(35), offset=(0, sc(4)), blur=sc(10), color=(6, 22, 40, 28))
    _paste_gradient_rounded(
        canvas2x, sbox(pill_box), radius=sc(35),
        stops=[(0.0, "#FFFFFF"), (1.0, "#FAF5EB")], vertical=True,
        outline=NAVY, outline_width=sc(2.2),
    )
    resolved_logo = _resolve_kp_logo_path()
    if resolved_logo:
        logo_rgba = _load_clean_logo(resolved_logo)
        pad_x, pad_y = sc(14), sc(5)
        avail_w = sc(pill_box[2] - pill_box[0]) - 2 * pad_x
        avail_h = sc(pill_box[3] - pill_box[1]) - 2 * pad_y
        scale_l = min(avail_w / logo_rgba.width, avail_h / logo_rgba.height)
        lw = max(1, int(round(logo_rgba.width * scale_l)))
        lh = max(1, int(round(logo_rgba.height * scale_l)))
        logo_resized = logo_rgba.resize((lw, lh), Image.Resampling.LANCZOS)
        lx = sc(pill_box[0]) + (sc(pill_box[2] - pill_box[0]) - lw) // 2
        ly = sc(pill_box[1]) + (sc(pill_box[3] - pill_box[1]) - lh) // 2
        canvas2x.alpha_composite(logo_resized, (lx, ly))
        draw2x = ImageDraw.Draw(canvas2x)

    # 4 Property List Cards (Geometry at 2x)
    start_y = 312
    row_h = 196
    row_gap = 18

    for idx, p in enumerate(properties[:4]):
        ry = start_y + idx * (row_h + row_gap)
        cbox = (36, ry, 1044, ry + row_h)

        # Soft luxury drop shadow
        _draw_drop_shadow(canvas2x, sbox(cbox), radius=sc(20), offset=(0, sc(5)), blur=sc(14), color=(15, 28, 46, 32))

        # Pure white/cream card with gold trim
        _paste_gradient_rounded(
            canvas2x, sbox(cbox), radius=sc(20),
            stops=[(0.0, "#FFFFFF"), (1.0, "#FBF8F2")], vertical=True,
            outline="#D8C8B0", outline_width=sc(1.4),
        )

        # Gold left accent bar
        l_bar = (36, ry, 46, ry + row_h)
        _paste_gradient_rounded(canvas2x, sbox(l_bar), radius=sc(4), stops=GOLD_RIBBON_STOPS, vertical=True)

        # Number badge pill
        nb_box = (62, ry + 20, 118, ry + 76)
        _paste_gradient_rounded(canvas2x, sbox(nb_box), radius=sc(14), stops=NAVY_STOPS, vertical=True, outline=GOLD, outline_width=sc(1.5))

        # Green savings pill on right
        sp_box = (680, ry + 124, 1022, ry + 178)
        _paste_gradient_rounded(canvas2x, sbox(sp_box), radius=sc(14), stops=GREEN_PILL_STOPS, vertical=True)

    # Bottom Gold CTA Ribbon Shape (Geometry at 2x)
    CTA_BOX = (36, 1188, 1044, 1312)
    _draw_drop_shadow(canvas2x, sbox(CTA_BOX), radius=sc(22), offset=(0, sc(8)), blur=sc(18), color=(20, 20, 20, 40))
    _paste_gradient_rounded(canvas2x, sbox(CTA_BOX), radius=sc(22), stops=GOLD_CTA_STOPS, vertical=True, outline="#B37E1C", outline_width=sc(2.0))

    # Downsample 2x canvas to native 1080x1350
    final_canvas = canvas2x.resize((W, H), Image.Resampling.LANCZOS).convert("RGBA")
    draw = ImageDraw.Draw(final_canvas)

    # -------------------------------------------------------------
    # PASS 2: CRISP 1X NATIVE FREETYPE TYPOGRAPHY
    # -------------------------------------------------------------
    # Header Left Bank Basket Text
    draw.text((115, 34), "OFFICIAL BANK AUCTION BASKET", font=get_font(13.5, "bold"), fill=GOLD_LIGHT)
    draw.text((115, 56), "SARFAESI Foreclosure • Public Tender", font=get_font(12, "sans"), fill="#C2D6EC")

    # Header Top Tag (e.g. 📍 NIKOL • AHMEDABAD)
    f_tag = get_font(14, "bold")
    draw.text((560, 46), tag_text.upper(), font=f_tag, fill=GOLD_LIGHT)

    # Category Banner Badge
    badge_str = badge_text or "◆ CURATED INVESTOR RECOVERY BASKET ◆"
    draw.rounded_rectangle((36, 126, 490, 166), radius=10, fill="#0A2B4C", outline=GOLD, width=1)
    draw.text((54, 137), badge_str, font=get_font(13.5, "bold"), fill=GOLD_LIGHT)

    # Main Title
    f_title = get_font(42 if len(title) > 28 else 48, "serif")
    draw.text((36, 180), title.upper(), font=f_title, fill=NAVY_DEEP)

    # Subtitle
    sub_str = subtitle or "SARFAESI Foreclosure Assets • 20% to 40% Below Circle Rates"
    draw.text((36, 244), sub_str, font=get_font(19, "bold"), fill=GOLD_TEXT)
    draw.text((36, 276), "Direct public tender notice & clear title verification dossiers.", font=get_font(15, "sans"), fill=GREY)

    # Rows content
    for idx, p in enumerate(properties[:4]):
        ry = start_y + idx * (row_h + row_gap)

        # Number 01..04
        draw.text((75, ry + 32), f"0{idx+1}", font=get_font(23, "bold"), fill=GOLD_LIGHT)

        # Bank Name
        b_name = p.get("bank", "Nationalised Bank")
        b_clean = clean_bank_display_name(b_name, max_chars=28)
        draw.text((134, ry + 20), f"🏛️ {b_clean.upper()}", font=get_font(13.5, "bold"), fill=GOLD_DARK)

        # Asset Title
        p_title = p.get("title", f"Property #{p.get('property_id')}")
        clean_t = re.sub(r"\s+", " ", p_title).strip()[:48]
        draw.text((134, ry + 44), clean_t, font=get_font(22, "serif"), fill=NAVY_DEEP)

        # Locality & Possession
        pos_raw = str(p.get("possession_type") or "Physical").strip()
        is_phys = "physical" in pos_raw.lower()
        pos_str = "🔑 Physical Keys Ready" if is_phys else "⚖️ Symbolic Possession"
        pos_col = GREEN if is_phys else GOLD_DARK
        loc_str = p.get("locality") or p.get("sub_district") or "Ahmedabad"
        draw.text((134, ry + 82), f"📍 {loc_str}  •  {pos_str}", font=get_font(15, "bold"), fill=pos_col)

        # Divider hairline
        draw.line([(58, ry + 116), (1022, ry + 116)], fill=LINE, width=1)

        # Financial values
        res_price = float(p.get("reserve_price") or 0)
        mkt_val = float(p.get("open_market_value") or (res_price * 1.32))
        save_val = max(0, mkt_val - res_price)
        pct = int(round((save_val / mkt_val) * 100)) if mkt_val > 0 else 25

        draw.text((64, ry + 138), "RESERVE PRICE:", font=get_font(12.5, "bold"), fill=GREY)
        draw.text((180, ry + 130), format_inr(res_price), font=get_font(24, "serif"), fill=NAVY_DEEP)

        # Inside Green Savings Pill
        save_label = f"SAVE {format_inr(save_val)} ({pct}% OFF)"
        draw.text((704, ry + 140), f"📈 {save_label}", font=get_font(15.5, "bold"), fill=WHITE)

    # Bottom CTA Ribbon Text
    draw.text((80, 1214), "👉 SWIPE LEFT FOR VERIFIED PHOTOS & AUCTION DATES ➡️", font=get_font(21, "bold"), fill=NAVY_DEEP)
    draw.text((80, 1252), "Visit kp-auction-realty.vercel.app • Official SARFAESI Bidding Dossiers • Link in Bio", font=get_font(15, "bold"), fill=NAVY)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    final_canvas.convert("RGB").save(output_path, quality=98)
    return output_path


def render_luxury_guide_slide(theme_title, output_path):
    """
    Renders Slide 6: Summary & Bidding Action Guide in the signature Cream + Navy + Gold aesthetic.
    Exact dimensions: 1080x1350 (4:5 vertical feed).
    """
    W, H = 1080, 1350
    S = 2
    SW, SH = W * S, H * S

    def sc(v):
        return int(round(v * S))

    def sbox(box):
        return (sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3]))

    # Base Cream luxury gradient
    canvas2x = _make_linear_gradient((SW, SH), CREAM_STOPS, vertical=True).convert("RGBA")
    draw2x = ImageDraw.Draw(canvas2x)

    _draw_faint_skyline_watermark(canvas2x, sc)

    # Sweeping curved Navy header banner
    curve_pts = [(sc(776), sc(0))]
    p0, p1, p2, p3 = (776.0, 0.0), (744.0, 74.0), (722.0, 108.0), (656.0, 108.0)
    for i in range(1, 51):
        t = i / 50.0
        mt = 1.0 - t
        bx = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        by = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        curve_pts.append((sc(bx), sc(by)))
    curve_pts.append((sc(0), sc(108)))

    gold_sweep_pts = [(sc(786), sc(0))] + [(px + sc(8), py + sc(4.5)) for px, py in curve_pts[1:-1]] + [(sc(0), sc(112.5))]
    gold_band = _make_linear_gradient((sc(795), sc(118)), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    gold_mask = Image.new("L", (sc(795), sc(118)), 0)
    ImageDraw.Draw(gold_mask).polygon([(0, 0)] + gold_sweep_pts + [(0, sc(118))], fill=255)
    gold_band.putalpha(gold_mask)
    canvas2x.alpha_composite(gold_band, (0, 0))

    navy_band = _make_linear_gradient((sc(782), sc(112)), NAVY_STOPS, vertical=True).convert("RGBA")
    navy_mask = Image.new("L", (sc(782), sc(112)), 0)
    ImageDraw.Draw(navy_mask).polygon([(0, 0)] + curve_pts + [(0, sc(108))], fill=255)
    navy_band.putalpha(navy_mask)
    canvas2x.alpha_composite(navy_band, (0, 0))
    draw2x = ImageDraw.Draw(canvas2x)

    # Top-right floating KP capsule
    pill_box = (804, 18, 1048, 88)
    _draw_drop_shadow(canvas2x, sbox(pill_box), radius=sc(35), offset=(0, sc(4)), blur=sc(10), color=(6, 22, 40, 28))
    _paste_gradient_rounded(
        canvas2x, sbox(pill_box), radius=sc(35),
        stops=[(0.0, "#FFFFFF"), (1.0, "#FAF5EB")], vertical=True,
        outline=NAVY, outline_width=sc(2.2),
    )
    resolved_logo = _resolve_kp_logo_path()
    if resolved_logo:
        logo_rgba = _load_clean_logo(resolved_logo)
        pad_x, pad_y = sc(14), sc(5)
        avail_w = sc(pill_box[2] - pill_box[0]) - 2 * pad_x
        avail_h = sc(pill_box[3] - pill_box[1]) - 2 * pad_y
        scale_l = min(avail_w / logo_rgba.width, avail_h / logo_rgba.height)
        lw = max(1, int(round(logo_rgba.width * scale_l)))
        lh = max(1, int(round(logo_rgba.height * scale_l)))
        logo_resized = logo_rgba.resize((lw, lh), Image.Resampling.LANCZOS)
        lx = sc(pill_box[0]) + (sc(pill_box[2] - pill_box[0]) - lw) // 2
        ly = sc(pill_box[1]) + (sc(pill_box[3] - pill_box[1]) - lh) // 2
        canvas2x.alpha_composite(logo_resized, (lx, ly))
        draw2x = ImageDraw.Draw(canvas2x)

    # 4 SOP Cards
    steps = [
        ("01", "PHYSICAL SITE INSPECTION", "Inspect the property directly with the authorized bank officer before the auction date to evaluate condition."),
        ("02", "SUBMIT 10% EMD VIA RTGS", "Transfer statutory 10% Earnest Money Deposit via RTGS/NEFT to the designated bank nodal account before deadline."),
        ("03", "ONLINE E-AUCTION BIDDING", "Log in to the official bank auction portal during the live bidding window to submit competitive bids."),
        ("04", "DEBT-FREE SALE CERTIFICATE", "Upon successful bidding and settlement, bank issues statutory Certificate of Sale under Rule 9(6) with zero encumbrance."),
    ]

    sy = 240
    sh = 138
    sgap = 18

    for s_idx, (num, s_title, desc) in enumerate(steps):
        y_pos = sy + s_idx * (sh + sgap)
        box = (36, y_pos, 1044, y_pos + sh)

        _draw_drop_shadow(canvas2x, sbox(box), radius=sc(18), offset=(0, sc(5)), blur=sc(12), color=(15, 28, 46, 28))
        _paste_gradient_rounded(
            canvas2x, sbox(box), radius=sc(18),
            stops=[(0.0, "#FFFFFF"), (1.0, "#FBF8F2")], vertical=True,
            outline="#D8C8B0", outline_width=sc(1.4),
        )

        # Number pill in Navy
        nbox = (58, y_pos + 26, 118, y_pos + 86)
        _paste_gradient_rounded(canvas2x, sbox(nbox), radius=sc(14), stops=NAVY_STOPS, vertical=True, outline=GOLD, outline_width=sc(1.5))

    # Big CTA Button
    CTA_BOX = (36, 880, 1044, 990)
    _draw_drop_shadow(canvas2x, sbox(CTA_BOX), radius=sc(20), offset=(0, sc(8)), blur=sc(18), color=(20, 20, 20, 40))
    _paste_gradient_rounded(canvas2x, sbox(CTA_BOX), radius=sc(20), stops=GOLD_CTA_STOPS, vertical=True, outline="#B37E1C", outline_width=sc(2.0))

    # Advisory Desk Box
    DESK_BOX = (36, 1018, 1044, 1290)
    _draw_drop_shadow(canvas2x, sbox(DESK_BOX), radius=sc(20), offset=(0, sc(6)), blur=sc(14), color=(15, 28, 46, 30))
    _paste_gradient_rounded(
        canvas2x, sbox(DESK_BOX), radius=sc(20),
        stops=[(0.0, "#FFFFFF"), (1.0, "#FAF5EC")], vertical=True,
        outline=NAVY, outline_width=sc(1.8),
    )

    # Downsample
    final_canvas = canvas2x.resize((W, H), Image.Resampling.LANCZOS).convert("RGBA")
    draw = ImageDraw.Draw(final_canvas)

    # Header Text
    draw.text((115, 34), "SARFAESI BIDDING MASTERCLASS", font=get_font(13.5, "bold"), fill=GOLD_LIGHT)
    draw.text((115, 56), "Statutory 4-Step Participation Sequence", font=get_font(12, "sans"), fill="#C2D6EC")
    draw.text((580, 46), "FINAL STEP • ACTION GUIDE", font=get_font(14, "bold"), fill=GOLD_LIGHT)

    # Title
    t_clean = theme_title.upper()
    draw.text((36, 130), f"HOW TO BID ON {t_clean}", font=get_font(42, "serif"), fill=NAVY_DEEP)
    draw.text((36, 185), "Follow these 4 official SARFAESI statutory steps for a 100% legally clear title purchase:", font=get_font(17, "sans"), fill=GOLD_TEXT)

    # Steps Text
    for s_idx, (num, s_title, desc) in enumerate(steps):
        y_pos = sy + s_idx * (sh + sgap)
        draw.text((72, y_pos + 38), num, font=get_font(24, "bold"), fill=GOLD_LIGHT)
        draw.text((140, y_pos + 26), s_title, font=get_font(21, "serif"), fill=NAVY_DEEP)
        draw.text((140, y_pos + 62), desc[:85], font=get_font(15, "sans"), fill=GREY)
        if len(desc) > 85:
            draw.text((140, y_pos + 88), desc[85:], font=get_font(15, "sans"), fill=GREY)

    # CTA Button Text
    draw.text((80, 915), "📥 VISIT KP-AUCTION-REALTY.VERCEL.APP • LINK IN BIO", font=get_font(22, "bold"), fill=NAVY_DEEP)
    draw.text((80, 950), "Instant Download: Official Bank SARFAESI Tender Notices, GIS Map Pins & Valuation Reports", font=get_font(14, "bold"), fill=NAVY)

    # Advisory Desk Text
    draw.text((64, 1046), "🏛️ KP AUCTION REALTY • Distressed Asset Advisory Desk", font=get_font(23, "serif"), fill=NAVY_DEEP)
    draw.line([(64, 1084), (1016, 1084)], fill=LINE, width=1)

    draw.text((64, 1102), "✅ 100% CERSAI Charge Search & Title Verification Before Bidding", font=get_font(16, "bold"), fill=GREEN)
    draw.text((64, 1138), "✅ Official Authorized Officer Coordination & Site Access Support", font=get_font(16, "bold"), fill=GREEN)
    draw.text((64, 1174), "✅ Post-Auction Debt-Free Sale Certificate (SARFAESI Rule 9) Registration", font=get_font(16, "bold"), fill=GREEN)

    draw.line([(64, 1215), (1016, 1215)], fill=LINE, width=1)
    draw.text((64, 1234), "📞 Investor Helpline: +91 82008 59223   •   Ahmedabad, Gujarat   •   kp-auction-realty.vercel.app", font=get_font(15, "bold"), fill=NAVY_DEEP)

    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    final_canvas.convert("RGB").save(output_path, quality=98)
    return output_path
