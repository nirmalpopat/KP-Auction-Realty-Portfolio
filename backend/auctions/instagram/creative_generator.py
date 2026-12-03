import math
import os
import re
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont


def find_font(candidates):
    for candidate in candidates:
        if Path(candidate).exists():
            return candidate
    return None


FONT_SANS = find_font([
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/arial.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "DejaVuSans.ttf",
])
FONT_SANS_SEMIBOLD = find_font([
    "C:/Windows/Fonts/seguisb.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
])
FONT_SANS_BOLD = find_font([
    "C:/Windows/Fonts/segoeuib.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "DejaVuSans-Bold.ttf",
])
# Cambria Bold: luxury chiseled editorial serif WITH strict uniform lining numerals & native ₹ glyph
FONT_SERIF_BOLD = find_font([
    "C:/Windows/Fonts/cambriab.ttf",
    "C:/Windows/Fonts/timesbd.ttf",
    "C:/Windows/Fonts/georgiab.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "DejaVuSerif-Bold.ttf",
])
FONT_SERIF_TITLE = find_font([
    "C:/Windows/Fonts/cambriab.ttf",
    "C:/Windows/Fonts/georgiab.ttf",
    "C:/Windows/Fonts/timesbd.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
    "DejaVuSerif-Bold.ttf",
])

FONT_SANS_SEMIBOLD = FONT_SANS_SEMIBOLD or FONT_SANS_BOLD or FONT_SANS
FONT_SANS_BOLD = FONT_SANS_BOLD or FONT_SANS
FONT_SERIF_BOLD = FONT_SERIF_BOLD or FONT_SANS_BOLD
FONT_SERIF_TITLE = FONT_SERIF_TITLE or FONT_SERIF_BOLD

BANK_LOGOS_DIR = Path(__file__).resolve().parent / "bank_logos"


def clean_bank_display_name(bank_raw, max_chars=24):
    """
    Cleans noisy, long legal SARFAESI/Court/DRT/Trustee bank strings into crisp,
    official entity names that fit comfortably in the header ribbon banner.
    """
    if not bank_raw:
        return "Nationalised Bank"
    b = str(bank_raw).strip()
    b = b.split("/")[0].strip()
    b = b.split("(")[0].strip()

    # Bankruptcy Trustee / Insolvency Resolution Professional / Liquidator
    if re.search(r"\b(bankruptcy|trustee|insolvency|liquidator|resolution\s*professional|irp|rp)\b", b, re.I):
        return "Bankruptcy Trustee"

    # Debt Recovery Tribunal (DRT)
    if re.search(r"\b(drt|debt\s*recovery\s*tribunal|recovery\s*officer)\b", b, re.I):
        return "DRT Court Auction"

    # High Court / Official Liquidator
    if re.search(r"\b(high\s*court|court\s*auction|official\s*liquidator)\b", b, re.I):
        return "Court Auction"

    # Strip administrative legal titles
    b = re.sub(r"^(?:the\s+)?(?:authorized\s+officer|authorised\s+officer|branch\s+manager|recovery\s+officer)[,\s:]+", "", b, flags=re.I)
    b = re.sub(r"^(?:office\s+of\s+(?:the\s+)?)[,\s:]+", "", b, flags=re.I)
    b = re.sub(r"\s+(?:ltd\.?|limited|bank\s+limited|banking\s+corp|corporation)\b", "", b, flags=re.I)
    b = b.strip()

    replacements = [
        (r"State Bank of India", "State Bank of India"),
        (r"Bank of Baroda", "Bank of Baroda"),
        (r"Punjab National Bank", "Punjab National Bank"),
        (r"Tata Capital Housing.*", "Tata Capital Housing"),
        (r"HDFC Bank.*", "HDFC Bank"),
        (r"ICICI Bank.*", "ICICI Bank"),
        (r"Kotak Mahindra.*", "Kotak Mahindra"),
        (r"Edelweiss Asset Reconstruction.*", "Edelweiss ARC"),
        (r"Asset Reconstruction Company.*", "ARC Auction"),
    ]
    for pat, rep in replacements:
        if re.search(pat, b, re.I):
            b = rep
            break

    if len(b) > max_chars:
        b = b[:max_chars - 1].rstrip() + "…"
    return b


def get_font(size, kind="regular"):
    path = {
        "regular": FONT_SANS,
        "semibold": FONT_SANS_SEMIBOLD,
        "bold": FONT_SANS_BOLD,
        "serif": FONT_SERIF_BOLD,
        "title": FONT_SERIF_TITLE,
    }.get(kind, FONT_SANS)
    return ImageFont.truetype(path, max(8, int(round(size))))


def fit_crop(source, target_size, focus=(0.5, 0.45)):
    tw, th = target_size
    sw, sh = source.size
    scale = max(tw / sw, th / sh)
    nw, nh = max(tw, int(round(sw * scale))), max(th, int(round(sh * scale)))
    source = source.resize((nw, nh), Image.Resampling.LANCZOS)
    max_left = max(0, nw - tw)
    max_top = max(0, nh - th)
    left = int(max_left * focus[0])
    top = int(max_top * focus[1])
    return source.crop((left, top, left + tw, top + th))


def paste_rounded_photo(base, source, box, radius=24):
    x1, y1, x2, y2 = box
    size = (x2 - x1, y2 - y1)
    photo = fit_crop(source, size)
    mask = Image.new("L", size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    base.paste(photo, (x1, y1), mask)


def format_inr(val):
    try:
        amount = float(val)
        if amount >= 10000000:
            return f"₹ {amount / 10000000:.2f} Cr"
        elif amount >= 100000:
            return f"₹ {amount / 100000:.2f} LAKHS"
        elif amount > 0:
            return f"₹ {amount:,.0f}"
        return "Price on Request"
    except Exception:
        return str(val)


def format_auction_date(raw_date):
    if not raw_date:
        return "Upcoming"
    token = str(raw_date).strip().split()[0]
    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%Y/%m/%d"):
        try:
            dt = datetime.strptime(token, fmt)
            return dt.strftime("%d %b %Y")
        except ValueError:
            continue
    return str(raw_date).strip()[:14]


def _resolve_kp_logo_path(explicit_logo_path=None):
    if explicit_logo_path is False:
        return None
    here = Path(__file__).resolve()
    project_root = here.parents[3]
    candidates = []
    if explicit_logo_path:
        candidates.append(Path(explicit_logo_path))
    candidates.extend([
        project_root / "frontend" / "public" / "kp_logo.png",
        project_root / "branding" / "kp_logo_transparent.png",
        Path("branding/kp_logo_transparent.png"),
        Path("frontend/public/kp_logo.png"),
        Path("repo/frontend/public/kp_logo.png"),
    ])
    for path in candidates:
        if path.exists():
            return path
    return None


def _load_clean_logo(logo_path):
    """Loads logo PNG, feathers out solid white studio backdrop if opaque, and trims margins."""
    img = Image.open(logo_path).convert("RGBA")
    arr = np.array(img, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    if np.mean(a > 240) > 0.90:
        min_ch = np.minimum(np.minimum(r, g), b)
        sat = np.maximum(np.maximum(r, g), b) - min_ch
        bg_mask = (min_ch > 242) & (sat < 14)
        soft_mask = (min_ch > 224) & (min_ch <= 242) & (sat < 18)
        new_a = a.copy()
        new_a[bg_mask] = 0.0
        new_a[soft_mask] = new_a[soft_mask] * np.clip((242.0 - min_ch[soft_mask]) / 18.0, 0.0, 1.0)
        arr[:, :, 3] = new_a
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    return img


def _load_official_bob_logo_for_dark_bg():
    """
    Loads the official Bank of Baroda logo (bank_of_baroda.png), trims off the legacy
    Vijaya/Dena bottom strip, preserves the official orange multi-ray Baroda Sun 'B' mark,
    and renders the official bilingual wordmark ('बैंक ऑफ़ बड़ौदा / Bank of Baroda') in
    crisp pure white for dark navy headers (matching the flagship reference exactly).
    """
    bob_path = BANK_LOGOS_DIR / "bank_of_baroda.png"
    if not bob_path.exists():
        return None
    img = Image.open(bob_path).convert("RGBA")
    w, h = img.size
    # Crop above the thin blue divider + Vijaya/Dena sub-banner (top ~69.5% of 960x394)
    img = img.crop((0, 0, w, int(h * 0.695)))
    arr = np.array(img, dtype=np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]

    # Remove white background cleanly (bank_of_baroda.png has white backdrop)
    min_ch = np.minimum(np.minimum(r, g), b)
    sat = np.maximum(np.maximum(r, g), b) - min_ch
    if np.mean(a > 240) > 0.85:
        bg_mask = (min_ch > 235) & (sat < 22)
        soft_mask = (min_ch > 195) & (min_ch <= 235) & (sat < 35)
        new_a = a.copy()
        new_a[bg_mask] = 0.0
        new_a[soft_mask] = new_a[soft_mask] * np.clip((235.0 - min_ch[soft_mask]) / 40.0, 0.0, 1.0)
        arr[:, :, 3] = new_a

    # Split point between Baroda Sun emblem (left ~32%) and bilingual wordmark (right ~68%)
    split_x = int(w * 0.325)
    # Convert right-side bilingual wordmark pixels to pure crisp white while preserving alpha
    wordmark_alpha = arr[:, split_x:, 3]
    wm_fg = wordmark_alpha > 10
    arr[:, split_x:, 0][wm_fg] = 255.0
    arr[:, split_x:, 1][wm_fg] = 255.0
    arr[:, split_x:, 2][wm_fg] = 255.0

    # Deepen/saturate the vermilion Baroda Sun slightly so it glows richly on dark navy
    sun_fg = arr[:, :split_x, 3] > 20
    arr[:, :split_x, 0][sun_fg] = np.clip(arr[:, :split_x, 0][sun_fg] * 1.04, 0, 255)
    arr[:, :split_x, 1][sun_fg] = np.clip(arr[:, :split_x, 1][sun_fg] * 0.94, 0, 255)

    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    return out


def _match_official_bank_logo(bank_lower):
    """Returns (logo_type, path_or_None) for real official bank logos in bank_logos/."""
    if "baroda" in bank_lower:
        p = BANK_LOGOS_DIR / "bank_of_baroda.png"
        return ("bob_dark", p if p.exists() else None)
    if "sbi" in bank_lower or "state bank" in bank_lower:
        p = BANK_LOGOS_DIR / "sbi.png"
        return ("sbi_mark", p if p.exists() else None)

    pill_map = [
        ("icici", "icici.png"),
        ("hdfc", "hdfc.png"),
        ("axis", "axis.png"),
        ("punjab national", "pnb.png"),
        ("pnb", "pnb.png"),
        ("canara", "canara.png"),
        ("union bank", "union_bank.png"),
        ("maharashtra", "bank_of_maharashtra.png"),
    ]
    for kw, fname in pill_map:
        if kw in bank_lower:
            p = BANK_LOGOS_DIR / fname
            if p.exists():
                return ("pill_logo", p)
    return ("generic", None)


def clean_title_tokens(raw_title, city="Ahmedabad"):
    """
    Cleans raw bank portal titles into a clean two-tone editorial split (navy_part, gold_part, location).
    Never truncates words mid-way and always preserves full city names.
    """
    if not raw_title:
        c = city or "Ahmedabad"
        return "Prime", "Property", f"{c}, Gujarat"

    t = raw_title.strip()

    prefixes = [
        r"^flat\s+in,\s*(in\s+)?",
        r"^house\s+of,\s*(individual\s+house\s+in\s+)?",
        r"^shop\s+in,\s*(in\s+)?",
        r"^office\s+in,\s*(in\s+)?",
        r"^plot\s+in,\s*(in\s+)?",
        r"^flat\s+no\.?\s*[^,]+,\s*",
        r"^shop\s+no\.?\s*[^,]+,\s*",
        r"^office\s+no\.?\s*[^,]+,\s*",
        r"^showroom\s+no\.?\s*[^,]+,\s*",
        r"^bungalow\s+no\.?\s*[^,]+,\s*",
        r"^tenament\s+no\.?\s*[^,]+,\s*",
        r"^godown\s+no\.?\s*[^,]+,\s*",
        r"^plot\s+no\.?\s*[^,]+,\s*",
        r"^house\s+no\.?\s*[^,]+,\s*",
        r"^shed\s+no\.?\s*[^,]+,\s*",
        r"^unit\s+no\.?\s*[^,]+,\s*",
        r"^\d+(?:st|nd|rd|th)?\s+floor,?\s*",
        r"^ground\s+floor,?\s*",
        r"^(?:[\d\.,]+\s*)?(?:sq\.?\s*)?(?:mtrs?|meters?|ft|feet|yards?)\.?\s+(?:in|of|at)\s+",
    ]
    for p in prefixes:
        t = re.sub(p, "", t, flags=re.IGNORECASE).strip()

    t = re.sub(r"^(?:1st|2nd|3rd|4th|5th|\d+th)\s+floor,?\s*", "", t, flags=re.IGNORECASE).strip()
    t = re.sub(r"\(?\s*(?:survey|block|fp|tps|op|rev\.?\s*survey)\s+no\.?[^,\)]*[\),]", "", t, flags=re.IGNORECASE).strip()

    parts = [p.strip() for p in t.split(",") if p.strip()]
    if not parts:
        parts = [raw_title.strip()]

    project = parts[0]
    if "(" in project and ")" not in project:
        project = project.split("(")[0].strip()

    words = project.split()
    if len(words) >= 4:
        mid = len(words) // 2
        l1 = " ".join(words[:mid])
        l2 = " ".join(words[mid:])
    elif len(words) == 3:
        l1 = " ".join(words[:2])
        l2 = words[2]
    elif len(words) == 2:
        l1 = words[0]
        l2 = words[1]
    else:
        l1 = words[0] if words else "Prime"
        l2 = "Property"

    loc_parts = parts[1:]
    clean_loc = []
    for lp in loc_parts:
        if "(" in lp and ")" not in lp:
            lp = lp.split("(")[0].strip()
        if lp and lp.lower() not in [c.lower() for c in clean_loc]:
            clean_loc.append(lp)

    city_clean = (city or "Ahmedabad").strip().capitalize()
    if not clean_loc:
        location_str = f"{city_clean}, Gujarat"
    else:
        has_city = any(city_clean.lower() in x.lower() for x in clean_loc)
        if not has_city:
            clean_loc.append(city_clean)
        if not any("gujarat" in x.lower() for x in clean_loc):
            clean_loc.append("Gujarat")
        location_str = ", ".join(clean_loc[:3])

    return l1, l2, location_str


# ---------------------------------------------------------------------------
# High-Finishing Gradient, Shadow & Vector Compositing Helpers (NumPy + PIL)
# ---------------------------------------------------------------------------

def _hex_to_rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _make_linear_gradient(size, stops, vertical=True):
    w, h = size
    length = h if vertical else w
    t = np.linspace(0.0, 1.0, max(1, length), dtype=np.float32)
    positions = np.array([s[0] for s in stops], dtype=np.float32)
    colors = np.array([_hex_to_rgb(s[1]) for s in stops], dtype=np.float32)
    out = np.zeros((length, 3), dtype=np.float32)
    for c in range(3):
        out[:, c] = np.interp(t, positions, colors[:, c])
    if vertical:
        grid = np.repeat(out[:, None, :], w, axis=1)
    else:
        grid = np.repeat(out[None, :, :], h, axis=0)
    return Image.fromarray(np.clip(grid, 0, 255).astype(np.uint8), "RGB")


def _make_diagonal_gradient(size, c_start, c_end):
    w, h = size
    y = np.linspace(0.0, 1.0, max(1, h), dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, max(1, w), dtype=np.float32)[None, :]
    t = np.clip(0.55 * x + 0.45 * y, 0.0, 1.0)[:, :, None]
    c0 = np.array(_hex_to_rgb(c_start), dtype=np.float32)
    c1 = np.array(_hex_to_rgb(c_end), dtype=np.float32)
    grid = c0 * (1.0 - t) + c1 * t
    return Image.fromarray(np.clip(grid, 0, 255).astype(np.uint8), "RGB")


def _draw_drop_shadow(base_rgba, box, radius, offset=(0, 10), blur=22, color=(6, 22, 40, 52)):
    x1, y1, x2, y2 = box
    pad = blur * 2 + max(abs(offset[0]), abs(offset[1])) + 8
    sw = (x2 - x1) + pad * 2
    sh = (y2 - y1) + pad * 2
    layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        (pad + offset[0], pad + offset[1], pad + (x2 - x1) + offset[0], pad + (y2 - y1) + offset[1]),
        radius=radius,
        fill=color,
    )
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    base_rgba.alpha_composite(layer, (x1 - pad, y1 - pad))


def _paste_gradient_rounded(base_rgba, box, radius, stops, vertical=True, outline=None, outline_width=0):
    x1, y1, x2, y2 = box
    w, h = x2 - x1, y2 - y1
    grad = _make_linear_gradient((w, h), stops, vertical=vertical).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=255)
    grad.putalpha(mask)
    base_rgba.alpha_composite(grad, (x1, y1))

    if outline and outline_width > 0:
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(ov).rounded_rectangle(
            (0, 0, w - 1, h - 1), radius=radius, outline=outline, width=outline_width
        )
        base_rgba.alpha_composite(ov, (x1, y1))


def _paste_gradient_polygon(base_rgba, points, stops, vertical=False):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    min_x, max_x = int(min(xs)), int(max(xs))
    min_y, max_y = int(min(ys)), int(max(ys))
    w, h = max(1, max_x - min_x + 1), max(1, max_y - min_y + 1)
    grad = _make_linear_gradient((w, h), stops, vertical=vertical).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    local_pts = [(p[0] - min_x, p[1] - min_y) for p in points]
    ImageDraw.Draw(mask).polygon(local_pts, fill=255)
    grad.putalpha(mask)
    base_rgba.alpha_composite(grad, (min_x, min_y))


def _enhance_architectural_photo(img):
    out = ImageEnhance.Contrast(img).enhance(1.06)
    out = ImageEnhance.Color(out).enhance(1.08)
    out = ImageEnhance.Sharpness(out).enhance(1.16)
    return out


def _draw_faint_skyline_watermark(canvas, sc):
    """Subtle low-opacity architectural tower watermark in the upper-right cream area."""
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    tint = (195, 184, 166, 46)
    win = (248, 243, 233, 54)

    d.polygon([
        (sc(942), sc(148)), (sc(1042), sc(116)),
        (sc(1042), sc(312)), (sc(942), sc(312)),
    ], fill=tint)
    for row in range(10):
        ry = 148 + row * 15
        d.line([(sc(952), sc(ry + 10)), (sc(1032), sc(ry - 14))], fill=win, width=sc(4))

    d.polygon([
        (sc(882), sc(188)), (sc(938), sc(168)),
        (sc(938), sc(312)), (sc(882), sc(312)),
    ], fill=(195, 184, 166, 32))
    for row in range(7):
        ry = 196 + row * 15
        d.line([(sc(890), sc(ry + 6)), (sc(930), sc(ry - 8))], fill=win, width=sc(3))

    arr = np.array(layer, dtype=np.float32)
    h = canvas.size[1]
    fade = np.ones((h, 1), dtype=np.float32)
    y0, y1 = sc(240), sc(320)
    fade[y0:y1, 0] = np.linspace(1.0, 0.0, y1 - y0)
    fade[y1:, 0] = 0.0
    arr[:, :, 3] *= fade
    canvas.alpha_composite(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA"))


def generate_feed_post(prop, output_path, logo_path=None):
    """
    Hybrid 2x Vector/Photo + 1x Native FreeType Text renderer for 1080x1350 (4:5) auction posters:
    - All geometry, curves, gradients, shadows, vector icons, and photos are composited at 2x
      (2160x2700) and downsampled via LANCZOS for silky-smooth anti-aliasing.
    - All text is rendered directly onto the final 1080x1350 canvas at native 1:1 FreeType hinting
      so small and medium typography stays 100% razor-sharp with zero downsampling blur.
    - Real official high-res bank logos (Bank of Baroda with authentic Baroda Sun + bilingual
      wordmark, SBI, ICICI, HDFC, Axis, PNB, Canara, Union Bank, Bank of Maharashtra) loaded
      from bank_logos/.
    """
    W, H = 1080, 1350
    S = 2  # 2x supersampling for shapes, icons, curves, gradients & shadows
    SW, SH = W * S, H * S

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

    # ==================================================================
    # PASS 1: 2x SUPERSAMPLED VECTOR, PHOTO, GRADIENT & ICON LAYER
    # ==================================================================
    canvas2x = _make_linear_gradient((SW, SH), CREAM_STOPS, vertical=True).convert("RGBA")
    draw2x = ImageDraw.Draw(canvas2x)

    def sc(v):
        return int(round(v * S))

    def sbox(box):
        return (sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3]))

    def line2x(points, fill, width=2):
        draw2x.line([(sc(px), sc(py)) for px, py in points], fill=fill, width=max(1, sc(width)), joint="curve")

    # Pre-measure dynamic text widths using native 1x metrics (for exact badge/ribbon sizing)
    _meas_draw = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    def fit_text_1x(text, max_w, init_size=56, min_size=14, kind="serif"):
        sz = init_size
        while sz > min_size:
            ft = get_font(sz, kind)
            bb = _meas_draw.textbbox((0, 0), str(text), font=ft)
            if (bb[2] - bb[0]) <= max_w:
                return ft, sz
            sz -= 1
        return get_font(min_size, kind), min_size

    def fit_text_with_truncation(text, max_w, init_size=56, min_size=14, kind="serif"):
        """
        Dynamically fits font down to min_size, and if still exceeding max_w,
        gracefully truncates with ellipsis ('…') so text NEVER overflows or collides.
        """
        sz = init_size
        while sz > min_size:
            ft = get_font(sz, kind)
            bb = _meas_draw.textbbox((0, 0), str(text), font=ft)
            if (bb[2] - bb[0]) <= max_w:
                return ft, str(text)
            sz -= 1

        t_str = str(text).strip()
        ft_min = get_font(min_size, kind)
        bb = _meas_draw.textbbox((0, 0), t_str, font=ft_min)
        if (bb[2] - bb[0]) <= max_w:
            return ft_min, t_str

        while len(t_str) > 2:
            t_str = t_str[:-1].rstrip()
            bb = _meas_draw.textbbox((0, 0), t_str + "…", font=ft_min)
            if (bb[2] - bb[0]) <= max_w:
                return ft_min, t_str + "…"
        return ft_min, t_str

    # 2x Vector Icon Helpers
    def icon_gavel(cx, cy, scale=0.88, color=GOLD_LIGHT):
        x, y = sc(cx), sc(cy)
        k = scale * S
        draw2x.line((x - 18 * k, y + 17 * k, x + 6 * k, y - 7 * k), fill=color, width=max(2, int(6 * k)))
        draw2x.line((x - 5 * k, y - 20 * k, x + 19 * k, y + 4 * k), fill=color, width=max(3, int(12 * k)))
        draw2x.line((x - 10 * k, y - 14 * k, x + 2 * k, y - 26 * k), fill=color, width=max(3, int(7 * k)))
        draw2x.line((x + 12 * k, y + 8 * k, x + 24 * k, y - 4 * k), fill=color, width=max(3, int(7 * k)))
        b1_y0, b1_y1 = int(round(y + 16 * k)), int(round(y + 22 * k))
        draw2x.rounded_rectangle(
            (int(round(x - 2 * k)), b1_y0, int(round(x + 26 * k)), b1_y1),
            radius=max(1, min(int(2.5 * k), (b1_y1 - b1_y0) // 2 - 1)),
            fill=color,
        )
        b2_y0, b2_y1 = int(round(y + 23.5 * k)), int(round(y + 29.5 * k))
        draw2x.rounded_rectangle(
            (int(round(x - 7 * k)), b2_y0, int(round(x + 31 * k)), b2_y1),
            radius=max(1, min(int(2.5 * k), (b2_y1 - b2_y0) // 2 - 1)),
            fill=color,
        )

    def icon_pin(cx, cy, color=GOLD_DARK, hole_fill="#F7F1E5", scale=1.0):
        x, y = sc(cx), sc(cy)
        k = scale * S
        r = 11.5 * k
        draw2x.ellipse((x - r, y - 15 * k, x + r, y + 8 * k), fill=color)
        draw2x.polygon([(x - 10 * k, y + 1 * k), (x + 10 * k, y + 1 * k), (x, y + 20 * k)], fill=color)
        ir = 4.6 * k
        draw2x.ellipse((x - ir, y - 8 * k, x + ir, y + 1.2 * k), fill=hole_fill)

    def icon_trend_up_chunky(cx, cy, color=GOLD_LIGHT):
        """Bold chunky upward zigzag arrow matching the reference green upside pill."""
        x, y = sc(cx), sc(cy)
        pts = [
            (x - sc(21), y + sc(14)),
            (x - sc(6), y - sc(2)),
            (x + sc(2), y + sc(5)),
            (x + sc(17), y - sc(11)),
        ]
        draw2x.line(pts, fill=color, width=sc(6.2), joint="curve")
        draw2x.polygon([
            (x + sc(22), y - sc(16)),
            (x + sc(6), y - sc(13)),
            (x + sc(19), y - sc(1)),
        ], fill=color)

    def icon_calendar(cx, cy, color=GOLD_DARK):
        x, y = sc(cx), sc(cy)
        draw2x.rounded_rectangle((x - sc(17), y - sc(14), x + sc(17), y + sc(17)), radius=sc(4.5), outline=color, width=sc(2.8))
        draw2x.line([(x - sc(17), y - sc(4)), (x + sc(17), y - sc(4))], fill=color, width=sc(2.5))
        draw2x.line([(x - sc(8.5), y - sc(20)), (x - sc(8.5), y - sc(11))], fill=color, width=sc(3.0))
        draw2x.line([(x + sc(8.5), y - sc(20)), (x + sc(8.5), y - sc(11))], fill=color, width=sc(3.0))
        for dx in (-8, 0, 8):
            for dy in (3, 10):
                draw2x.ellipse((x + sc(dx - 2), y + sc(dy - 2), x + sc(dx + 2), y + sc(dy + 2)), fill=color)

    def icon_key(cx, cy, color=GOLD_DARK):
        x, y = sc(cx), sc(cy)
        draw2x.ellipse((x - sc(17), y - sc(13), x + sc(3), y + sc(7)), outline=color, width=sc(3.0))
        draw2x.ellipse((x - sc(11), y - sc(7), x - sc(3), y + sc(1)), outline=color, width=sc(2.2))
        draw2x.line([(x + sc(1), y + sc(4)), (x + sc(17), y + sc(18))], fill=color, width=sc(3.2))
        draw2x.line([(x + sc(10), y + sc(12)), (x + sc(16), y + sc(6))], fill=color, width=sc(2.8))
        draw2x.line([(x + sc(15), y + sc(16)), (x + sc(21), y + sc(10))], fill=color, width=sc(2.8))

    def icon_building(cx, cy, color=GOLD_DARK, scale=1.0):
        x, y = sc(cx), sc(cy)
        k = scale * S
        draw2x.rounded_rectangle((x - 10 * k, y - 18 * k, x + 10 * k, y + 18 * k), radius=int(2 * k), outline=color, width=max(2, int(2.6 * k)))
        draw2x.rectangle((x - 18 * k, y - 7 * k, x - 10 * k, y + 18 * k), outline=color, width=max(2, int(2.4 * k)))
        draw2x.rectangle((x + 10 * k, y - 4 * k, x + 18 * k, y + 18 * k), outline=color, width=max(2, int(2.4 * k)))
        for xx in (-4.5, 4.5):
            for yy in (-11, -4, 3):
                draw2x.rectangle((x + (xx - 1.8) * k, y + (yy - 1.8) * k, x + (xx + 1.8) * k, y + (yy + 1.8) * k), fill=color)
        draw2x.rectangle((x - 3 * k, y + 10 * k, x + 3 * k, y + 18 * k), fill=color)

    def icon_bank_pillar(cx, cy, color=GOLD_LIGHT):
        x, y = sc(cx), sc(cy)
        draw2x.polygon([(x - sc(18), y - sc(5)), (x, y - sc(18)), (x + sc(18), y - sc(5))], outline=color, width=sc(2.4))
        for dx in (-11, 0, 11):
            draw2x.line([(x + sc(dx), y - sc(3)), (x + sc(dx), y + sc(12))], fill=color, width=sc(3.0))
        draw2x.line([(x - sc(18), y + sc(13)), (x + sc(18), y + sc(13))], fill=color, width=sc(3.0))
        draw2x.line([(x - sc(20), y + sc(18)), (x + sc(20), y + sc(18))], fill=color, width=sc(2.4))

    def icon_chat_outline(cx, cy, color=NAVY_DEEP):
        x, y = sc(cx), sc(cy)
        draw2x.ellipse((x - sc(26), y - sc(21), x + sc(26), y + sc(19)), outline=color, width=sc(4.0))
        draw2x.polygon([(x - sc(12), y + sc(14)), (x - sc(22), y + sc(27)), (x - sc(1), y + sc(17))], fill=color)
        for dx in (-10, 0, 10):
            draw2x.ellipse((x + sc(dx - 3.3), y - sc(3.5), x + sc(dx + 3.3), y + sc(3.1)), fill=color)

    # --- 1. Skyline Watermark + Sweeping Curved Navy Header Banner ---
    _draw_faint_skyline_watermark(canvas2x, sc)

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

    # Official Bank Logo Compositing (Left Header x = 32..354)
    bank = prop.get("bank", "State Bank of India")
    bank_clean = clean_bank_display_name(bank)
    bank_lower = bank_clean.lower()
    bank_mode, bank_logo_file = _match_official_bank_logo(bank_lower)
    bank_text_to_draw = None  # Drawn in Pass 2 at crisp native 1x when needed

    if bank_mode == "bob_dark" and bank_logo_file:
        bob_logo = _load_official_bob_logo_for_dark_bg()
        if bob_logo:
            # Fit cleanly into x=34..342, y=17..91
            avail_w, avail_h = sc(304), sc(72)
            scale_b = min(avail_w / bob_logo.width, avail_h / bob_logo.height)
            bw, bh = int(round(bob_logo.width * scale_b)), int(round(bob_logo.height * scale_b))
            bob_resized = bob_logo.resize((bw, bh), Image.Resampling.LANCZOS)
            canvas2x.alpha_composite(bob_resized, (sc(38), sc(54) - bh // 2))
            draw2x = ImageDraw.Draw(canvas2x)
    elif bank_mode == "sbi_mark" and bank_logo_file:
        sbi_logo = Image.open(bank_logo_file).convert("RGBA")
        bh = sc(58)
        bw = int(round(sbi_logo.width * (bh / sbi_logo.height)))
        sbi_resized = sbi_logo.resize((bw, bh), Image.Resampling.LANCZOS)
        canvas2x.alpha_composite(sbi_resized, (sc(40), sc(54) - bh // 2))
        draw2x = ImageDraw.Draw(canvas2x)
        bank_text_to_draw = ("State Bank of India", 112, 232)
    elif bank_mode == "pill_logo" and bank_logo_file:
        # Authentic full-color official bank logo inside a sleek white rounded badge pill
        b_pill = (34, 21, 336, 87)
        _paste_gradient_rounded(
            canvas2x, sbox(b_pill), radius=sc(14),
            stops=[(0.0, "#FFFFFF"), (1.0, "#F8F4EC")], vertical=True,
            outline=GOLD, outline_width=sc(1.6),
        )
        logo_rgba = _load_clean_logo(bank_logo_file)
        avail_w, avail_h = sc(274), sc(48)
        scale_b = min(avail_w / logo_rgba.width, avail_h / logo_rgba.height)
        bw, bh = max(1, int(round(logo_rgba.width * scale_b))), max(1, int(round(logo_rgba.height * scale_b)))
        logo_res = logo_rgba.resize((bw, bh), Image.Resampling.LANCZOS)
        lx = sc(b_pill[0]) + (sc(b_pill[2] - b_pill[0]) - bw) // 2
        ly = sc(b_pill[1]) + (sc(b_pill[3] - b_pill[1]) - bh) // 2
        canvas2x.alpha_composite(logo_res, (lx, ly))
        draw2x = ImageDraw.Draw(canvas2x)
    else:
        draw2x.rounded_rectangle(sbox((40, 26, 94, 80)), radius=sc(13), fill="#0D3459", outline=GOLD, width=sc(1.6))
        icon_bank_pillar(67, 53, GOLD_LIGHT)
        bank_text_to_draw = (bank_clean, 110, 234)

    # Vertical hairline divider + Gavel
    line2x([(358, 22), (358, 86)], "#4C6A88", 1.6)
    icon_gavel(406, 52, scale=0.86, color=GOLD_LIGHT)

    # Top-Right Floating Capsule (KP Auction Realty logo OR City pill fallback)
    pill_box = (804, 18, 1048, 88)
    _draw_drop_shadow(canvas2x, sbox(pill_box), radius=sc(35), offset=(0, sc(4)), blur=sc(10), color=(6, 22, 40, 28))
    _paste_gradient_rounded(
        canvas2x, sbox(pill_box), radius=sc(35),
        stops=[(0.0, "#FFFFFF"), (1.0, "#FAF5EB")], vertical=True,
        outline=NAVY, outline_width=sc(2.2),
    )
    resolved_logo = _resolve_kp_logo_path(logo_path)
    show_city_in_pill = False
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
    else:
        show_city_in_pill = True
        draw2x = ImageDraw.Draw(canvas2x)
        icon_pin(844, 52, color=GOLD_DARK, hole_fill="#FFFFFF", scale=0.95)

    # --- 2. Subtype Angled Parallelogram Ribbon + Location Pin ---
    raw_subtype = str(prop.get("ribbon_text") or prop.get("badge") or prop.get("unit") or prop.get("subtype") or prop.get("prop_type") or prop.get("property_type") or "Residential Property")
    subtype_clean = re.sub(r"[^\w\s&/\-\(\)\.]", "", raw_subtype).strip() or "Residential Property"
    sub_font_1x, subtype_clean = fit_text_with_truncation(subtype_clean, max_w=540, init_size=27, min_size=18, kind="bold")
    sub_tw = _meas_draw.textlength(subtype_clean, font=sub_font_1x)

    rib_y1, rib_y2 = 216, 270
    rib_x1_top, rib_x1_bot = 52, 34
    rib_x2_top = min(745, max(420, int(124 + sub_tw + 46)))
    rib_x2_bot = rib_x2_top - 18

    ribbon_pts = [
        (sc(rib_x1_top), sc(rib_y1)),
        (sc(rib_x2_top), sc(rib_y1)),
        (sc(rib_x2_bot), sc(rib_y2)),
        (sc(rib_x1_bot), sc(rib_y2)),
    ]
    _paste_gradient_polygon(canvas2x, ribbon_pts, GOLD_RIBBON_STOPS, vertical=False)
    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.line([(sc(rib_x1_bot), sc(rib_y2)), (sc(rib_x2_bot), sc(rib_y2))], fill="#BA8620", width=sc(1.5))
    icon_building(86, (rib_y1 + rib_y2) // 2, color=NAVY_DEEP, scale=0.88)

    ext_end = min(920, rib_x2_top + 195)
    if rib_x2_bot + 26 < ext_end:
        line2x([(rib_x2_bot + 22, rib_y2 - 2), (ext_end, rib_y2 - 2)], "#CFA034", 2.0)

    icon_pin(62, 304, color=GOLD_DARK, hole_fill="#F6F0E5", scale=1.0)

    # --- 3. Hero Site Photo + Flush Angled Ribbon Shapes (text added crisp at 1x) ---
    photo_path = prop.get("photo") or prop.get("photo_source")
    if photo_path and Path(str(photo_path)).exists():
        site_photo = _enhance_architectural_photo(Image.open(photo_path).convert("RGB"))
    else:
        site_photo = Image.new("RGB", (1050, 520), color=(220, 225, 230))

    PHOTO_OUTER = (30, 336, 1050, 862)
    PHOTO_INNER = (34, 340, 1046, 858)
    _draw_drop_shadow(canvas2x, sbox(PHOTO_OUTER), radius=sc(26), offset=(0, sc(10)), blur=sc(22), color=(6, 20, 38, 55))
    _paste_gradient_rounded(canvas2x, sbox(PHOTO_OUTER), radius=sc(26), stops=GOLD_RIBBON_STOPS, vertical=False)

    pw, ph = sc(PHOTO_INNER[2] - PHOTO_INNER[0]), sc(PHOTO_INNER[3] - PHOTO_INNER[1])
    fitted = fit_crop(site_photo, (pw, ph), focus=(0.5, 0.45)).convert("RGBA")

    # Top-right flush angled ribbon shape
    ib_x1_top, ib_x1_bot = sc(708), sc(680)
    ib_y1, ib_y2 = sc(16), sc(84)
    ib_x2 = pw
    ib_gold_pts = [(ib_x1_top - sc(3), ib_y1 - sc(2)), (ib_x2, ib_y1 - sc(2)), (ib_x2, ib_y2 + sc(3)), (ib_x1_bot - sc(4), ib_y2 + sc(3))]
    ib_pts = [(ib_x1_top, ib_y1), (ib_x2, ib_y1), (ib_x2, ib_y2), (ib_x1_bot, ib_y2)]
    _paste_gradient_polygon(fitted, ib_gold_pts, GOLD_RIBBON_STOPS, vertical=False)
    _paste_gradient_polygon(fitted, ib_pts, NAVY_STOPS, vertical=True)
    fd = ImageDraw.Draw(fitted)
    cx_p, cy_p = ib_x1_top + sc(42), (ib_y1 + ib_y2) // 2
    fd.rounded_rectangle((cx_p - sc(20), cy_p - sc(12), cx_p + sc(20), cy_p + sc(14)), radius=sc(5), fill=GOLD_LIGHT)
    fd.rounded_rectangle((cx_p - sc(8), cy_p - sc(18), cx_p + sc(8), cy_p - sc(10)), radius=sc(3), fill=GOLD_LIGHT)
    fd.ellipse((cx_p - sc(9), cy_p - sc(8), cx_p + sc(9), cy_p + sc(10)), fill=NAVY_DEEP)
    fd.ellipse((cx_p - sc(5), cy_p - sc(4), cx_p + sc(5), cy_p + sc(6)), fill=GOLD_LIGHT)

    # Bottom-left flush angled possession ribbon shape
    pos_raw = str(prop.get("possession") or prop.get("possession_type") or "Physical Possession").strip()
    pos_line2 = pos_raw.upper() if "POSSESSION" in pos_raw.upper() else f"{pos_raw.upper()} POSSESSION"
    p2_font_1x = get_font(18.5, "bold")
    p2_w_1x = _meas_draw.textlength(pos_line2, font=p2_font_1x)
    pb_w = max(324, min(400, int(86 + p2_w_1x + 40)))
    pb_y1, pb_y2 = ph - sc(78), ph - sc(10)
    pb_x2_top, pb_x2_bot = sc(pb_w - 22), sc(pb_w)

    pb_gold_pts = [(0, pb_y1 - sc(3)), (pb_x2_top + sc(4), pb_y1 - sc(3)), (pb_x2_bot + sc(4), pb_y2 + sc(3)), (0, pb_y2 + sc(3))]
    pb_pts = [(0, pb_y1), (pb_x2_top, pb_y1), (pb_x2_bot, pb_y2), (0, pb_y2)]
    _paste_gradient_polygon(fitted, pb_gold_pts, GOLD_RIBBON_STOPS, vertical=False)
    _paste_gradient_polygon(fitted, pb_pts, [(0.0, "#0E6233"), (1.0, "#053A1E")], vertical=True)
    fd = ImageDraw.Draw(fitted)
    sx_p, sy_p = sc(44), (pb_y1 + pb_y2) // 2
    fd.ellipse((sx_p - sc(18), sy_p - sc(18), sx_p + sc(18), sy_p + sc(18)), outline=GOLD_LIGHT, width=sc(2.6))
    fd.ellipse((sx_p - sc(13.5), sy_p - sc(13.5), sx_p + sc(13.5), sy_p + sc(13.5)), outline=(245, 208, 109, 130), width=sc(1.3))
    fd.line([(sx_p - sc(7), sy_p + sc(1)), (sx_p - sc(1), sy_p + sc(7)), (sx_p + sc(8), sy_p - sc(6))],
            fill=GOLD_LIGHT, width=sc(3.2), joint="curve")

    photo_mask = Image.new("L", (pw, ph), 0)
    ImageDraw.Draw(photo_mask).rounded_rectangle((0, 0, pw - 1, ph - 1), radius=sc(22), fill=255)
    fitted.putalpha(photo_mask)
    canvas2x.alpha_composite(fitted, (sc(PHOTO_INNER[0]), sc(PHOTO_INNER[1])))
    draw2x = ImageDraw.Draw(canvas2x)

    # --- 4. Split Dual Price Card Shapes + Chunky Gold Trend Arrow ---
    PRICE_BOX = (36, 882, 1044, 1068)
    px1, py1, px2, py2 = sbox(PRICE_BOX)
    card_w, card_h = px2 - px1, py2 - py1

    _draw_drop_shadow(canvas2x, (px1, py1, px2, py2), radius=sc(26), offset=(0, sc(9)), blur=sc(20), color=(15, 28, 46, 44))

    price_card = _make_linear_gradient((card_w, card_h), [(0.0, "#FFFFFF"), (1.0, "#FAF4E8")], vertical=True).convert("RGBA")
    slash_top_x = sc(600)
    slash_bot_x = sc(522)

    gold_navy_poly = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(gold_navy_poly).polygon(
        [(0, 0), (slash_top_x + sc(10), 0), (slash_bot_x + sc(10), card_h), (0, card_h)],
        fill=255,
    )
    gold_panel_grad = _make_linear_gradient((card_w, card_h), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    gold_panel_grad.putalpha(gold_navy_poly)
    price_card.alpha_composite(gold_panel_grad)

    navy_grad = _make_diagonal_gradient((card_w, card_h), "#0A2D4F", "#041628").convert("RGBA")
    navy_poly_mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(navy_poly_mask).polygon(
        [(sc(3.5), sc(3.5)), (slash_top_x, sc(3.5)), (slash_bot_x, card_h - sc(3.5)), (sc(3.5), card_h - sc(3.5))],
        fill=255,
    )
    navy_grad.putalpha(navy_poly_mask)
    price_card.alpha_composite(navy_grad)

    card_mask = Image.new("L", (card_w, card_h), 0)
    ImageDraw.Draw(card_mask).rounded_rectangle((0, 0, card_w - 1, card_h - 1), radius=sc(26), fill=255)
    price_card.putalpha(card_mask)
    canvas2x.alpha_composite(price_card, (px1, py1))

    card_rim = Image.new("RGBA", (card_w, card_h), (0, 0, 0, 0))
    ImageDraw.Draw(card_rim).rounded_rectangle(
        (0, 0, card_w - 1, card_h - 1), radius=sc(26), outline=(218, 206, 186, 175), width=sc(1.5)
    )
    canvas2x.alpha_composite(card_rim, (px1, py1))

    # Green 2-Line Instant Upside Pill (roomy, vibrant, bold chunky gold arrow!)
    up_pill = (618, 984, 1026, 1054)
    _draw_drop_shadow(canvas2x, sbox(up_pill), radius=sc(15), offset=(0, sc(4)), blur=sc(8), color=(6, 70, 32, 48))
    _paste_gradient_rounded(canvas2x, sbox(up_pill), radius=sc(15), stops=GREEN_PILL_STOPS, vertical=True)
    draw2x = ImageDraw.Draw(canvas2x)
    icon_trend_up_chunky(660, 1019, color=GOLD_LIGHT)

    # --- 5. Clean Elevated 3-Column Specs Card Shapes + Icons ---
    SPECS_BOX = (36, 1088, 1044, 1176)
    _draw_drop_shadow(canvas2x, sbox(SPECS_BOX), radius=sc(20), offset=(0, sc(6)), blur=sc(14), color=(15, 28, 46, 30))
    _paste_gradient_rounded(
        canvas2x, sbox(SPECS_BOX), radius=sc(20),
        stops=[(0.0, "#FFFFFF"), (1.0, "#FBF7EE")], vertical=True,
        outline="#E6DDD0", outline_width=sc(1.2),
    )
    draw2x = ImageDraw.Draw(canvas2x)
    line2x([(356, 1104), (356, 1160)], LINE, 1.6)
    line2x([(714, 1104), (714, 1160)], LINE, 1.6)
    icon_calendar(88, 1132, color=GOLD_DARK)
    icon_key(406, 1132, color=GOLD_DARK)
    icon_building(766, 1132, color=GOLD_DARK, scale=0.95)

    # --- 6. Sweeping Dual-Wing Navy Arch Footer + 3D Gold CTA Capsule ---
    wave_pts = []
    num_steps = 140
    for i in range(num_steps + 1):
        t = i / num_steps
        wx = t * W
        dist_from_center = abs(2.0 * t - 1.0)
        wy = 1272.0 - 94.0 * (dist_from_center ** 2.35)
        wave_pts.append((sc(wx), sc(wy)))

    gold_wave_layer = _make_linear_gradient((SW, sc(185)), GOLD_RIBBON_STOPS, vertical=False).convert("RGBA")
    gold_wave_mask = Image.new("L", (SW, SH), 0)
    gold_top_pts = [(wx, wy - sc(8)) for wx, wy in wave_pts]
    ImageDraw.Draw(gold_wave_mask).polygon(gold_top_pts + [(SW, SH), (0, SH)], fill=255)
    full_gold_wave = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    full_gold_wave.paste(gold_wave_layer, (0, sc(1165)))
    full_gold_wave.putalpha(gold_wave_mask)
    canvas2x.alpha_composite(full_gold_wave)

    footer_grad = _make_linear_gradient((SW, sc(180)), NAVY_STOPS, vertical=True).convert("RGBA")
    wave_mask = Image.new("L", (SW, SH), 0)
    ImageDraw.Draw(wave_mask).polygon(wave_pts + [(SW, SH), (0, SH)], fill=255)
    full_footer = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    full_footer.paste(footer_grad, (0, sc(1170)))
    full_footer.putalpha(wave_mask)
    canvas2x.alpha_composite(full_footer)
    draw2x = ImageDraw.Draw(canvas2x)

    line2x([(36, 1266), (170, 1266)], GOLD, 2.2)
    line2x([(910, 1266), (1044, 1266)], GOLD, 2.2)

    CTA_BOX = (198, 1208, 882, 1312)
    _draw_drop_shadow(canvas2x, sbox(CTA_BOX), radius=sc(52), offset=(0, sc(10)), blur=sc(20), color=(2, 10, 22, 110))
    _paste_gradient_rounded(
        canvas2x, sbox(CTA_BOX), radius=sc(52), stops=GOLD_CTA_STOPS, vertical=True,
        outline="#FFF0BC", outline_width=sc(1.8),
    )
    draw2x = ImageDraw.Draw(canvas2x)
    draw2x.rounded_rectangle(sbox(CTA_BOX), radius=sc(52), fill=None, outline="#A47015", width=sc(1.8))
    draw2x.rounded_rectangle(sbox((204, 1214, 876, 1306)), radius=sc(46), fill=None, outline=(255, 248, 224, 115), width=sc(1.2))
    icon_chat_outline(318, 1260, color=NAVY_DEEP)

    # ==================================================================
    # DOWNSAMPLE 2x -> 1x (Silky Anti-Aliased Graphics & Icons)
    # ==================================================================
    final_img = canvas2x.convert("RGB").resize((W, H), Image.Resampling.LANCZOS)

    # ==================================================================
    # PASS 2: NATIVE 1:1 RAZOR-SHARP FREETYPE TYPOGRAPHY ON 1080x1350
    # (Zero downsampling blur on small/medium text!)
    # ==================================================================
    draw = ImageDraw.Draw(final_img)

    def label(x, y, value, size, color=NAVY, kind="regular"):
        draw.text((int(round(x)), int(round(y))), str(value), font=get_font(size, kind), fill=color)

    def centered(box, value, size, color, kind="bold"):
        x1, y1, x2, y2 = box
        ft = get_font(size, kind)
        text = str(value)
        bb = draw.textbbox((0, 0), text, font=ft)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        tx = x1 + (x2 - x1 - tw) / 2.0 - bb[0]
        ty = y1 + (y2 - y1 - th) / 2.0 - bb[1]
        draw.text((int(round(tx)), int(round(ty))), text, font=ft, fill=color)

    # 1. Header Typography
    if bank_text_to_draw:
        b_name, bx, bmaxw = bank_text_to_draw
        bf, b_text = fit_text_with_truncation(b_name, max_w=bmaxw, init_size=24, min_size=15, kind="bold")
        bb_b = draw.textbbox((0, 0), b_text, font=bf)
        by_c = 45 - (bb_b[3] - bb_b[1]) // 2 - bb_b[1]
        draw.text((bx, by_c), b_text, font=bf, fill=WHITE)
        label(bx, 63, "SARFAESI E-AUCTION", 12.5, "#C7D8E8", kind="semibold")

    label(452, 23, "OFFICIAL", 23, WHITE, kind="bold")
    label(452, 54, "BANK AUCTION", 23, GOLD_LIGHT, kind="bold")

    if show_city_in_pill:
        city_disp = (prop.get("city") or "Ahmedabad").capitalize()
        c_font, city_disp = fit_text_with_truncation(city_disp, max_w=162, init_size=24, min_size=16, kind="bold")
        bb_c = draw.textbbox((0, 0), city_disp, font=c_font)
        cy_c = 53 - (bb_c[3] - bb_c[1]) // 2 - bb_c[1]
        draw.text((870, cy_c), city_disp, font=c_font, fill=NAVY)

    # 2. Single-Line Two-Tone Editorial Serif Title
    city_input = prop.get("city", "Ahmedabad")
    raw_title = prop.get("title", "")
    if "l1" in prop and "l2" in prop:
        l1 = str(prop["l1"]).strip()
        l2 = str(prop["l2"]).strip()
        loc_str = prop.get("location_str") or prop.get("location", f"{city_input}, Gujarat")
    else:
        l1, l2, loc_str = clean_title_tokens(raw_title, city_input)
        if prop.get("location"):
            loc_str = prop["location"]

    full_title = f"{l1} {l2}".strip()
    title_sz = 72
    while title_sz > 42:
        if draw.textlength(full_title, font=get_font(title_sz, "title")) <= 984:
            break
        title_sz -= 2

    ft_title = get_font(title_sz, "title")
    if draw.textlength(full_title, font=ft_title) <= 984:
        bb_t = draw.textbbox((0, 0), full_title, font=ft_title)
        ty = 126 + (76 - (bb_t[3] - bb_t[1])) // 2 - bb_t[1]
        p1_str = f"{l1} "
        draw.text((44, ty), p1_str, font=ft_title, fill=NAVY)
        p1_w = draw.textlength(p1_str, font=ft_title)
        draw.text((int(round(44 + p1_w)), ty), l2, font=ft_title, fill=GOLD_TEXT)
    else:
        ft1, l1 = fit_text_with_truncation(l1, max_w=980, init_size=44, min_size=26, kind="title")
        ft2, l2 = fit_text_with_truncation(l2, max_w=980, init_size=40, min_size=24, kind="title")
        draw.text((44, 118), l1, font=ft1, fill=NAVY)
        draw.text((44, 166), l2, font=ft2, fill=GOLD_TEXT)

    # 3. Subtype Ribbon Text + Location Text
    bb_sub = draw.textbbox((0, 0), subtype_clean, font=sub_font_1x)
    sub_y = rib_y1 + (rib_y2 - rib_y1 - (bb_sub[3] - bb_sub[1])) // 2 - bb_sub[1]
    draw.text((124, sub_y), subtype_clean, font=sub_font_1x, fill=NAVY_DEEP)

    loc_font, loc_str = fit_text_with_truncation(loc_str, max_w=940, init_size=24, min_size=16, kind="semibold")
    bb_loc = draw.textbbox((0, 0), str(loc_str), font=loc_font)
    loc_y = 304 - (bb_loc[3] - bb_loc[1]) // 2 - bb_loc[1]
    draw.text((88, loc_y), str(loc_str), font=loc_font, fill=NAVY)

    # 4. Photo Flush Badge Typography (native 1:1 razor sharp)
    label(34 + 708 + 72, 340 + 16 + 11, "ACTUAL SITE", 18.5, WHITE, kind="bold")
    label(34 + 708 + 72, 340 + 16 + 35, "INSPECTION PHOTO", 17.5, WHITE, kind="bold")

    pb_top_abs = 858 - 78
    label(34 + 78, pb_top_abs + 10, "VERIFIED", 18.5, WHITE, kind="bold")
    draw.text((34 + 78, pb_top_abs + 35), pos_line2, font=p2_font_1x, fill=WHITE)

    # 5. Dual Price Card Typography (Bold Lining Cambria + Razor-Sharp Subtitle & Green Pill)
    res_val = float(prop.get("reserve_price", 0) or 0)
    mkt_val = float(prop.get("market_price") or prop.get("open_market_value") or (res_val * 1.35))
    if mkt_val <= res_val and res_val > 0:
        mkt_val = res_val * 1.30
    upside_val = max(0.0, mkt_val - res_val)
    disc_pct = int(round(upside_val / mkt_val * 100)) if mkt_val > 0 else 25

    label(70, 896, "AUCTION RESERVE PRICE", 22, "#E5EDF5", kind="semibold")
    res_text = format_inr(res_val).upper()
    res_font, res_text = fit_text_with_truncation(res_text, max_w=492, init_size=66, min_size=36, kind="serif")
    draw.text((66, 924), res_text, font=res_font, fill=GOLD_LIGHT)

    # Crisp pure-white semibold subtitle (matching reference brightness & legibility!)
    draw.ellipse((70, 1028, 77, 1035), fill=WHITE)
    label(86, 1018, "Official SARFAESI Public Auction Reserve Price", 19, WHITE, kind="semibold")

    # Right Card — Clean gap above green pill
    label(666, 893, "Estimated Market Value", 22.5, NAVY, kind="semibold")
    mkt_text = format_inr(mkt_val).upper()
    mkt_font, mkt_text = fit_text_with_truncation(mkt_text, max_w=350, init_size=44, min_size=28, kind="serif")
    draw.text((664, 922), mkt_text, font=mkt_font, fill=NAVY)

    # Bold pure-white 2-line text inside Green Upside Pill
    if upside_val >= 10000000:
        up_str = f"₹ {upside_val / 10000000:.2f} Cr"
    elif upside_val >= 100000:
        up_str = f"₹ {upside_val / 100000:.2f} Lakhs"
    else:
        up_str = f"₹ {upside_val:,.0f}"
    up_l1 = f"Instant Upside: +{up_str}"
    up_l2 = f"(Save {disc_pct}%)"
    f_u1, up_l1 = fit_text_with_truncation(up_l1, max_w=310, init_size=21, min_size=15, kind="bold")
    draw.text((702, 991), up_l1, font=f_u1, fill=WHITE)
    label(702, 1020, up_l2, 21, WHITE, kind="bold")

    # 6. 3-Column Specs Bar Typography
    label(132, 1103, "Auction Date", 18, GREY, kind="semibold")
    clean_date = format_auction_date(prop.get("auction_date", "30 Nov 2026"))
    dt_font, clean_date = fit_text_with_truncation(clean_date, max_w=210, init_size=24, min_size=16, kind="bold")
    draw.text((132, 1129), clean_date, font=dt_font, fill=NAVY)

    label(450, 1103, "Possession Type", 18, GREY, kind="semibold")
    pos_str = str(prop.get("possession", prop.get("possession_type", "Physical Possession")))
    pos_font, pos_str = fit_text_with_truncation(pos_str, max_w=246, init_size=22.5, min_size=15, kind="bold")
    draw.text((450, 1130), pos_str, font=pos_font, fill=GREEN)

    label(810, 1103, "Property Type", 18, GREY, kind="semibold")
    raw_pt = str(prop.get("prop_type", prop.get("property_type", "Residential Flat"))).strip()
    clean_pt = re.sub(r"\b(?:no\.?|flat|shop|plot|unit|floor)?\s*\d+[-a-z0-9/]*\b", "", raw_pt, flags=re.I).strip()
    if not clean_pt or len(clean_pt) < 3:
        clean_pt = "Commercial Shop" if "shop" in raw_pt.lower() else ("Commercial Office" if "office" in raw_pt.lower() else "Residential Flat")
    prop_type_str = re.sub(r"[^\w\s&/\-]", "", clean_pt).strip()
    pt_font, pt_text = fit_text_with_truncation(prop_type_str, max_w=220, init_size=22.5, min_size=15, kind="bold")
    draw.text((810, 1130), pt_text, font=pt_font, fill=NAVY)

    # 7. CTA Capsule Typography
    centered((366, 1218, 845, 1265), 'COMMENT “DEAL” OR DM', 30, NAVY_DEEP, kind="bold")
    centered((366, 1265, 845, 1301), "FOR FULL TENDER NOTICE PDF", 21.5, NAVY_DEEP, kind="bold")

    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    final_img.save(output_path, "PNG", optimize=True)
    return output_path
