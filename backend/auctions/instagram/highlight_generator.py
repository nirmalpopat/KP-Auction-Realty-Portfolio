import os
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# -------------------------------------------------------------------------
# BRAND COLOR PALETTE
# -------------------------------------------------------------------------
COLOR_BG_DEEP = (11, 23, 38)        # #0B1726 - Deepest Royal Navy
COLOR_NAVY_PRIMARY = (16, 42, 67)   # #102A43 - Classic Navy Blue
COLOR_NAVY_LIGHT = (26, 60, 95)     # #1A3C5F - Accent Navy
COLOR_GOLD = (214, 166, 66)         # #D6A642 - Rich Metallic Gold
COLOR_GOLD_LIGHT = (245, 212, 138)  # #F5D48A - Gleaming Gold Highlight
COLOR_GOLD_DARK = (168, 126, 40)    # #A87E28 - Shadow Gold
COLOR_CREAM = (246, 243, 234)       # #F6F3EA - Warm Cream White
COLOR_MUTED = (160, 178, 198)       # Soft Slate Blue / Grey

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

def safe_rounded_rectangle(draw, bbox, radius, fill=None, outline=None, width=1):
    x0, y0, x1, y1 = [int(round(v)) for v in bbox]
    x0, x1 = min(x0, x1), max(x0, x1)
    y0, y1 = min(y0, y1), max(y0, y1)
    w = x1 - x0
    h = y1 - y0
    if w <= 0 or h <= 0:
        return
    max_r = min(w // 2, h // 2)
    r = min(int(radius), max_r)
    if r < 1:
        draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline, width=width)
    else:
        draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill, outline=outline, width=width)

def draw_radial_gradient(canvas, center_color, outer_color):
    """Draws a smooth luxury radial gradient background."""
    w, h = canvas.size
    cx, cy = w / 2, h / 2
    max_radius = math.hypot(cx, cy)
    draw = ImageDraw.Draw(canvas)
    
    # Draw concentric circles with step
    steps = 120
    for i in range(steps, 0, -1):
        ratio = i / steps
        r = max_radius * ratio
        red = int(center_color[0] + (outer_color[0] - center_color[0]) * ratio)
        green = int(center_color[1] + (outer_color[1] - center_color[1]) * ratio)
        blue = int(center_color[2] + (outer_color[2] - center_color[2]) * ratio)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(red, green, blue))

def draw_luxury_rings(draw, cx, cy, radius, scale=1.0):
    """Draws luxury concentric gold borders and ornaments."""
    # Outer thin ring
    draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], outline=COLOR_GOLD_DARK, width=int(2 * scale))
    # Main prominent gold ring
    r_main = radius - int(12 * scale)
    draw.ellipse([cx - r_main, cy - r_main, cx + r_main, cy + r_main], outline=COLOR_GOLD, width=int(5 * scale))
    # Inner accent ring
    r_inner = radius - int(24 * scale)
    draw.ellipse([cx - r_inner, cy - r_inner, cx + r_inner, cy + r_inner], outline=COLOR_GOLD_LIGHT, width=int(2 * scale))
    
    # 4 Cardinal Accent Diamonds (Top, Bottom, Left, Right)
    diamond_dist = radius - int(6 * scale)
    diamond_size = int(6 * scale)
    for angle in [0, 90, 180, 270]:
        rad = math.radians(angle)
        dx = cx + diamond_dist * math.cos(rad)
        dy = cy + diamond_dist * math.sin(rad)
        draw.polygon([
            (dx, dy - diamond_size),
            (dx + diamond_size, dy),
            (dx, dy + diamond_size),
            (dx - diamond_size, dy)
        ], fill=COLOR_GOLD_LIGHT)

# -------------------------------------------------------------------------
# PROCEDURAL VECTOR ICON RENDERERS (Clean, High-Contrast Luxury Gold)
# -------------------------------------------------------------------------
def draw_icon(draw, icon_type, cx, cy, size):
    """Draws clean, modern vector iconography centered at (cx, cy)."""
    s = size / 100.0  # Scale relative to 100px base
    gold = COLOR_GOLD_LIGHT
    gold_fill = COLOR_GOLD

    if icon_type == 'properties':
        # Luxury Villa / Skyscraper & Gavel Hybrid
        # Building 1 (Tower)
        draw.rectangle([cx - 42*s, cy - 25*s, cx - 10*s, cy + 42*s], fill=None, outline=gold, width=int(4*s))
        for row in range(3):
            for col in range(2):
                wx = cx - 35*s + col * 14*s
                wy = cy - 15*s + row * 16*s
                draw.rectangle([wx, wy, wx + 6*s, wy + 8*s], fill=gold)
        # Building 2 (Taller main tower with angled penthouse)
        draw.polygon([
            (cx - 5*s, cy - 20*s),
            (cx + 15*s, cy - 48*s),
            (cx + 38*s, cy - 20*s),
            (cx + 38*s, cy + 42*s),
            (cx - 5*s, cy + 42*s)
        ], outline=gold, fill=None)
        # Windows on Tower 2
        for row in range(3):
            for col in range(2):
                wx = cx + 5*s + col * 14*s
                wy = cy - 10*s + row * 15*s
                draw.rectangle([wx, wy, wx + 6*s, wy + 8*s], fill=gold)
        # Base Foundation Line
        draw.line([(cx - 55*s, cy + 44*s), (cx + 55*s, cy + 44*s)], fill=gold, width=int(5*s))

    elif icon_type == 'learn':
        # Graduation Cap + Open Knowledge Book
        # Cap top diamond
        draw.polygon([
            (cx, cy - 42*s),
            (cx + 46*s, cy - 22*s),
            (cx, cy - 4*s),
            (cx - 46*s, cy - 22*s)
        ], fill=gold_fill, outline=gold)
        # Skullcap
        draw.chord([cx - 26*s, cy - 18*s, cx + 26*s, cy + 2*s], 0, 180, fill=gold_fill, outline=gold)
        # Tassel
        draw.line([(cx + 34*s, cy - 18*s), (cx + 38*s, cy + 12*s)], fill=COLOR_CREAM, width=int(3*s))
        draw.ellipse([cx + 35*s, cy + 10*s, cx + 41*s, cy + 20*s], fill=gold)
        # Book underneath
        draw.polygon([(cx, cy + 12*s), (cx - 36*s, cy + 18*s), (cx - 36*s, cy + 40*s), (cx, cy + 34*s)], outline=gold, fill=None)
        draw.polygon([(cx, cy + 12*s), (cx + 36*s, cy + 18*s), (cx + 36*s, cy + 40*s), (cx, cy + 34*s)], outline=gold, fill=None)
        draw.line([(cx, cy + 10*s), (cx, cy + 38*s)], fill=gold, width=int(4*s))

    elif icon_type == 'documents':
        # Official Legal Certificate / Stamp Checklist
        safe_rounded_rectangle(draw, [cx - 28*s, cy - 42*s, cx + 28*s, cy + 42*s], radius=int(6*s), fill=None, outline=gold, width=int(4*s))
        # Folded corner
        draw.polygon([(cx + 12*s, cy - 42*s), (cx + 28*s, cy - 26*s), (cx + 12*s, cy - 26*s)], fill=gold)
        # Document lines
        draw.line([(cx - 16*s, cy - 15*s), (cx + 16*s, cy - 15*s)], fill=gold, width=int(3*s))
        draw.line([(cx - 16*s, cy - 2*s), (cx + 16*s, cy - 2*s)], fill=gold, width=int(3*s))
        draw.line([(cx - 16*s, cy + 11*s), (cx + 4*s, cy + 11*s)], fill=gold, width=int(3*s))
        # Stamp Seal
        draw.ellipse([cx - 5*s, cy + 18*s, cx + 22*s, cy + 45*s], outline=COLOR_GOLD_LIGHT, width=int(3*s), fill=COLOR_NAVY_PRIMARY)
        # Checkmark in seal
        draw.line([(cx + 0*s, cy + 31*s), (cx + 6*s, cy + 37*s)], fill=gold, width=int(3*s))
        draw.line([(cx + 6*s, cy + 37*s), (cx + 17*s, cy + 25*s)], fill=gold, width=int(3*s))

    elif icon_type == 'process':
        # 3 Sequential Stepping Stones / Auction Flow Chart
        # Gear & Step Progression
        draw.ellipse([cx - 30*s, cy - 30*s, cx + 30*s, cy + 30*s], outline=gold, width=int(4*s))
        draw.ellipse([cx - 12*s, cy - 12*s, cx + 12*s, cy + 12*s], fill=gold)
        # Flow arrows around gear
        for angle in [0, 60, 120, 180, 240, 300]:
            rad = math.radians(angle)
            gx = cx + 30*s * math.cos(rad)
            gy = cy + 30*s * math.sin(rad)
            tx = cx + 38*s * math.cos(rad)
            ty = cy + 38*s * math.sin(rad)
            draw.line([(gx, gy), (tx, ty)], fill=gold, width=int(5*s))
        # Step bars at bottom
        draw.rectangle([cx - 40*s, cy + 38*s, cx - 18*s, cy + 46*s], fill=gold_fill)
        draw.rectangle([cx - 11*s, cy + 38*s, cx + 11*s, cy + 46*s], fill=gold)
        draw.rectangle([cx + 18*s, cy + 38*s, cx + 40*s, cy + 46*s], fill=COLOR_CREAM)

    elif icon_type == 'locations':
        # Luxury Map Pin with Gujarat / Compass Motif
        # Pin head
        draw.ellipse([cx - 28*s, cy - 44*s, cx + 28*s, cy + 12*s], fill=None, outline=gold, width=int(5*s))
        # Pin point
        draw.polygon([(cx - 24*s, cy - 10*s), (cx + 24*s, cy - 10*s), (cx, cy + 36*s)], fill=gold)
        # Center circle / beacon
        draw.ellipse([cx - 12*s, cy - 28*s, cx + 12*s, cy - 4*s], fill=COLOR_CREAM)
        # Ground rings
        draw.ellipse([cx - 36*s, cy + 34*s, cx + 36*s, cy + 46*s], outline=COLOR_GOLD_LIGHT, width=int(3*s))

    elif icon_type == 'faq':
        # Dialogue Speech Bubbles with Question Mark
        # Large bubble
        safe_rounded_rectangle(draw, [cx - 36*s, cy - 42*s, cx + 26*s, cy + 15*s], radius=int(14*s), fill=None, outline=gold, width=int(4*s))
        draw.polygon([(cx - 20*s, cy + 13*s), (cx - 32*s, cy + 28*s), (cx - 8*s, cy + 13*s)], fill=gold)
        # Question mark in main bubble
        q_font = get_font(int(36 * s), bold=True)
        draw.text((cx - 13*s, cy - 35*s), "?", fill=COLOR_CREAM, font=q_font)
        # Secondary small chat bubble
        safe_rounded_rectangle(draw, [cx + 8*s, cy - 6*s, cx + 42*s, cy + 32*s], radius=int(10*s), fill=gold_fill, outline=gold, width=int(2*s))

    elif icon_type == 'safety':
        # Royal Shield with Verified Checkmark & Keyhole
        # Shield contour
        draw.polygon([
            (cx, cy - 44*s),
            (cx + 36*s, cy - 30*s),
            (cx + 36*s, cy + 8*s),
            (cx, cy + 46*s),
            (cx - 36*s, cy + 8*s),
            (cx - 36*s, cy - 30*s)
        ], outline=gold, fill=None)
        # Inner shield fill
        draw.polygon([
            (cx, cy - 36*s),
            (cx + 28*s, cy - 25*s),
            (cx + 28*s, cy + 5*s),
            (cx, cy + 36*s),
            (cx - 28*s, cy + 5*s),
            (cx - 28*s, cy - 25*s)
        ], outline=COLOR_GOLD_LIGHT, fill=COLOR_NAVY_PRIMARY)
        # Large Verified Checkmark
        draw.line([(cx - 16*s, cy - 2*s), (cx - 4*s, cy + 12*s)], fill=COLOR_CREAM, width=int(6*s))
        draw.line([(cx - 4*s, cy + 12*s), (cx + 18*s, cy - 14*s)], fill=COLOR_CREAM, width=int(6*s))

    elif icon_type == 'about_us':
        # Gavel & Advisory Star / Crown
        # 3 Crown Jewels / Pillars
        draw.polygon([
            (cx - 34*s, cy + 15*s),
            (cx - 38*s, cy - 18*s),
            (cx - 16*s, cy - 2*s),
            (cx, cy - 34*s),
            (cx + 16*s, cy - 2*s),
            (cx + 38*s, cy - 18*s),
            (cx + 34*s, cy + 15*s)
        ], fill=None, outline=gold)
        # Jewels on top
        for px, py in [(cx - 38*s, cy - 20*s), (cx, cy - 36*s), (cx + 38*s, cy - 20*s)]:
            draw.ellipse([px - 4*s, py - 4*s, px + 4*s, py + 4*s], fill=COLOR_CREAM)
        # Base platform
        safe_rounded_rectangle(draw, [cx - 38*s, cy + 20*s, cx + 38*s, cy + 36*s], radius=int(6*s), fill=gold_fill, outline=gold)
        # Center Star
        star_font = get_font(int(22*s), bold=True)
        draw.text((cx - 7*s, cy - 4*s), "★", fill=COLOR_CREAM, font=star_font)

    elif icon_type == 'contact':
        # WhatsApp / Phone & Chat Support Emblem
        # Phone Receiver / Message Emblem
        safe_rounded_rectangle(draw, [cx - 36*s, cy - 36*s, cx + 36*s, cy + 24*s], radius=int(18*s), fill=None, outline=gold, width=int(4*s))
        draw.polygon([(cx - 18*s, cy + 22*s), (cx - 28*s, cy + 42*s), (cx - 4*s, cy + 22*s)], fill=gold)
        # Phone receiver inside
        draw.ellipse([cx - 18*s, cy - 20*s, cx + 18*s, cy + 12*s], outline=COLOR_CREAM, width=int(3*s))
        draw.line([(cx - 8*s, cy - 5*s), (cx + 8*s, cy - 5*s)], fill=gold_fill, width=int(4*s))
        # Connectivity signal waves
        for r_wave in [26*s, 38*s]:
            draw.arc([cx + 6*s - r_wave, cy - 24*s - r_wave, cx + 6*s + r_wave, cy - 24*s + r_wave], 280, 350, fill=COLOR_GOLD_LIGHT, width=int(3*s))


# -------------------------------------------------------------------------
# HIGHLIGHT COVERS GENERATOR (1080x1080 Square, Instagram Circular Safe-Zone)
# -------------------------------------------------------------------------
HIGHLIGHT_SPECS = [
    {
        "id": "01_properties",
        "title": "PROPERTIES",
        "subtitle": "Available Auctions",
        "icon": "properties",
        "badge": "SARFAESI DEALS"
    },
    {
        "id": "02_learn",
        "title": "LEARN",
        "subtitle": "Auction School",
        "icon": "learn",
        "badge": "HOW IT WORKS"
    },
    {
        "id": "03_documents",
        "title": "DOCUMENTS",
        "subtitle": "Required Papers",
        "icon": "documents",
        "badge": "BUYER CHECKLIST"
    },
    {
        "id": "04_process",
        "title": "PROCESS",
        "subtitle": "Auction Roadmap",
        "icon": "process",
        "badge": "5 EASY STEPS"
    },
    {
        "id": "05_locations",
        "title": "LOCATIONS",
        "subtitle": "Gujarat Cities",
        "icon": "locations",
        "badge": "AHM • SURAT • BARODA"
    },
    {
        "id": "06_faq",
        "title": "FAQ",
        "subtitle": "Common Queries",
        "icon": "faq",
        "badge": "LOANS • POSSESSION"
    },
    {
        "id": "07_safety",
        "title": "SAFETY",
        "subtitle": "Due Diligence",
        "icon": "safety",
        "badge": "LEGAL CHECKS"
    },
    {
        "id": "08_about_us",
        "title": "ABOUT US",
        "subtitle": "Team & Services",
        "icon": "about_us",
        "badge": "AUCTION ADVISORS"
    },
    {
        "id": "09_contact",
        "title": "CONTACT",
        "subtitle": "WhatsApp & Deals",
        "icon": "contact",
        "badge": "DIRECT SUPPORT"
    }
]

PHOTO_MAP = {
    "01_properties": "luxury_apartment.jpg",
    "02_learn": "emd_financial.jpg",
    "03_documents": "documents_checklist.jpg",
    "04_process": "process_steps.jpg",
    "05_locations": "luxury_building_modern.jpg",
    "06_faq": "advisory_meeting.jpg",
    "07_safety": "documents_checklist.jpg",
    "08_about_us": "advisory_meeting.jpg",
    "09_contact": "advisory_meeting.jpg"
}

def generate_highlight_cover(spec, output_path):
    """
    Renders a 1080x1080 ultra-luxury Instagram highlight cover.
    Uses real editorial photography background darkened with royal navy overlay.
    """
    CANVAS_SIZE = 2160
    canvas = Image.new('RGB', (CANVAS_SIZE, CANVAS_SIZE), color=COLOR_BG_DEEP)
    
    # Load authentic photo asset
    photo_file = PHOTO_MAP.get(spec["id"], "luxury_apartment.jpg")
    photo_path = os.path.join(r"branding\assets", photo_file)
    if os.path.exists(photo_path):
        raw_p = Image.open(photo_path).convert('RGB')
        # Crop to square
        min_dim = min(raw_p.width, raw_p.height)
        left = (raw_p.width - min_dim) // 2
        top = (raw_p.height - min_dim) // 2
        sq_p = raw_p.crop((left, top, left + min_dim, top + min_dim)).resize((CANVAS_SIZE, CANVAS_SIZE), Image.Resampling.LANCZOS)
        # Apply dark navy atmospheric tint overlay
        overlay = Image.new('RGBA', (CANVAS_SIZE, CANVAS_SIZE), (11, 23, 38, 185))
        sq_p_rgba = sq_p.convert('RGBA')
        sq_p_rgba.alpha_composite(overlay)
        canvas.paste(sq_p_rgba.convert('RGB'), (0, 0))
    else:
        draw_radial_gradient(canvas, center_color=(22, 54, 88), outer_color=(9, 18, 30))

    draw = ImageDraw.Draw(canvas)

    cx, cy = CANVAS_SIZE // 2, CANVAS_SIZE // 2
    scale = 2.0  # Because 2160 is 2x of 1080

    # 1. Outer Circular Ring System (Frames Instagram's circular mask perfectly)
    draw_luxury_rings(draw, cx, cy, radius=int(440 * scale), scale=scale)

    # 2. Concentric inner disc with dark backdrop for icon contrast
    inner_disc_r = int(370 * scale)
    draw.ellipse([cx - inner_disc_r, cy - inner_disc_r, cx + inner_disc_r, cy + inner_disc_r],
                 fill=(14, 34, 58), outline=COLOR_GOLD_DARK, width=int(3 * scale))

    # 3. Micro-accent: Top Pill Badge
    badge_text = spec["badge"]
    font_badge = get_font(int(24 * scale), bold=True)
    pill_w, pill_h = int(320 * scale), int(48 * scale)
    pill_top = cy - int(240 * scale)
    safe_rounded_rectangle(draw, [cx - pill_w//2, pill_top, cx + pill_w//2, pill_top + pill_h],
                           radius=int(24 * scale), fill=COLOR_NAVY_PRIMARY, outline=COLOR_GOLD, width=int(2 * scale))
    draw.text((cx, pill_top + int(10 * scale)), badge_text, fill=COLOR_GOLD_LIGHT, font=font_badge, anchor="mt")

    # 4. Main Vector Icon (Center)
    icon_cy = cy - int(20 * scale)
    draw_icon(draw, spec["icon"], cx, icon_cy, size=150 * scale)

    # 5. Highlight Title (Bold Gold Serif/Modern Sans)
    title_text = spec["title"]
    font_title = get_font(int(62 * scale), bold=True)
    draw.text((cx, cy + int(170 * scale)), title_text, fill=COLOR_GOLD_LIGHT, font=font_title, anchor="mt")

    # 6. Highlight Subtitle (Warm Cream)
    sub_text = spec["subtitle"]
    font_sub = get_font(int(28 * scale), bold=False)
    draw.text((cx, cy + int(245 * scale)), sub_text, fill=COLOR_CREAM, font=font_sub, anchor="mt")

    # Downsample with high quality Lanczos filter for razor-sharp antialiasing
    final_img = canvas.resize((1080, 1080), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    final_img.save(output_path, quality=95)
    return output_path


def generate_highlight_cover_fullscreen(spec, output_path):
    """
    Renders a 1080x1920 (9:16 vertical) full-bleed Story Cover.
    Eliminates black borders when viewed on mobile screens.
    The center emblem aligns with Instagram's circular profile cropper.
    """
    W, H = 2160, 3840  # 2x supersampling
    canvas = Image.new('RGB', (W, H), color=COLOR_BG_DEEP)

    # Blend authentic photo asset
    photo_file = PHOTO_MAP.get(spec["id"], "luxury_apartment.jpg")
    photo_path = os.path.join(r"branding\assets", photo_file)
    if os.path.exists(photo_path):
        raw_p = Image.open(photo_path).convert('RGB')
        # Scale to fill top 50%
        target_h = int(H * 0.55)
        scale_w = W / raw_p.width
        scale_h = target_h / raw_p.height
        s = max(scale_w, scale_h)
        nw, nh = int(raw_p.width * s), int(raw_p.height * s)
        resized_p = raw_p.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - W) // 2
        top = 0
        cropped = resized_p.crop((left, top, left + W, top + target_h))
        canvas.paste(cropped, (0, 0))

        # Smooth fade down into deep royal navy
        gradient = Image.new('RGBA', (W, target_h), (0, 0, 0, 0))
        g_draw = ImageDraw.Draw(gradient)
        fade_start = int(target_h * 0.3)
        for y in range(fade_start, target_h):
            alpha = int(255 * ((y - fade_start) / (target_h - fade_start)) ** 1.6)
            g_draw.line([(0, y), (W, y)], fill=(11, 23, 38, min(255, alpha)))
        canvas.paste(gradient, (0, 0), gradient)
    else:
        draw_radial_gradient(canvas, center_color=(24, 60, 96), outer_color=(9, 18, 30))

    draw = ImageDraw.Draw(canvas)

    cx, cy = W // 2, H // 2
    scale = 2.0

    # Top Brand Header Accent
    draw.line([(0, 0), (W, 0)], fill=COLOR_GOLD, width=int(14 * scale))
    
    font_brand_top = get_font(int(26 * scale), bold=True)
    draw.text((cx, int(140 * scale)), "🏛️ BANK AUCTION PROPERTIES • GUJARAT", fill=COLOR_GOLD_LIGHT, font=font_brand_top, anchor="mt")
    draw.line([(cx - int(250 * scale), int(185 * scale)), (cx + int(250 * scale), int(185 * scale))], fill=COLOR_GOLD_DARK, width=int(2 * scale))

    # Center Circular Emblem (Matches 1080x1080 cover layout)
    draw_luxury_rings(draw, cx, cy, radius=int(440 * scale), scale=scale)
    inner_disc_r = int(370 * scale)
    draw.ellipse([cx - inner_disc_r, cy - inner_disc_r, cx + inner_disc_r, cy + inner_disc_r],
                 fill=(14, 34, 58), outline=COLOR_GOLD_DARK, width=int(3 * scale))

    # Top Pill Badge
    badge_text = spec["badge"]
    font_badge = get_font(int(24 * scale), bold=True)
    pill_w, pill_h = int(320 * scale), int(48 * scale)
    pill_top = cy - int(240 * scale)
    safe_rounded_rectangle(draw, [cx - pill_w//2, pill_top, cx + pill_w//2, pill_top + pill_h],
                           radius=int(24 * scale), fill=COLOR_NAVY_PRIMARY, outline=COLOR_GOLD, width=int(2 * scale))
    draw.text((cx, pill_top + int(10 * scale)), badge_text, fill=COLOR_GOLD_LIGHT, font=font_badge, anchor="mt")

    # Main Vector Icon (Center)
    icon_cy = cy - int(20 * scale)
    draw_icon(draw, spec["icon"], cx, icon_cy, size=150 * scale)

    # Title & Subtitle inside emblem
    title_text = spec["title"]
    font_title = get_font(int(62 * scale), bold=True)
    draw.text((cx, cy + int(170 * scale)), title_text, fill=COLOR_GOLD_LIGHT, font=font_title, anchor="mt")

    sub_text = spec["subtitle"]
    font_sub = get_font(int(28 * scale), bold=False)
    draw.text((cx, cy + int(245 * scale)), sub_text, fill=COLOR_CREAM, font=font_sub, anchor="mt")

    # Bottom Story Prompts (Visible in full screen story view)
    font_bottom_cta = get_font(int(30 * scale), bold=True)
    font_bottom_sub = get_font(int(22 * scale), bold=False)

    bottom_pill_top = cy + int(600 * scale)
    safe_rounded_rectangle(draw, [cx - int(380 * scale), bottom_pill_top, cx + int(380 * scale), bottom_pill_top + int(64 * scale)],
                           radius=int(32 * scale), fill=COLOR_NAVY_PRIMARY, outline=COLOR_GOLD, width=int(2 * scale))
    draw.text((cx, bottom_pill_top + int(14 * scale)), "👉 TAP NEXT TO VIEW FULL GUIDE", fill=COLOR_GOLD_LIGHT, font=font_bottom_cta, anchor="mt")

    draw.text((cx, bottom_pill_top + int(95 * scale)), "Verified Deals • Legal Due Diligence • SARFAESI Advisory", fill=COLOR_MUTED, font=font_bottom_sub, anchor="mt")

    final_img = canvas.resize((1080, 1920), Image.Resampling.LANCZOS)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    final_img.save(output_path, quality=95)
    return output_path



# -------------------------------------------------------------------------
# HIGHLIGHT STORY SLIDES GENERATOR (1080x1920 Story Cards)
# -------------------------------------------------------------------------
STORY_SLIDE_CONTENTS = {
    "01_properties": {
        "tag": "LIVE AUCTIONS",
        "title": "Verified Bank Auction Deals",
        "lead": "Discover genuine residential & commercial properties under SARFAESI Act at 20% to 40% below market value.",
        "points": [
            ("🏛️ Direct Bank Notices", "Properties from SBI, BoB, HDFC, PNB, Canara & ICICI."),
            ("💎 Prime Residential", "2 BHK, 3 BHK, Penthouses & Villas across top localities."),
            ("📄 Verified Documents", "Reserve price, EMD amount, date and notice links provided."),
            ("🔔 Daily Fresh Deals", "Updated every single morning with latest auction announcements.")
        ],
        "cta": "DM 'DEAL' to get today's active property listings!"
    },
    "02_learn": {
        "tag": "BANK AUCTION SCHOOL",
        "title": "How Bank Auctions Work",
        "lead": "Everything you need to know about buying bank-seized properties with safety and clarity.",
        "points": [
            ("📚 What is SARFAESI?", "The legal framework banks use to recover dues by auctioning mortgaged properties."),
            ("💰 What is Reserve Price?", "The minimum bidding threshold set by certified bank valuers."),
            ("🔒 What is EMD?", "Earnest Money Deposit (usually 10%) required to register your bid. Refundable if you don't win."),
            ("🔑 Possession Types", "Understand Physical possession (vacant) vs Symbolic possession before you bid.")
        ],
        "cta": "Follow for daily 60-second Bank Auction Guides!"
    },
    "03_documents": {
        "tag": "BUYER CHECKLIST",
        "title": "Required Documents for Bidding",
        "lead": "Keep these ready before registering on the e-auction portal:",
        "points": [
            ("🆔 Identity & Address Proof", "Self-attested PAN Card & Aadhaar Card / Passport."),
            ("🏦 Bank Proof & KYC", "Cancelled cheque and updated bank statement for refund routing."),
            ("💳 EMD Remittance Proof", "RTGS/NEFT transaction UTR or Banker's Cheque / Demand Draft."),
            ("📝 Signed Tender Form", "Official Annexure-II / III bid application form.")
        ],
        "cta": "Need a document checklist PDF? DM 'DOCS'"
    },
    "04_process": {
        "tag": "AUCTION ROADMAP",
        "title": "5-Step Bank Auction Process",
        "lead": "A transparent step-by-step roadmap from discovery to clear ownership:",
        "points": [
            ("Step 1 • Identification", "Review auction notice, inspect property, and verify legal encumbrances."),
            ("Step 2 • EMD Submission", "Pay 10% EMD to the nodal bank account before the deadline."),
            ("Step 3 • Online Bidding", "Participate in e-auction on MSTC / e-Procurement portal."),
            ("Step 4 • Winning & 25% Payment", "Deposit 25% (including EMD) on the same or next working day."),
            ("Step 5 • Sale Certificate", "Pay remaining 75% within 15 days & receive registered Sale Certificate.")
        ],
        "cta": "Save this guide for your next auction participation!"
    },
    "05_locations": {
        "tag": "MARKET COVERAGE",
        "title": "Prime Locations in Gujarat",
        "lead": "Tracking high-potential bank auction opportunities across major Gujarat micro-markets:",
        "points": [
            ("📍 Ahmedabad Prime", "SG Highway, Bopal, Shela, Prahladnagar, Vaishno Devi, Chandkheda."),
            ("📍 Surat & South Gujarat", "Vesu, Adajan, Pal, Piplod & prime commercial zones."),
            ("📍 Vadodara & Central Gujarat", "Alkapuri, Vasna-Bhayli, Gotri & Industrial belts."),
            ("📍 Rajkot & Saurashtra", "Kalawad Road, 150ft Ring Road, University Road.")
        ],
        "cta": "Looking in a specific city? DM your preferred location!"
    },
    "06_faq": {
        "tag": "FREQUENT QUESTIONS",
        "title": "Bank Auction FAQs Answered",
        "lead": "Quick answers to the most common auction buyer questions:",
        "points": [
            ("Can I get a home loan?", "YES! Most nationalized & private banks finance auction properties once 25% is paid."),
            ("What if I don't win the auction?", "Your entire 10% EMD is safely refunded back to your bank within 48-72 hours."),
            ("Can I inspect the property?", "YES. Banks schedule official public inspection dates mentioned in the notice."),
            ("Are past electricity/tax dues clear?", "Always check the notice terms; some banks adjust, while others state 'As-Is-Where-Is'.")
        ],
        "cta": "Have another question? Ask in our DMs anytime!"
    },
    "07_safety": {
        "tag": "DUE DILIGENCE",
        "title": "Safety & Due Diligence Checks",
        "lead": "Protect your capital with our rigorous 4-pillar verification framework:",
        "points": [
            ("🛡️ 1. Physical Possession Check", "Verify whether the bank has physical vacant possession or symbolic possession."),
            ("📜 2. 30-Year Title Search", "Search sub-registrar records to verify clear chain of title documents."),
            ("⚖️ 3. DRT & Court Clearances", "Confirm no active status-quo stays by the borrower in Debt Recovery Tribunal."),
            ("🔍 4. Encumbrance Certificate", "Check for any unpaid municipal taxes, society dues, or utility arrears.")
        ],
        "cta": "Bid with 100% confidence. Safety always comes first."
    },
    "08_about_us": {
        "tag": "OUR MISSION",
        "title": "About Bank Auction Deals",
        "lead": "Gujarat's trusted portal for verified bank auction opportunities and deal advisory.",
        "points": [
            ("🎯 Transparent Discovery", "Aggregating genuine bank notices into easy-to-read listings."),
            ("🤝 Full-Spectrum Guidance", "Helping home buyers & investors navigate notices, bidding & paperwork."),
            ("⚖️ High Integrity", "Strictly verified notices — no speculative hype or unverified claims."),
            ("📍 Local Gujarat Expertise", "Deep ground knowledge across Ahmedabad and major Gujarat cities.")
        ],
        "cta": "Follow @bankauctions_deals & build smart wealth!"
    },
    "09_contact": {
        "tag": "GET IN TOUCH",
        "title": "Connect With Our Advisory Desk",
        "lead": "Ready to explore live auction properties or need guidance on an upcoming bidding?",
        "points": [
            ("💬 WhatsApp Support", "Get instant property PDF notices and deal alerts on your phone."),
            ("📩 Direct Instagram DM", "Send us 'DEAL' or message us your required budget & city."),
            ("🌐 Official Listings", "Visit our web portal for daily updated search and auction alerts."),
            ("⏰ Response Time", "Our property advisory team typically replies within 15-30 minutes.")
        ],
        "cta": "👉 Tap Link in Bio or DM 'DEAL' Now!"
    }
}

def generate_highlight_story(spec, output_path):
    """
    Renders a 1080x1920 Story Card to accompany the highlight.
    """
    WIDTH, HEIGHT = 1080, 1920
    canvas = Image.new('RGB', (WIDTH, HEIGHT), color=COLOR_BG_DEEP)
    draw_radial_gradient(canvas, center_color=(20, 50, 82), outer_color=(9, 18, 30))
    draw = ImageDraw.Draw(canvas)

    slide_data = STORY_SLIDE_CONTENTS.get(spec["id"], {})

    # Top Brand Header
    draw.line([(0, 0), (WIDTH, 0)], fill=COLOR_GOLD, width=16)

    # 1. Header Tag Pill
    tag_text = slide_data.get("tag", spec["badge"])
    font_tag = get_font(22, bold=True)
    draw.rounded_rectangle([70, 90, 480, 145], radius=28, fill=COLOR_NAVY_PRIMARY, outline=COLOR_GOLD, width=2)
    draw.text((275, 105), tag_text, fill=COLOR_GOLD_LIGHT, font=font_tag, anchor="mt")

    # Center Brand Emblem & Mini Icon
    emblem_box = (WIDTH - 170, 75, WIDTH - 70, 175)
    draw.ellipse(emblem_box, fill=COLOR_NAVY_PRIMARY, outline=COLOR_GOLD, width=2)
    draw_icon(draw, spec["icon"], WIDTH - 120, 125, size=24)

    # 2. Main Title & Lead
    font_headline = get_font(44, bold=True)
    font_lead = get_font(24, bold=False)
    
    title_text = slide_data.get("title", spec["title"])
    draw.text((70, 195), title_text, fill=COLOR_CREAM, font=font_headline)
    
    lead_text = slide_data.get("lead", "")
    # Word wrap lead text
    y_lead = 270
    words = lead_text.split()
    lines = []
    curr = []
    for w in words:
        curr.append(w)
        line = " ".join(curr)
        if len(line) > 52:
            lines.append(" ".join(curr[:-1]))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
    for line in lines:
        draw.text((70, y_lead), line, fill=COLOR_MUTED, font=font_lead)
        y_lead += 34

    # 3. Informational Point Cards (Glassmorphism dark navy cards with gold accent)
    card_y = y_lead + 40
    points = slide_data.get("points", [])
    font_p_title = get_font(26, bold=True)
    font_p_desc = get_font(21, bold=False)

    for p_title, p_desc in points:
        card_h = 175
        draw.rounded_rectangle([70, card_y, WIDTH - 70, card_y + card_h], radius=18,
                               fill=(17, 36, 62), outline=COLOR_GOLD_DARK, width=2)
        # Gold accent bar on card left
        draw.rounded_rectangle([70, card_y, 82, card_y + card_h], radius=4, fill=COLOR_GOLD)
        
        # Point Title
        draw.text((105, card_y + 24), p_title, fill=COLOR_GOLD_LIGHT, font=font_p_title)
        
        # Point Description with wrap
        desc_y = card_y + 68
        d_words = p_desc.split()
        d_lines = []
        d_curr = []
        for dw in d_words:
            d_curr.append(dw)
            if len(" ".join(d_curr)) > 48:
                d_lines.append(" ".join(d_curr[:-1]))
                d_curr = [dw]
        if d_curr:
            d_lines.append(" ".join(d_curr))
        for dl in d_lines:
            draw.text((105, desc_y), dl, fill=COLOR_CREAM, font=font_p_desc)
            desc_y += 30
            
        card_y += card_h + 22

    # 4. CTA Bottom Banner
    cta_text = slide_data.get("cta", "DM 'DEAL' for more details")
    cta_box = (70, HEIGHT - 220, WIDTH - 70, HEIGHT - 100)
    draw.rounded_rectangle(cta_box, radius=24, fill=COLOR_GOLD, outline=COLOR_CREAM, width=2)
    font_cta = get_font(30, bold=True)
    draw.text((WIDTH // 2, HEIGHT - 172), cta_text, fill=COLOR_BG_DEEP, font=font_cta, anchor="mt")

    # Bottom watermark
    font_watermark = get_font(20, bold=False)
    draw.text((WIDTH // 2, HEIGHT - 65), "BANK AUCTION PROPERTIES • GUJARAT", fill=COLOR_MUTED, font=font_watermark, anchor="mt")

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    canvas.save(output_path, quality=95)
    return output_path

def generate_all_highlights():
    base_dir = r"branding\highlights"
    covers_dir = os.path.join(base_dir, "covers")
    covers_fs_dir = os.path.join(base_dir, "covers_fullscreen")
    stories_dir = os.path.join(base_dir, "stories")
    os.makedirs(covers_dir, exist_ok=True)
    os.makedirs(covers_fs_dir, exist_ok=True)
    os.makedirs(stories_dir, exist_ok=True)

    results = []
    print(f"Generating {len(HIGHLIGHT_SPECS)} Luxury Instagram Highlight Covers and Stories...")
    for spec in HIGHLIGHT_SPECS:
        cover_path = os.path.join(covers_dir, f"{spec['id']}_cover.jpg")
        cover_fs_path = os.path.join(covers_fs_dir, f"{spec['id']}_cover_fullscreen.jpg")
        story_path = os.path.join(stories_dir, f"{spec['id']}_story.jpg")
        generate_highlight_cover(spec, cover_path)
        generate_highlight_cover_fullscreen(spec, cover_fs_path)
        generate_highlight_story(spec, story_path)
        results.append({
            "spec": spec,
            "cover": cover_path,
            "cover_fullscreen": cover_fs_path,
            "story": story_path
        })
        print(f"  ✓ Created: {spec['title']} ({spec['subtitle']})")
    
    print(f"Successfully generated all {len(results)} highlights in '{base_dir}'!")
    return results

if __name__ == "__main__":
    generate_all_highlights()
