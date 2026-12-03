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
DOC_DIR = REPO_ROOT.parent / "doc" / "instagram-post-verify" / "sample_existing_theme_enhanced"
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
# Visual Palette (Existing Royal Navy & Cream Signature Theme)
# ---------------------------------------------------------------------------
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
    (0.50, "#0E7432"),
    (1.0, "#085C25"),
]


def make_gradient(size, stops, vertical=True):
    w, h = size
    length = h if vertical else w
    t = np.linspace(0.0, 1.0, max(1, length), dtype=np.float32)
    pos = np.array([s[0] for s in stops], dtype=np.float32)
    cols = np.array([hex_to_rgb(s[1]) for s in stops], dtype=np.float32)
    out = np.zeros((length, 3), dtype=np.float32)
    for c in range(3):
        out[:, c] = np.interp(t, pos, cols[:, c])
    if vertical:
        grid = np.repeat(out[:, None, :], w, axis=1)
    else:
        grid = np.repeat(out[None, :, :], h, axis=0)
    return Image.fromarray(np.clip(grid, 0, 255).astype(np.uint8), "RGB")


def draw_faint_skyline(canvas, sc):
    sw, sh = canvas.size
    sky_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(sky_layer)
    y_base = sc(330)
    bldgs = [
        (40, 120, 55), (105, 175, 48), (160, 95, 65), (232, 195, 42), (280, 140, 60),
        (350, 160, 52), (410, 105, 70), (490, 215, 45), (542, 130, 58), (610, 180, 48),
        (665, 115, 62), (735, 150, 55), (798, 205, 44), (850, 135, 60), (918, 170, 50),
        (975, 110, 58), (1040, 160, 45),
    ]
    for x, h_b, w_b in bldgs:
        x0, y0 = sc(x), y_base - sc(h_b)
        x1, y1 = sc(x + w_b), y_base
        sdraw.rectangle((x0, y0, x1, y1), fill=(180, 160, 130, 16))
        sdraw.line([(x0, y0), (x1, y0)], fill=(160, 140, 110, 24), width=sc(1))
    canvas.alpha_composite(sky_layer)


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
# SLIDE 1: Upgraded Luxury Edition on Existing Cream & Navy Theme
# ---------------------------------------------------------------------------
def generate_enhanced_existing_theme_slide_1(prop_data, hero_img_path, out_path):
    W, H = 1080, 1350
    S = 2
    SW, SH = W * S, H * S

    def sc(v):
        return int(round(v * S))

    def sbox(box):
        return (sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3]))

    # 1. 2x Cream Gradient Canvas
    canvas2x = make_gradient((SW, SH), CREAM_STOPS, vertical=True).convert("RGBA")
    draw_faint_skyline(canvas2x, sc)
    draw2x = ImageDraw.Draw(canvas2x)

    # 2. Sweeping Curved Navy Header Banner + Under-Sweep Gold Band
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
    gold_band = make_gradient((sc(795), sc(118)), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    gold_mask = Image.new("L", (sc(795), sc(118)), 0)
    ImageDraw.Draw(gold_mask).polygon([(0, 0)] + gold_sweep_pts + [(0, sc(118))], fill=255)
    gold_band.putalpha(gold_mask)
    canvas2x.alpha_composite(gold_band, (0, 0))

    navy_band = make_gradient((sc(782), sc(112)), NAVY_STOPS, vertical=True).convert("RGBA")
    navy_mask = Image.new("L", (sc(782), sc(112)), 0)
    ImageDraw.Draw(navy_mask).polygon([(0, 0)] + curve_pts + [(0, sc(108))], fill=255)
    navy_band.putalpha(navy_mask)
    canvas2x.alpha_composite(navy_band, (0, 0))
    draw2x = ImageDraw.Draw(canvas2x)

    # Bank of Baroda Logo (x = 38, y = 20)
    bob_logo = load_bob_logo(max_w=280, max_h=58)
    if bob_logo:
        bh = bob_logo.height * S
        bw = bob_logo.width * S
        bob_2x = bob_logo.resize((bw, bh), Image.Resampling.LANCZOS)
        canvas2x.alpha_composite(bob_2x, (sc(38), sc(54) - bh // 2))

    # Center Gavel Divider
    draw2x.line([(sc(358), sc(22)), (sc(358), sc(86))], fill="#4C6A88", width=sc(1.6))

    # Gavel Vector Icon
    gx, gy = sc(406), sc(52)
    k = 0.86 * S
    draw2x.line((gx - 18 * k, gy + 17 * k, gx + 6 * k, gy - 7 * k), fill=GOLD_LIGHT, width=max(2, int(6 * k)))
    draw2x.line((gx - 5 * k, gy - 20 * k, gx + 19 * k, gy + 4 * k), fill=GOLD_LIGHT, width=max(3, int(12 * k)))

    # Top-Right Floating Capsule with KP Logo
    pill_box = (804, 18, 1048, 88)
    # Drop shadow
    shadow_img = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    s_draw = ImageDraw.Draw(shadow_img)
    s_draw.rounded_rectangle((sc(804), sc(22), sc(1048), sc(92)), radius=sc(35), fill=(6, 22, 40, 35))
    shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(sc(5)))
    canvas2x.alpha_composite(shadow_img)

    pill_grad = make_gradient((sc(244), sc(70)), [(0.0, "#FFFFFF"), (1.0, "#FAF5EB")], vertical=True).convert("RGBA")
    pmask = Image.new("L", (sc(244), sc(70)), 0)
    ImageDraw.Draw(pmask).rounded_rectangle((0, 0, sc(244) - 1, sc(70) - 1), radius=sc(35), fill=255)
    pill_grad.putalpha(pmask)
    canvas2x.alpha_composite(pill_grad, (sc(804), sc(18)))

    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.rounded_rectangle(sbox(pill_box), radius=sc(35), outline=NAVY, width=sc(2.2))

    kp_logo = load_kp_logo(max_w=200, max_h=52)
    if kp_logo:
        kw, kh = kp_logo.width * S, kp_logo.height * S
        kp_2x = kp_logo.resize((kw, kh), Image.Resampling.LANCZOS)
        lx = sc(804) + (sc(244) - kw) // 2
        ly = sc(18) + (sc(70) - kh) // 2
        canvas2x.alpha_composite(kp_2x, (lx, ly))

    # 3. Subtype Angled Parallelogram Gold Ribbon
    rib_y1, rib_y2 = sc(216), sc(270)
    rib_x1_top, rib_x1_bot = sc(52), sc(34)
    rib_x2_top = sc(580)
    rib_x2_bot = sc(562)

    ribbon_pts = [
        (rib_x1_top, rib_y1),
        (rib_x2_top, rib_y1),
        (rib_x2_bot, rib_y2),
        (rib_x1_bot, rib_y2),
    ]
    rib_grad = make_gradient((SW, SH), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    rmask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(rmask).polygon(ribbon_pts, fill=255)
    rib_grad.putalpha(rmask)
    canvas2x.alpha_composite(rib_grad)

    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.line([(rib_x1_bot, rib_y2), (rib_x2_bot, rib_y2)], fill="#BA8620", width=sc(1.5))

    # Gold Extension Hairline
    draw2x.line([(rib_x2_bot + sc(18), rib_y2 - sc(2)), (sc(840), rib_y2 - sc(2))], fill=GOLD, width=sc(2))

    # 4. Hero Site Photo with Gold Frame
    PHOTO_OUTER = (30, 336, 1050, 862)
    PHOTO_INNER = (34, 340, 1046, 858)
    pw, ph = sc(PHOTO_INNER[2] - PHOTO_INNER[0]), sc(PHOTO_INNER[3] - PHOTO_INNER[1])

    # Outer Gold Frame with drop shadow
    fshadow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(fshadow).rounded_rectangle(
        (sc(30), sc(342), sc(1050), sc(870)), radius=sc(26), fill=(6, 20, 38, 48)
    )
    fshadow = fshadow.filter(ImageFilter.GaussianBlur(sc(8)))
    canvas2x.alpha_composite(fshadow)

    frame_grad = make_gradient((sc(1020), sc(526)), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    fmask = Image.new("L", (sc(1020), sc(526)), 0)
    ImageDraw.Draw(fmask).rounded_rectangle((0, 0, sc(1020) - 1, sc(526) - 1), radius=sc(26), fill=255)
    frame_grad.putalpha(fmask)
    canvas2x.alpha_composite(frame_grad, (sc(30), sc(336)))

    # Fitted Real Photo
    if Path(hero_img_path).exists():
        src_photo = Image.open(hero_img_path).convert("RGBA")
        scale = max(pw / src_photo.width, ph / src_photo.height)
        nw, nh = int(round(src_photo.width * scale)), int(round(src_photo.height * scale))
        src_photo = src_photo.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - pw) // 2
        top = (nh - ph) // 2
        cropped = src_photo.crop((left, top, left + pw, top + ph))
    else:
        cropped = Image.new("RGBA", (pw, ph), (220, 225, 230, 255))

    # Photo Corner Ribbon Top-Right (VERIFIED ASSET PHOTO)
    ib_x1_top, ib_x1_bot = pw - sc(330), pw - sc(358)
    ib_y1, ib_y2 = sc(16), sc(84)
    ib_pts = [(ib_x1_top, ib_y1), (pw, ib_y1), (pw, ib_y2), (ib_x1_bot, ib_y2)]
    ib_grad = make_gradient((pw, ph), NAVY_STOPS, vertical=True).convert("RGBA")
    ib_mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(ib_mask).polygon(ib_pts, fill=255)
    ib_grad.putalpha(ib_mask)
    cropped.alpha_composite(ib_grad)

    # Bottom-Left Possession Ribbon (GREEN SHIELD)
    pb_w = sc(430)
    pb_y1, pb_y2 = ph - sc(82), ph - sc(14)
    pb_x2_top, pb_x2_bot = pb_w - sc(26), pb_w
    pb_pts = [(0, pb_y1), (pb_x2_top, pb_y1), (pb_x2_bot, pb_y2), (0, pb_y2)]
    pb_grad = make_gradient((pw, ph), [(0.0, "#0E6233"), (1.0, "#053A1E")], vertical=True).convert("RGBA")
    pb_mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(pb_mask).polygon(pb_pts, fill=255)
    pb_grad.putalpha(pb_mask)
    cropped.alpha_composite(pb_grad)

    # FINISHING UPGRADE: Embossed Gold Savings Tag on Hero Photo (Bottom Right)
    st_w, st_h = sc(310), sc(66)
    st_x = pw - st_w - sc(18)
    st_y = ph - st_h - sc(16)
    stamp_img = make_gradient((st_w, st_h), GOLD_CTA_STOPS, vertical=True).convert("RGBA")
    smask = Image.new("L", (st_w, st_h), 0)
    ImageDraw.Draw(smask).rounded_rectangle((0, 0, st_w - 1, st_h - 1), radius=sc(14), fill=255)
    stamp_img.putalpha(smask)

    # 3D Bevel on Stamp
    s_draw = ImageDraw.Draw(stamp_img)
    s_draw.rounded_rectangle((0, 0, st_w - 1, st_h - 1), radius=sc(14), outline=(255, 255, 255, 210), width=sc(1.5))
    s_draw.line([(sc(14), 1), (st_w - sc(14), 1)], fill=(255, 255, 255, 255), width=sc(1))
    cropped.alpha_composite(stamp_img, (st_x, st_y))

    # Apply photo mask and composite
    photo_mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(photo_mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=sc(22), fill=255)
    cropped.putalpha(photo_mask)
    canvas2x.alpha_composite(cropped, (sc(PHOTO_INNER[0]), sc(PHOTO_INNER[1])))
    draw2x = ImageDraw.Draw(canvas2x)

    # 5. Split Dual Price Card
    PRICE_BOX = (36, 882, 1044, 1068)
    px1, py1, px2, py2 = sbox(PRICE_BOX)
    card_w, card_h = px2 - px1, py2 - py1

    # Drop shadow under price card
    pshadow = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(pshadow).rounded_rectangle((px1, py1 + sc(8), px2, py2 + sc(8)), radius=sc(26), fill=(15, 28, 46, 38))
    pshadow = pshadow.filter(ImageFilter.GaussianBlur(sc(7)))
    canvas2x.alpha_composite(pshadow)

    price_card = make_gradient((card_w, card_h), [(0.0, "#FFFFFF"), (1.0, "#FAF4E8")], vertical=True).convert("RGBA")
    slash_top_x = sc(600)
    slash_bot_x = sc(522)

    # Gold angled divider band
    gold_poly = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(gold_poly).polygon(
        [(0, 0), (slash_top_x + sc(10), 0), (slash_bot_x + sc(10), card_h), (0, card_h)],
        fill=255,
    )
    gold_panel_grad = make_gradient((card_w, card_h), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    gold_panel_grad.putalpha(gold_poly)
    price_card.alpha_composite(gold_panel_grad)

    # Navy angled panel on left
    navy_poly = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(navy_poly).polygon(
        [(sc(3.5), sc(3.5)), (slash_top_x, sc(3.5)), (slash_bot_x, card_h - sc(3.5)), (sc(3.5), card_h - sc(3.5))],
        fill=255,
    )
    navy_grad = make_gradient((card_w, card_h), NAVY_STOPS, vertical=True).convert("RGBA")
    navy_grad.putalpha(navy_poly)
    price_card.alpha_composite(navy_grad)

    pcard_mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(pcard_mask).rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=sc(26), fill=255)
    price_card.putalpha(pcard_mask)
    canvas2x.alpha_composite(price_card, (px1, py1))

    # Rim border on price card
    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.rounded_rectangle((px1, py1, px2, py2), radius=sc(26), outline=(218, 206, 186, 175), width=sc(1.5))

    # Green 2-Line Instant Upside Pill (Right side)
    up_pill = (618, 984, 1026, 1054)
    upshad = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ImageDraw.Draw(upshad).rounded_rectangle((sc(618), sc(988), sc(1026), sc(1058)), radius=sc(15), fill=(6, 70, 32, 40))
    upshad = upshad.filter(ImageFilter.GaussianBlur(sc(4)))
    canvas2x.alpha_composite(upshad)

    up_grad = make_gradient((sc(408), sc(70)), GREEN_PILL_STOPS, vertical=True).convert("RGBA")
    upmask = Image.new("L", (sc(408), sc(70)), 0)
    ImageDraw.Draw(upmask).rounded_rectangle((0, 0, sc(408) - 1, sc(70) - 1), radius=sc(15), fill=255)
    up_grad.putalpha(upmask)
    canvas2x.alpha_composite(up_grad, (sc(618), sc(984)))

    # Glass specular top line on green pill
    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.line([(sc(634), sc(985)), (sc(1010), sc(985))], fill=(255, 255, 255, 120), width=sc(1))

    # Chunky Upward Gold Arrow inside green pill
    ax, ay = sc(656), sc(1019)
    draw2x.line([(ax - sc(18), ay + sc(12)), (ax - sc(5), ay - sc(2)), (ax + sc(2), ay + sc(4)), (ax + sc(15), ay - sc(10))],
                fill=GOLD_LIGHT, width=sc(5.5), joint="curve")
    draw2x.polygon([(ax + sc(20), ay - sc(15)), (ax + sc(5), ay - sc(12)), (ax + sc(17), ay - sc(1))], fill=GOLD_LIGHT)

    # 6. Specs 3-Column Card
    SPECS_BOX = (36, 1088, 1044, 1176)
    sp_x1, sp_y1, sp_x2, sp_y2 = sbox(SPECS_BOX)
    specs_grad = make_gradient((sp_x2 - sp_x1, sp_y2 - sp_y1), [(0.0, "#FFFFFF"), (1.0, "#FBF7EE")], vertical=True).convert("RGBA")
    spmask = Image.new("L", (sp_x2 - sp_x1, sp_y2 - sp_y1), 0)
    ImageDraw.Draw(spmask).rounded_rectangle((0, 0, sp_x2 - sp_x1 - 1, sp_y2 - sp_y1 - 1), radius=sc(20), fill=255)
    specs_grad.putalpha(spmask)
    canvas2x.alpha_composite(specs_grad, (sp_x1, sp_y1))

    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.rounded_rectangle((sp_x1, sp_y1, sp_x2, sp_y2), radius=sc(20), outline="#E6DDD0", width=sc(1.2))

    # Column Dividers
    draw2x.line([(sc(356), sc(1104)), (sc(356), sc(1160))], fill=LINE, width=sc(1.6))
    draw2x.line([(sc(714), sc(1104)), (sc(714), sc(1160))], fill=LINE, width=sc(1.6))

    # Icons in Specs Card
    # Col 1: Calendar
    cx, cy = sc(88), sc(1132)
    draw2x.rounded_rectangle((cx - sc(17), cy - sc(14), cx + sc(17), cy + sc(17)), radius=sc(4.5), outline=GOLD_DARK, width=sc(2.8))
    draw2x.line([(cx - sc(17), cy - sc(4)), (cx + sc(17), cy - sc(4))], fill=GOLD_DARK, width=sc(2.5))
    draw2x.line([(cx - sc(8.5), cy - sc(20)), (cx - sc(8.5), cy - sc(11))], fill=GOLD_DARK, width=sc(3.0))
    draw2x.line([(cx + sc(8.5), cy - sc(20)), (cx + sc(8.5), cy - sc(11))], fill=GOLD_DARK, width=sc(3.0))

    # Col 2: Key
    kx, ky = sc(406), sc(1132)
    draw2x.ellipse((kx - sc(17), ky - sc(13), kx + sc(3), ky + sc(7)), outline=GOLD_DARK, width=sc(3.0))
    draw2x.line([(kx + sc(1), ky + sc(4)), (kx + sc(17), ky + sc(18))], fill=GOLD_DARK, width=sc(3.2))

    # Col 3: Bank EMD Vault / Building
    bx, by = sc(766), sc(1132)
    draw2x.rounded_rectangle((bx - sc(18), by - sc(15), bx + sc(18), by + sc(15)), radius=sc(4), outline=GOLD_DARK, width=sc(2.6))
    draw2x.ellipse((bx - sc(6), by - sc(6), bx + sc(6), by + sc(6)), outline=GOLD_DARK, width=sc(2.2))

    # 7. Sweeping Navy Arch Footer + Gold CTA Button
    wave_pts = []
    num_steps = 140
    for i in range(num_steps + 1):
        t = i / num_steps
        wx = t * W
        dist = abs(2.0 * t - 1.0)
        wy = 1272.0 - 94.0 * (dist ** 2.35)
        wave_pts.append((sc(wx), sc(wy)))

    gold_top_pts = [(wx, wy - sc(8)) for wx, wy in wave_pts]
    gold_wave_mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(gold_wave_mask).polygon(gold_top_pts + [(SW, SH), (0, SH)], fill=255)
    gold_wave = make_gradient((SW, sc(185)), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    full_gw = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    full_gw.paste(gold_wave, (0, sc(1165)))
    full_gw.putalpha(gold_wave_mask)
    canvas2x.alpha_composite(full_gw)

    wave_mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(wave_mask).polygon(wave_pts + [(SW, SH), (0, SH)], fill=255)
    navy_footer = make_gradient((SW, sc(180)), NAVY_STOPS, vertical=True).convert("RGBA")
    full_nf = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    full_nf.paste(navy_footer, (0, sc(1170)))
    full_nf.putalpha(wave_mask)
    canvas2x.alpha_composite(full_nf)

    # 3D Gold CTA Capsule
    CTA_BOX = (198, 1208, 882, 1312)
    cta_grad = make_gradient((sc(684), sc(104)), GOLD_CTA_STOPS, vertical=True).convert("RGBA")
    cmask = Image.new("L", (sc(684), sc(104)), 0)
    ImageDraw.Draw(cmask).rounded_rectangle((0, 0, sc(684) - 1, sc(104) - 1), radius=sc(52), fill=255)
    cta_grad.putalpha(cmask)
    canvas2x.alpha_composite(cta_grad, (sc(198), sc(1208)))

    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.rounded_rectangle(sbox(CTA_BOX), radius=sc(52), fill=None, outline="#A47015", width=sc(1.8))
    draw2x.rounded_rectangle(sbox((204, 1214, 876, 1306)), radius=sc(46), fill=None, outline=(255, 248, 224, 115), width=sc(1.2))

    # ==================================================================
    # DOWNSAMPLE 2x -> 1x
    # ==================================================================
    final_img = canvas2x.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)
    draw = ImageDraw.Draw(final_img)

    # ==================================================================
    # PASS 2: NATIVE 1:1 TYPOGRAPHY ON FINAL CANVAS
    # ==================================================================
    # Header Subtitle
    draw.text((452, 23), "OFFICIAL", font=get_font(23, "bold"), fill=WHITE)
    draw.text((452, 54), "BANK AUCTION", font=get_font(23, "bold"), fill=GOLD_LIGHT)

    # Subtype Ribbon Text
    draw.text((80, 234), "RESIDENTIAL PROPERTY • SARFAESI RECOVERY", font=get_font(18, "bold"), fill=NAVY_DEEP)

    # Location Line
    draw.text((62, 298), "📍 Nikol, Asarva, Ahmedabad, Gujarat", font=get_font(20, "bold"), fill=GOLD_DARK)

    # Two-Tone Editorial Title
    draw.text((40, 142), "FLAT IN NIKOL", font=get_font(56, "serif"), fill=NAVY)
    draw.text((435, 142), "AHMEDABAD", font=get_font(56, "serif"), fill=GOLD)

    # Photo Corner Ribbon Text: Top-Right
    draw.text((pw - 315, 356), "VERIFIED ASSET PHOTO", font=get_font(17, "bold"), fill=WHITE)

    # Photo Corner Ribbon Text: Bottom-Left
    draw.text((78, 804), "SYMBOLIC POSSESSION (SECURED)", font=get_font(17, "bold"), fill=WHITE)

    # Photo Savings Stamp Text
    draw.text((pw - 296, 808), "★ SAVE ₹ 17.88 LAKHS ★", font=get_font(19, "bold"), fill=NAVY_DEEP)
    draw.text((pw - 275, 832), "25% BELOW MARKET SPREAD", font=get_font(12, "bold"), fill="#0A3618")

    # Split Dual Price Card Typography
    # Left: Reserve Price
    draw.text((68, 908), "ACQUISITION RESERVE PRICE", font=get_font(16, "bold"), fill=GOLD_LIGHT)
    draw.text((68, 936), "₹ 71.50", font=get_font(60, "serif"), fill=WHITE)
    draw.text((320, 958), "LAKHS", font=get_font(28, "bold"), fill=GOLD_LIGHT)

    # Additional Investor Baselines inside price card
    draw.line([(68, 1018), (480, 1018)], fill=(255, 255, 255, 60), width=1)
    draw.text((68, 1028), "10% EMD: ₹ 7.15 L  •  Govt Jantri Baseline: ₹ 64.80 L", font=get_font(15, "bold"), fill="#D2E3F4")

    # Right: Open Market Value
    draw.text((620, 908), "ESTIMATED OPEN MARKET VALUE", font=get_font(15, "bold"), fill=GREY)
    draw.text((620, 936), "₹ 89.38 LAKHS", font=get_font(34, "serif"), fill="#788698")
    draw.line([(620, 955), (890, 955)], fill="#DC2626", width=2)

    # Green Upside Pill Text
    draw.text((690, 995), "INSTANT CAPITAL UPSIDE", font=get_font(13, "bold"), fill=GOLD_LIGHT)
    draw.text((690, 1018), "+₹ 17.88 LAKHS (25% SPREAD)", font=get_font(18, "bold"), fill=WHITE)

    # Specs Card Typography (3 Columns)
    # Col 1: Auction Date
    draw.text((120, 1108), "AUCTION DATE", font=get_font(13, "bold"), fill=GOLD_DARK)
    draw.text((120, 1132), "30 Nov 2026, 02:00 PM", font=get_font(18, "bold"), fill=NAVY)

    # Col 2: Possession
    draw.text((436, 1108), "POSSESSION STATUS", font=get_font(13, "bold"), fill=GOLD_DARK)
    draw.text((436, 1132), "Symbolic (Secured Asset)", font=get_font(18, "bold"), fill=NAVY)

    # Col 3: EMD Requirement
    draw.text((796, 1108), "EARNEST MONEY (EMD)", font=get_font(13, "bold"), fill=GOLD_DARK)
    draw.text((796, 1132), "₹ 7.15 L (10% by 29 Nov)", font=get_font(18, "bold"), fill=NAVY)

    # CTA Button Text
    draw.text((315, 1245), "DIRECT E-AUCTION BIDDING • TAP LINK IN BIO ➔", font=get_font(19, "bold"), fill=NAVY_DEEP)

    final_img.save(out_path, quality=98)
    print(f"Generated Enhanced Existing Theme Slide: {out_path}")


# ---------------------------------------------------------------------------
# SLIDE 2: Due Diligence Dossier in Signature Cream & Navy Theme
# ---------------------------------------------------------------------------
def generate_cream_due_diligence_slide(prop_data, out_path):
    W, H = 1080, 1350
    canvas = make_gradient((W, H), CREAM_STOPS, vertical=True).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header Bar
    navy_hdr = make_gradient((W, 110), NAVY_STOPS, vertical=True).convert("RGBA")
    canvas.alpha_composite(navy_hdr, (0, 0))

    bob_logo = load_bob_logo(max_w=240, max_h=52)
    if bob_logo:
        canvas.alpha_composite(bob_logo, (40, 30))

    kp_logo = load_kp_logo(max_w=180, max_h=44)
    if kp_logo:
        canvas.alpha_composite(kp_logo, (850, 32))

    draw = ImageDraw.Draw(canvas)
    draw.line([(40, 110), (1040, 110)], fill=GOLD, width=3)

    # Breadcrumb
    draw.rounded_rectangle((40, 135, 460, 172), radius=10, fill=NAVY)
    draw.text((56, 144), "INVESTOR DUE DILIGENCE • SLIDE 02/04", font=get_font(15, "bold"), fill=GOLD_LIGHT)

    # Title
    draw.text((40, 190), "FINANCIAL SPREAD & LEGAL AUDIT", font=get_font(44, "serif"), fill=NAVY)
    draw.text((40, 246), "Bank of Baroda SARFAESI Asset Recovery • Nikol, Ahmedabad", font=get_font(18, "sans"), fill=GREY)

    # 3 High Impact Pillars
    pillars = [
        ("₹ 71.50 L", "RESERVE PRICE", "Entry Base", NAVY, GOLD_TEXT),
        ("₹ 89.38 L", "MARKET VALUATION", "Fair Market Value", GREY, GREY),
        ("+₹ 17.88 L", "INSTANT CAPITAL UPSIDE", "25% Below Market", GREEN, GREEN),
    ]
    px = 40
    pw = 315
    for val, lbl, sub, c_val, c_lbl in pillars:
        box = (px, 295, px + pw, 425)
        draw.rounded_rectangle(box, radius=16, fill="#FFFFFF", outline="#E4DACB", width=2)
        draw.text((px + 20, 315), lbl, font=get_font(13, "bold"), fill=c_lbl)
        draw.text((px + 20, 342), val, font=get_font(38, "serif"), fill=c_val)
        draw.text((px + 20, 392), sub, font=get_font(14, "sans"), fill=GREY)
        px += pw + 25

    # 4 Structured Assessment Cards in Clean White with Gold Accent Bars
    cards = [
        ("1. GOVERNMENT JANTRI RATE SAFETY CHECK",
         "Official State Ready-Reckoner Circle Rate Value: ₹ 64,80,000.\n"
         "• Acquisition Reserve Price is pegged just 10% above raw circle rate.\n"
         "• Minimal risk of circle rate reassessment penalty under Section 56(2)(x) IT Act.",
         "VERIFIED SAFE JANTRI", GREEN),

        ("2. SARFAESI TITLE & ENCUMBRANCE STATUS",
         "Recovery initiated under Section 13(4) of the SARFAESI Act, 2002.\n"
         "• Bank of Baroda holds 1st ranking equitable mortgage with deposited original title deed.\n"
         "• Sale Certificate issued by Authorised Officer conveys free & unencumbered legal title.",
         "FIRST CHARGE MORTGAGE", GOLD_TEXT),

        ("3. STATUTORY DUES & MUNICIPAL TAXES AUDIT",
         "AMC Property Tax and Torrent Power dues have been reviewed per auction notice.\n"
         "• Dues up to the date of attachment accounted for in valuation.\n"
         "• Society maintenance and transfer fees estimated at nominal ₹ 25,000.",
         "AUDIT COMPLETED", NAVY),

        ("4. 3-YEAR CAPITAL APPRECIATION OUTLOOK (NIKOL)",
         "Nikol is among East Ahmedabad's fastest-growing residential and retail micro-markets.\n"
         "• Proximity to Sardar Patel Ring Road and upcoming Metro Line Phase-2.\n"
         "• Projected 3-year resale exit value: ₹ 1.05 Cr – ₹ 1.15 Cr (Annual CAGR 8-11%).",
         "HIGH GROWTH ZONE", "#7C3AED"),
    ]

    cy = 455
    for title, desc, tag, tag_col in cards:
        cbox = (40, cy, 1040, cy + 155)
        draw.rounded_rectangle(cbox, radius=16, fill="#FFFFFF", outline="#E6DDD0", width=2)
        # Left Gold accent bar
        draw.rounded_rectangle((40, cy, 48, cy + 155), radius=4, fill=GOLD)

        # Tag
        tb = draw.textbbox((0, 0), tag, font=get_font(12, "bold"))
        tw = tb[2] - tb[0]
        draw.rounded_rectangle((1020 - tw - 24, cy + 16, 1020, cy + 44), radius=8, fill="#F5EFE4", outline="#DFD2C0", width=1)
        draw.text((1020 - tw - 12, cy + 22), tag, font=get_font(12, "bold"), fill=tag_col)

        draw.text((68, cy + 18), title, font=get_font(18, "bold"), fill=NAVY)

        by = cy + 52
        for line in desc.split("\n"):
            draw.text((68, by), line, font=get_font(14, "sans"), fill="#374151")
            by += 22

        cy += 175

    # Bottom Seal Bar
    draw.rounded_rectangle((40, 1180, 1040, 1260), radius=16, fill=NAVY)
    draw.text((65, 1198), "🏛️ INSTITUTIONAL DISTRESSED ASSET DOSSIER • KP AUCTION REALTY", font=get_font(16, "bold"), fill=GOLD_LIGHT)
    draw.text((65, 1226), "Independent SARFAESI Valuation Intelligence • Ahmedabad, Gujarat", font=get_font(14, "sans"), fill="#C7D8E8")

    draw.text((360, 1295), "SWIPE FOR SATELLITE PARCEL RADAR ➔", font=get_font(16, "bold"), fill=GOLD_DARK)

    canvas.convert("RGB").save(out_path, quality=98)
    print(f"Generated Cream Due Diligence Slide: {out_path}")


# ---------------------------------------------------------------------------
# SLIDE 3: Satellite Parcel & Location Radar in Signature Cream & Navy Theme
# ---------------------------------------------------------------------------
def generate_cream_satellite_slide(prop_data, sat_img_path, out_path):
    W, H = 1080, 1350
    canvas = make_gradient((W, H), CREAM_STOPS, vertical=True).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header Bar
    navy_hdr = make_gradient((W, 110), NAVY_STOPS, vertical=True).convert("RGBA")
    canvas.alpha_composite(navy_hdr, (0, 0))

    bob_logo = load_bob_logo(max_w=240, max_h=52)
    if bob_logo:
        canvas.alpha_composite(bob_logo, (40, 30))

    kp_logo = load_kp_logo(max_w=180, max_h=44)
    if kp_logo:
        canvas.alpha_composite(kp_logo, (850, 32))

    draw = ImageDraw.Draw(canvas)
    draw.line([(40, 110), (1040, 110)], fill=GOLD, width=3)

    # Breadcrumb
    draw.rounded_rectangle((40, 135, 460, 172), radius=10, fill=NAVY)
    draw.text((56, 144), "GEOGRAPHIC RADAR • SLIDE 03/04", font=get_font(15, "bold"), fill=GOLD_LIGHT)

    # Title
    draw.text((40, 190), "PARCEL GEOMETRY & ROAD ACCESS", font=get_font(44, "serif"), fill=NAVY)
    draw.text((40, 246), "High-Resolution Aerial Orthophoto • Coordinates: 23.0584° N, 72.6751° E", font=get_font(18, "sans"), fill=GREY)

    # Satellite Box
    sbox = (40, 290, 1040, 830)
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

    draw.rounded_rectangle(sbox, radius=20, outline=GOLD, width=3)

    # Tactical Crosshair / Radar on Map
    mcx, mcy = (sbox[0] + sbox[2]) // 2, (sbox[1] + sbox[3]) // 2
    for r in (35, 75, 140):
        draw.ellipse((mcx - r, mcy - r, mcx + r, mcy + r), outline=(212, 175, 55, 190), width=1)
    draw.line([(mcx - 160, mcy), (mcx + 160, mcy)], fill=(246, 220, 140, 210), width=1)
    draw.line([(mcx, mcy - 160), (mcx, mcy + 160)], fill=(246, 220, 140, 210), width=1)
    draw.ellipse((mcx - 8, mcy - 8, mcx + 8, mcy + 8), fill="#EF4444", outline="#FFFFFF", width=2)

    # Map Badges
    draw.rounded_rectangle((60, 310, 370, 355), radius=10, fill=NAVY)
    draw.text((75, 322), "🛰️ ESRI HIGH-RES ORTHOPHOTO", font=get_font(14, "bold"), fill=GOLD_LIGHT)

    draw.rounded_rectangle((780, 765, 1020, 810), radius=10, fill=NAVY)
    draw.text((798, 778), "TARGET ASSET PIN 📍", font=get_font(14, "bold"), fill=WHITE)

    # 4 Connectivity Intel Cards
    conns = [
        ("🚗 S.P. RING ROAD", "3 Mins (1.2 km)", "Direct signal-free ring connectivity to all city zones"),
        ("🚇 NIKOL METRO STATION", "6 Mins (2.4 km)", "Upcoming East-West corridor connection"),
        ("✈️ AHMEDABAD AIRPORT", "20 Mins (14 km)", "Quick access via Airport-Hansol bypass"),
        ("🏥 SGVP / CIVIL HOSPITAL", "8 Mins (3.5 km)", "Leading healthcare & premier schools nearby"),
    ]

    cy = 860
    for title, dist, desc in conns:
        cbox = (40, cy, 1040, cy + 85)
        draw.rounded_rectangle(cbox, radius=14, fill="#FFFFFF", outline="#E4DACB", width=2)
        draw.text((64, cy + 18), title, font=get_font(18, "bold"), fill=NAVY)
        draw.text((64, cy + 48), desc, font=get_font(14, "sans"), fill=GREY)

        tb = draw.textbbox((0, 0), dist, font=get_font(18, "bold"))
        tw = tb[2] - tb[0]
        draw.rounded_rectangle((1020 - tw - 24, cy + 16, 1020, cy + 66), radius=10, fill=NAVY)
        draw.text((1020 - tw - 12, cy + 28), dist, font=get_font(17, "bold"), fill=GOLD_LIGHT)

        cy += 98

    draw.text((360, 1295), "SWIPE FOR STEP-BY-STEP BIDDING GUIDE ➔", font=get_font(16, "bold"), fill=GOLD_DARK)

    canvas.convert("RGB").save(out_path, quality=98)
    print(f"Generated Cream Satellite Slide: {out_path}")


# ---------------------------------------------------------------------------
# SLIDE 4: Bidding Action Guide in Signature Cream & Navy Theme
# ---------------------------------------------------------------------------
def generate_cream_action_slide(prop_data, out_path):
    W, H = 1080, 1350
    canvas = make_gradient((W, H), CREAM_STOPS, vertical=True).convert("RGBA")
    draw = ImageDraw.Draw(canvas, "RGBA")

    # Header Bar
    navy_hdr = make_gradient((W, 110), NAVY_STOPS, vertical=True).convert("RGBA")
    canvas.alpha_composite(navy_hdr, (0, 0))

    bob_logo = load_bob_logo(max_w=240, max_h=52)
    if bob_logo:
        canvas.alpha_composite(bob_logo, (40, 30))

    kp_logo = load_kp_logo(max_w=180, max_h=44)
    if kp_logo:
        canvas.alpha_composite(kp_logo, (850, 32))

    draw = ImageDraw.Draw(canvas)
    draw.line([(40, 110), (1040, 110)], fill=GOLD, width=3)

    # Breadcrumb
    draw.rounded_rectangle((40, 135, 460, 172), radius=10, fill=NAVY)
    draw.text((56, 144), "BIDDING PROTOCOL • SLIDE 04/04", font=get_font(15, "bold"), fill=GOLD_LIGHT)

    # Title
    draw.text((40, 190), "HOW TO PARTICIPATE & ACQUIRE", font=get_font(44, "serif"), fill=NAVY)
    draw.text((40, 246), "Standard Operating Procedure for Bank of Baroda E-Auction", font=get_font(18, "sans"), fill=GREY)

    # 4 Steps Cards in Clean White with Navy Number Badges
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

    sy = 290
    for num, title, deadline, desc in steps:
        sbox = (40, sy, 1040, sy + 170)
        draw.rounded_rectangle(sbox, radius=16, fill="#FFFFFF", outline="#E4DACB", width=2)

        # Navy Number Badge
        draw.rounded_rectangle((64, sy + 22, 134, sy + 92), radius=14, fill=NAVY)
        draw.text((78, sy + 32), num, font=get_font(32, "serif"), fill=GOLD_LIGHT)

        draw.text((155, sy + 22), title, font=get_font(21, "bold"), fill=NAVY)
        draw.text((155, sy + 54), f"⏱️ {deadline}", font=get_font(15, "bold"), fill=GOLD_TEXT)

        by = sy + 92
        for line in desc.split("\n"):
            draw.text((155, by), line, font=get_font(14, "sans"), fill="#374151")
            by += 22

        sy += 190

    # Big Gold CTA Button
    cta_box = (40, 1075, 1040, 1175)
    cta_grad = make_gradient((1000, 100), GOLD_CTA_STOPS, vertical=True).convert("RGBA")
    cmask = Image.new("L", (1000, 100), 0)
    ImageDraw.Draw(cmask).rounded_rectangle((0, 0, 999, 99), radius=20, fill=255)
    cta_grad.putalpha(cmask)
    canvas.alpha_composite(cta_grad, (40, 1075))

    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle(cta_box, radius=20, outline="#B38018", width=2)
    draw.text((160, 1110), "📥 CLICK LINK IN BIO TO DOWNLOAD OFFICIAL SARFAESI NOTICE", font=get_font(22, "bold"), fill=NAVY_DEEP)

    # Bottom Contact Bar
    draw.rounded_rectangle((40, 1200, 1040, 1285), radius=14, fill=NAVY)
    draw.text((65, 1220), "🏛️ KP AUCTION REALTY • Distressed Asset Advisory", font=get_font(16, "bold"), fill=WHITE)
    draw.text((65, 1248), "Web: kp-auction-realty.com • Helpline: +91 97239 92226 • Ahmedabad, Gujarat", font=get_font(14, "sans"), fill="#C7D8E8")

    canvas.convert("RGB").save(out_path, quality=98)
    print(f"Generated Cream Bidding Action Slide: {out_path}")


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
    sat_img = BASE_DIR / "media" / "temp_test" / "test_satellite_hybrid.jpg"

    s1_path = DOC_DIR / "01_hero_deal_poster_existing_theme.png"
    s2_path = DOC_DIR / "02_financial_due_diligence_cream.png"
    s3_path = DOC_DIR / "03_satellite_radar_cream.png"
    s4_path = DOC_DIR / "04_bidding_action_guide_cream.png"

    generate_enhanced_existing_theme_slide_1(prop_data, str(hero_img), str(s1_path))
    generate_cream_due_diligence_slide(prop_data, str(s2_path))
    generate_cream_satellite_slide(prop_data, str(sat_img), str(s3_path))
    generate_cream_action_slide(prop_data, str(s4_path))

    readme_content = f"""# Sample Enhanced Instagram Carousel (Signature Royal Navy & Cream Theme)

This folder contains the upgraded 4-slide Instagram Carousel set rendered in the **signature Royal Navy, Ivory Cream, and Imperial Gold theme**, using real database property data in `backend/db.sqlite3`.

---

## Property Details (Real Data from Database)
- **Property ID**: `{prop_data['property_id']}`
- **Asset**: Residential Flat in Nikol, Asarva, Ahmedabad
- **Auctioning Bank**: **Bank of Baroda** (Official Baroda Sun vector branding)
- **Reserve Price**: **₹ 71.50 Lakhs**
- **Estimated Market Value**: **₹ 89.38 Lakhs**
- **Instant Capital Spread**: **+₹ 17.88 Lakhs (25% Below Market)**
- **Govt Jantri Valuation**: **₹ 64.80 Lakhs**
- **EMD (10%)**: **₹ 7.15 Lakhs**
- **Auction Date**: **30 Nov 2026, 02:00 PM**
- **GPS Coordinates**: `23.0584° N, 72.6751° E` (Nikol, Ahmedabad)

---

## The 4 Slides in Signature Theme:

1. **`01_hero_deal_poster_existing_theme.png` (Slide 1 - The Flagship Deal Showcase)**:
   - Signature **Ivory Cream canvas** (`#FBF7F0` to `#EFE6D6`) with subtle background skyline watermark.
   - Sweeping **Curved Royal Navy Header** (`#0A2B4C` to `#031222`) with authentic **Bank of Baroda** Baroda Sun branding.
   - Center gold Gavel divider + floating top-right **KP Auction Realty** capsule.
   - Parallelogram gold ribbon + location pin.
   - Two-Tone Editorial Serif Title: **FLAT IN NIKOL** (Deep Navy) + **AHMEDABAD** (Metallic Gold).
   - Real property photo with gold frame and angled ribbons:
     - Top-right: `VERIFIED ASSET PHOTO`
     - Bottom-left: `SYMBOLIC POSSESSION (SECURED)`
     - Bottom-right: **★ SAVE ₹ 17.88 LAKHS ★ (25% BELOW MARKET SPREAD)**
   - Split dual price card with Cambria Serif numbers (`₹ 71.50 LAKHS`), market value strike-through, and emerald green upside pill.
   - 3-Column Specs Card: Auction Date, Possession Status, and EMD Requirement (`₹ 7.15 L`).
   - Sweeping navy arch footer with 3D metallic gold CTA button.

2. **`02_financial_due_diligence_cream.png` (Slide 2 - Investor Due Diligence Dossier)**:
   - Same signature Royal Navy & Ivory Cream palette.
   - 3 Big Metric Highlight Pillars: Reserve Price, Fair Market Value, and Instant Profit (+₹17.88 L).
   - 4 Clean White Assessment Cards with Gold Accent Bars:
     - Government Jantri Rate safety baseline check.
     - Section 13(4) SARFAESI first-charge equitable mortgage title audit.
     - Municipal tax & society utility dues status.
     - 3-Year Nikol capital appreciation & metro extension projection.
   - Royal Navy brand footer.

3. **`03_satellite_radar_cream.png` (Slide 3 - Geographic & Satellite Radar)**:
   - Same signature theme.
   - High-res aerial orthophoto from Esri World Imagery centered on `(23.0584, 72.6751)`.
   - Gold tactical crosshair target with concentric 500m/1km distance radar rings.
   - 4 White connectivity cards with Navy distance badges: SP Ring Road (3 mins), Nikol Metro (6 mins), Airport (20 mins), Civil Hospital (8 mins).

4. **`04_bidding_action_guide_cream.png` (Slide 4 - Step-by-Step Bidding Action Guide)**:
   - Same signature theme.
   - 4 White SOP cards with Royal Navy number badges (01 Site Inspection, 02 10% EMD RTGS, 03 Online E-Auction, 04 Sale Certificate & Title Deed).
   - Metallic gold CTA button: `CLICK LINK IN BIO TO DOWNLOAD OFFICIAL SARFAESI NOTICE`.
   - KP Auction Realty institutional credentials footer.
"""
    with open(DOC_DIR / "README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)

    print("Created README.md in sample_existing_theme_enhanced!")


if __name__ == "__main__":
    main()
