import os
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

# -------------------------------------------------------------------------
# COLOR PALETTE (From User Benchmark Images)
# -------------------------------------------------------------------------
COLOR_BG_DARK = (10, 22, 37)         # Deep Royal Navy #0A1625
COLOR_BG_MID = (16, 42, 67)          # Primary Brand Navy #102A43
COLOR_CARD_NAVY = (19, 44, 72)       # Card Navy with subtle elevation
COLOR_GOLD = (214, 166, 66)          # Metallic Gold #D6A642
COLOR_GOLD_LIGHT = (245, 212, 138)   # Bright Gold Accent #F5D48A
COLOR_WHITE = (255, 255, 255)        # Pure Crisp White
COLOR_CREAM = (246, 243, 234)        # Soft Warm Cream
COLOR_MUTED = (160, 178, 198)        # Slate Blue / Body Text
COLOR_BLUE_PILL = (24, 76, 120)      # Step Pill Blue
COLOR_BORDER = (214, 166, 66, 100)   # Semi-transparent Gold

ASSETS_DIR = Path("branding/assets")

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

def wrap_text(text, max_chars=44):
    words = text.split()
    lines = []
    curr = []
    for w in words:
        curr.append(w)
        if len(" ".join(curr)) > max_chars:
            lines.append(" ".join(curr[:-1]))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
    return lines

def load_and_crop_photo(photo_name, target_w=1080, target_h=780):
    photo_path = ASSETS_DIR / photo_name
    if not photo_path.exists():
        # Fallback to any available photo
        for fallback in ["luxury_apartment.jpg", "emd_financial.jpg", "documents_checklist.jpg"]:
            alt = ASSETS_DIR / fallback
            if alt.exists():
                photo_path = alt
                break
    if not photo_path.exists():
        return None

    img = Image.open(photo_path).convert('RGB')
    img_ratio = img.width / img.height
    target_ratio = target_w / target_h

    if img_ratio > target_ratio:
        nh = target_h
        nw = int(nh * img_ratio)
    else:
        nw = target_w
        nh = int(nw / img_ratio)

    resized = img.resize((nw, nh), Image.Resampling.LANCZOS)
    left = (nw - target_w) // 2
    top = (nh - target_h) // 2
    return resized.crop((left, top, left + target_w, top + target_h))

# -------------------------------------------------------------------------
# CORE RENDERER: EDITORIAL REAL PHOTOGRAPHY STORY TEMPLATE
# -------------------------------------------------------------------------
def render_editorial_story(
    series_name,
    story_num,
    total_stories,
    badge,
    title,
    subtitle,
    photo_name,
    main_points=None,
    highlight_card=None,
    important_note=None,
    cta_text="DM 'DEAL' FOR COMPLETE DETAILS"
):
    W, H = 1080, 1920
    canvas = Image.new('RGB', (W, H), color=COLOR_BG_DARK)

    # 1. Top Real Photograph with Smooth Gradient Blend
    PHOTO_H = 780
    photo = load_and_crop_photo(photo_name, target_w=W, target_h=PHOTO_H)
    if photo:
        canvas.paste(photo, (0, 0))
        # Gradient overlay from middle to bottom of photo
        gradient = Image.new('RGBA', (W, PHOTO_H), (0, 0, 0, 0))
        g_draw = ImageDraw.Draw(gradient)
        fade_start = int(PHOTO_H * 0.40)
        for y in range(fade_start, PHOTO_H):
            alpha = int(255 * ((y - fade_start) / (PHOTO_H - fade_start)) ** 1.8)
            g_draw.line([(0, y), (W, y)], fill=(COLOR_BG_DARK[0], COLOR_BG_DARK[1], COLOR_BG_DARK[2], min(255, alpha)))
        canvas.paste(gradient, (0, 0), gradient)

    draw = ImageDraw.Draw(canvas)

    # Decorative top bar
    draw.line([(0, 0), (W, 0)], fill=COLOR_GOLD, width=14)

    # 2. Floating Header Badges on Photo
    badge_y = 55
    # Category Pill
    font_badge = get_font(20, bold=True)
    safe_rounded_rectangle(draw, [60, badge_y, 440, badge_y + 46], radius=23,
                           fill=(10, 22, 37, 220), outline=COLOR_GOLD, width=2)
    draw.text((250, badge_y + 11), badge.upper(), fill=COLOR_GOLD_LIGHT, font=font_badge, anchor="mt")

    # Step Tracker Pill (e.g. "01 / 07")
    step_str = f"{story_num:02d} / {total_stories:02d}"
    font_step = get_font(20, bold=True)
    safe_rounded_rectangle(draw, [W - 190, badge_y, W - 60, badge_y + 46], radius=23,
                           fill=(16, 42, 67, 220), outline=COLOR_MUTED, width=1)
    draw.text((W - 125, badge_y + 11), step_str, fill=COLOR_WHITE, font=font_step, anchor="mt")

    # Series Name Tag
    draw.text((65, PHOTO_H - 100), series_name.upper(), fill=COLOR_GOLD_LIGHT, font=get_font(22, bold=True))

    # 3. Typography Section (Lower Half)
    content_y = PHOTO_H - 45

    # Main Headline
    font_title = get_font(46, bold=True)
    t_lines = wrap_text(title, max_chars=34)
    for tl in t_lines:
        draw.text((60, content_y), tl, fill=COLOR_WHITE, font=font_title)
        content_y += 58

    # Subtitle / Definition
    if subtitle:
        content_y += 6
        font_sub = get_font(23, bold=False)
        s_lines = wrap_text(subtitle, max_chars=46)
        for sl in s_lines:
            draw.text((60, content_y), sl, fill=COLOR_CREAM, font=font_sub)
            content_y += 34
        content_y += 24

    # 4. Optional Special Highlight Card (e.g. What is EMD / Devkrupa Glory Price)
    if highlight_card:
        hl_title = highlight_card.get("title", "")
        hl_val = highlight_card.get("value", "")
        hl_sub = highlight_card.get("sub", "")
        
        card_h = 160
        safe_rounded_rectangle(draw, [60, content_y, W - 60, content_y + card_h], radius=18,
                               fill=(19, 44, 72), outline=COLOR_GOLD, width=2)
        draw.text((95, content_y + 20), hl_title.upper(), fill=COLOR_MUTED, font=get_font(20, bold=True))
        draw.text((95, content_y + 52), hl_val, fill=COLOR_GOLD_LIGHT, font=get_font(48, bold=True))
        if hl_sub:
            draw.text((95, content_y + 115), hl_sub, fill=(52, 211, 153), font=get_font(22, bold=True))
        content_y += card_h + 24

    # 5. Numbered List or Point Cards (Clean, just like minimal_navy_guide.jpg reference)
    if main_points:
        font_pt_title = get_font(23, bold=True)
        font_pt_body = get_font(20, bold=False)
        font_num = get_font(18, bold=True)

        for idx, pt in enumerate(main_points, 1):
            if isinstance(pt, (tuple, list)):
                p_label, p_text = pt[0], pt[1]
            elif isinstance(pt, dict):
                p_label, p_text = pt.get("title", ""), pt.get("body", "")
            else:
                p_label, p_text = str(pt), ""

            b_lines = wrap_text(p_text, max_chars=44) if p_text else []
            card_h = 68 + len(b_lines) * 28 if p_text else 62

            # Background pill container
            safe_rounded_rectangle(draw, [60, content_y, W - 60, content_y + card_h], radius=14,
                                   fill=COLOR_CARD_NAVY, outline=COLOR_BORDER, width=1)
            
            # Number Badge Pill (e.g. "01")
            num_w, num_h = 48, 38
            safe_rounded_rectangle(draw, [80, content_y + 12, 80 + num_w, content_y + 12 + num_h],
                                   radius=8, fill=COLOR_BLUE_PILL, outline=COLOR_GOLD, width=1)
            draw.text((80 + num_w//2, content_y + 19), f"{idx:02d}", fill=COLOR_WHITE, font=font_num, anchor="mt")

            # Point Title
            draw.text((148, content_y + 16), p_label, fill=COLOR_GOLD_LIGHT, font=font_pt_title)
            
            # Point Body lines
            text_y = content_y + 50
            for bl in b_lines:
                draw.text((148, text_y), bl, fill=COLOR_CREAM, font=font_pt_body)
                text_y += 28

            content_y += card_h + 14

    # 6. Important Notice Box (if specified)
    if important_note:
        note_lines = wrap_text(important_note, max_chars=46)
        note_h = 50 + len(note_lines) * 28
        safe_rounded_rectangle(draw, [60, content_y, W - 60, content_y + note_h], radius=14,
                               fill=(30, 25, 20), outline=(245, 158, 11), width=1)
        draw.text((85, content_y + 14), "⚠️ IMPORTANT LEGAL NOTE:", fill=(245, 158, 11), font=get_font(20, bold=True))
        ny = content_y + 44
        for nl in note_lines:
            draw.text((85, ny), nl, fill=COLOR_CREAM, font=get_font(19, bold=False))
            ny += 28
        content_y += note_h + 20

    # 7. Action CTA Button (Bottom Banner)
    cta_box = [60, H - 200, W - 60, H - 95]
    safe_rounded_rectangle(draw, cta_box, radius=24, fill=COLOR_GOLD, outline=COLOR_CREAM, width=2)
    draw.text((W // 2, H - 150), cta_text, fill=COLOR_BG_DARK, font=get_font(30, bold=True), anchor="mt")

    # Watermark
    draw.text((W // 2, H - 52), "@bankauctions_deals • Gujarat Real Estate Advisory", fill=COLOR_MUTED, font=get_font(18, bold=False), anchor="mt")

    return canvas


# -------------------------------------------------------------------------
# COMPLETE CONTENT SPECIFICATIONS (MATCHING USER REQUEST EXACTLY)
# -------------------------------------------------------------------------
STORIES_DATA = {
    # ---------------------------------------------------------------------
    # 1. PROPERTIES
    # ---------------------------------------------------------------------
    "01_properties": {
        "name": "Properties",
        "badge": "Property Listings",
        "photo": "luxury_apartment.jpg",
        "stories": [
            {
                "badge": "Property Listings",
                "title": "Welcome to our Property Listings",
                "subtitle": "Discover verified bank auction opportunities across Gujarat.",
                "photo": "luxury_apartment.jpg",
                "points": [
                    ("🏛️ Verified Opportunities", "Direct SARFAESI notices from leading PSU & private banks."),
                    ("📍 Prime Gujarat Cities", "Ahmedabad, Gandhinagar, Surat, Vadodara & Rajkot."),
                    ("💰 20% to 40% Discounts", "Attractive reserve prices based on certified bank valuations.")
                ],
                "cta": "👉 Tap Next to View Latest Deal"
            },
            {
                "badge": "Ahmedabad Deal",
                "title": "Latest Ahmedabad Property Auction",
                "subtitle": "High-demand residential apartment in prime western Ahmedabad:",
                "photo": "luxury_apartment.jpg",
                "highlight_card": {
                    "title": "Upcoming Auction",
                    "value": "Vaishno Devi Circle",
                    "sub": "Ahmedabad • Prime SG Highway Corridor"
                },
                "points": [
                    ("🏢 Property Type", "3 BHK Luxury High-Rise Apartment."),
                    ("📍 Prime Location", "Vaishno Devi Circle, SG Highway, Ahmedabad.")
                ],
                "cta": "DM 'DEAL' for Notice PDF"
            },
            {
                "badge": "Featured Property",
                "title": "Devkrupa Glory • 3 BHK",
                "subtitle": "Vaishno Devi Circle, SG Highway, Ahmedabad",
                "photo": "luxury_villa.jpg",
                "points": [
                    ("🏢 Property Name", "Devkrupa Glory"),
                    ("📍 Exact Locality", "Near Vaishno Devi Circle, SG Highway, Ahmedabad"),
                    ("📐 Configuration", "3 BHK Luxury Apartment with reserved parking & amenities")
                ],
                "cta": "DM 'DEAL' for Video Walkthrough"
            },
            {
                "badge": "Valuation & Upside",
                "title": "Reserve Price vs Market Value",
                "subtitle": "Acquire below current prevailing society prices:",
                "photo": "luxury_apartment.jpg",
                "highlight_card": {
                    "title": "Auction Reserve Price",
                    "value": "₹ 48.50 Lakhs",
                    "sub": "Est. Market Value: ₹ 65.00 Lakhs (+₹ 16.5L Upside)"
                },
                "important_note": "Always verify official sale notice, title, encumbrances & possession before bidding.",
                "cta": "DM 'DEAL' for Full Valuation"
            },
            {
                "badge": "Auction Schedule",
                "title": "Bank Name, Auction Date & EMD",
                "subtitle": "Official parameters from the bank sale notice:",
                "photo": "emd_financial.jpg",
                "points": [
                    ("🏦 Bank Name", "State Bank of India (SBI)"),
                    ("📅 Auction Date", "28 November 2026 (11:00 AM - 01:00 PM)"),
                    ("💳 EMD Amount (10%)", "₹ 4,85,000 (Refundable if outbid)")
                ],
                "cta": "DM 'DEAL' for Bidding Link"
            },
            {
                "badge": "Inspection & Keys",
                "title": "Possession Status & Inspection",
                "subtitle": "Crucial physical verification details:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🔑 Possession Status", "PHYSICAL POSSESSION (Vacant handover by bank)"),
                    ("👁️ Property Inspection", "Official public inspection on 21 & 24 November 2026"),
                    ("📋 Officer Contact", "Authorized Nodal Officer details provided in notice")
                ],
                "cta": "DM 'INSPECT' for Officer Contact"
            },
            {
                "badge": "Get Details",
                "title": "Want Complete Property Details?",
                "subtitle": "Get the official bank notice, tender form & property photos:",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("📩 Send DM 'DEAL'", "Receive instant property notice PDF on WhatsApp / DM."),
                    ("🤝 End-to-End Advisory", "Complete assistance from EMD deposit to possession.")
                ],
                "cta": "👉 DM 'DEAL' NOW"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 2. LEARN (Bank Auction School)
    # ---------------------------------------------------------------------
    "02_learn": {
        "name": "Bank Auction School",
        "badge": "Auction Education",
        "photo": "emd_financial.jpg",
        "stories": [
            {
                "badge": "Bank Auction School • 01",
                "title": "What is a Bank Auction?",
                "subtitle": "Bank sells secured property to recover outstanding dues under SARFAESI Act.",
                "photo": "emd_financial.jpg",
                "points": [
                    ("🏛️ Legal Foundation", "Conducted when borrower defaults on a secured mortgage loan."),
                    ("📜 Official Title", "Bank issues statutory registered Sale Certificate to buyer.")
                ],
                "cta": "Next: Why Bank Auctions?"
            },
            {
                "badge": "Bank Auction School • 02",
                "title": "Why Bank Auctions?",
                "subtitle": "Loan defaults and recovery proceedings:",
                "photo": "emd_financial.jpg",
                "points": [
                    ("💰 20% to 40% Savings", "Priced to recover debt, not to generate speculative market profits."),
                    ("📄 Bank-Verified Origins", "Property was originally scrutinized and accepted as security.")
                ],
                "cta": "Next: What is EMD?"
            },
            {
                "badge": "Bank Auction School • 03",
                "title": "WHAT IS EMD?",
                "subtitle": "Earnest Money Deposit paid to participate in auction:",
                "photo": "emd_financial.jpg",
                "highlight_card": {
                    "title": "Earnest Money Deposit (EMD)",
                    "value": "10% of Reserve Price",
                    "sub": "100% Refundable if you don't win"
                },
                "important_note": "The amount, deadline and refund conditions depend on the official auction notice. Follow us for more auction knowledge!",
                "cta": "Follow for Daily Auction Knowledge"
            },
            {
                "badge": "Bank Auction School • 04",
                "title": "What is the Reserve Price?",
                "subtitle": "Minimum reserve price set by the bank:",
                "photo": "emd_financial.jpg",
                "points": [
                    ("📊 Certified Bank Valuers", "Calculated based on fair market value & realizable distress value."),
                    ("🎯 Bidding Starting Point", "No bid below this threshold is legally accepted by the bank.")
                ],
                "cta": "Next: Bid Increment"
            },
            {
                "badge": "Bank Auction School • 05",
                "title": "What is a Bid Increment?",
                "subtitle": "Minimum amount by which a bid must increase:",
                "photo": "emd_financial.jpg",
                "points": [
                    ("💵 Fixed Increment Slabs", "Usually ₹10,000, ₹25,000 or ₹50,000 per bid step."),
                    ("⏱️ Auto-Extension", "Bids in the last 5 minutes extend the auction timer by 5 minutes.")
                ],
                "cta": "Next: Physical Possession"
            },
            {
                "badge": "Bank Auction School • 06",
                "title": "Physical Possession Explained",
                "subtitle": "Bank states that physical possession is available:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🔑 Vacant Possession", "Bank has physical custody of the locks and property keys."),
                    ("🏡 Immediate Handover", "You receive keys directly upon completing the full payment.")
                ],
                "cta": "Next: Symbolic Possession"
            },
            {
                "badge": "Bank Auction School • 07",
                "title": "Symbolic Possession Explained",
                "subtitle": "Bank has symbolic possession; physical handover may need further steps:",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("📜 Legal Notice Served", "Bank holds legal title, but borrower/tenant still occupies premises."),
                    ("⚖️ Sec 14 DM Order", "Bank must obtain magistrate order to take physical handover.")
                ],
                "cta": "Next: How E-Auctions Work"
            },
            {
                "badge": "Bank Auction School • 08",
                "title": "How E-Auctions Work",
                "subtitle": "Online bidding on MSTC & official bank portals:",
                "photo": "process_steps.jpg",
                "points": [
                    ("💻 100% Online", "Participate securely from home using your laptop or smartphone."),
                    ("🛡️ Transparent & Regulated", "Governed by strict RBI & SARFAESI security standards.")
                ],
                "cta": "👉 Follow @bankauctions_deals for More"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 3. DOCUMENTS (Buyer Checklist)
    # ---------------------------------------------------------------------
    "03_documents": {
        "name": "Documents",
        "badge": "Buyer Checklist",
        "photo": "documents_checklist.jpg",
        "stories": [
            {
                "badge": "Documents Checklist • 01",
                "title": "1. Auction Notice",
                "subtitle": "Read the bank's complete sale notice:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📰 Official Public Ad", "Read the complete published notice in English & Gujarati newspapers."),
                    ("🔍 Scrutinize Terms", "Verify borrower dues, property boundaries & nodal account numbers.")
                ],
                "cta": "Next: Title Documents"
            },
            {
                "badge": "Documents Checklist • 02",
                "title": "2. Title Documents",
                "subtitle": "Check ownership and title history:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📜 30-Year Chain of Title", "Examine previous registered sale deeds, gift deeds & mutation entries."),
                    ("🏛️ Bank Custody", "Confirm bank physically possesses the original title deeds.")
                ],
                "cta": "Next: Encumbrance Certificate"
            },
            {
                "badge": "Documents Checklist • 03",
                "title": "3. Encumbrance Certificate",
                "subtitle": "Check registered charges and other claims:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🔍 Sub-Registrar Search", "Check Form 15/16 records for any undisclosed mortgages or liens."),
                    ("🚫 Court Attachment Check", "Verify no status quo injunctions from civil courts.")
                ],
                "cta": "Next: Property Tax Dues"
            },
            {
                "badge": "Documents Checklist • 04",
                "title": "4. Property Tax Receipts",
                "subtitle": "Check outstanding municipal dues:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🏛️ Municipal Assessments", "Verify AMC / AUDA municipal tax ledger for pending arrears."),
                    ("💡 Payment Terms", "Check notice: does bank pay past arrears or does buyer bear them?")
                ],
                "cta": "Next: Society Dues"
            },
            {
                "badge": "Documents Checklist • 05",
                "title": "5. Society Dues & NOC",
                "subtitle": "Verify maintenance and other outstanding payments:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🏢 Maintenance Arrears", "Check with society secretary for any pending maintenance dues."),
                    ("📄 Transfer Formalities", "Confirm society transfer fees & share certificate handover.")
                ],
                "cta": "Next: Approved Plan"
            },
            {
                "badge": "Documents Checklist • 06",
                "title": "6. Approved Building Plan",
                "subtitle": "Check building approvals and relevant permissions:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📐 AUDA Sanctioned Map", "Confirm construction matches legal sanctioned plans."),
                    ("🏗️ BU Permission", "Valid Building Use (BU) permission is vital for future loans & resale.")
                ],
                "cta": "Next: Legal Verification"
            },
            {
                "badge": "Documents Checklist • 07",
                "title": "7. Legal Verification",
                "subtitle": "Get documents reviewed by a qualified property lawyer:",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("⚖️ Professional Legal Due Diligence", "Independent advocate review gives 100% security.")
                ],
                "important_note": "Important: Never suggest that checking just these documents guarantees a clear title. The actual checks depend on the property and auction terms.",
                "cta": "DM 'DOCS' for Checklist PDF"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 4. PROCESS (Auction Process Explained)
    # ---------------------------------------------------------------------
    "04_process": {
        "name": "Process",
        "badge": "Auction Roadmap",
        "photo": "process_steps.jpg",
        "stories": [
            {
                "badge": "Step 1 of 7",
                "title": "1. Find a Property",
                "subtitle": "Identify a suitable property and obtain its official auction notice.",
                "photo": "process_steps.jpg",
                "points": [
                    ("🔎 Browse Verified Notices", "Follow our daily updates for verified SARFAESI deals across Gujarat."),
                    ("🎯 Match Your Budget", "Filter by locality, configuration & reserve price.")
                ],
                "cta": "Next: Step 2 Read Notice"
            },
            {
                "badge": "Step 2 of 7",
                "title": "2. Read the Notice",
                "subtitle": "Understand reserve price, EMD, deadlines and conditions.",
                "photo": "process_steps.jpg",
                "points": [
                    ("📋 Scrutinize Terms", "Note reserve price, EMD cut-off date & auction portal."),
                    ("⚖️ Terms of Sale", "Check whether sold on 'As is where is' or 'Whatever there is' basis.")
                ],
                "cta": "Next: Step 3 Inspect Property"
            },
            {
                "badge": "Step 3 of 7",
                "title": "3. Inspect the Property",
                "subtitle": "Arrange inspection according to the bank's schedule.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("👁️ On-Site Visit", "Inspect construction quality, parking & neighbourhood on scheduled day."),
                    ("🔑 Accompanied by Officer", "Bank representative opens premises during inspection window.")
                ],
                "cta": "Next: Step 4 Legal Verification"
            },
            {
                "badge": "Step 4 of 7",
                "title": "4. Legal Verification",
                "subtitle": "Get title and other relevant documents reviewed.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📜 Title Search", "Confirm 30-year chain of title & municipal approvals."),
                    ("⚖️ DRT Clearance", "Ensure borrower has no active stay orders in Debt Recovery Tribunal.")
                ],
                "cta": "Next: Step 5 Register for Auction"
            },
            {
                "badge": "Step 5 of 7",
                "title": "5. Register for Auction",
                "subtitle": "Complete registration and submit EMD as required.",
                "photo": "emd_financial.jpg",
                "points": [
                    ("💻 KYC Verification", "Upload PAN, Aadhaar & bank details to the auction portal."),
                    ("💳 Remit 10% EMD", "Pay via RTGS/NEFT to the bank's nodal branch account.")
                ],
                "cta": "Next: Step 6 Participate in Bidding"
            },
            {
                "badge": "Step 6 of 7",
                "title": "6. Participate in Bidding",
                "subtitle": "Bid online according to the auction rules.",
                "photo": "process_steps.jpg",
                "points": [
                    ("🖥️ Live Auction Screen", "Bidding opens at Reserve Price. Raise bids in increment slabs."),
                    ("🎯 Maintain Discipline", "Stick to your pre-decided ceiling price — never bid emotionally.")
                ],
                "cta": "Next: Step 7 Payment & Possession"
            },
            {
                "badge": "Step 7 of 7",
                "title": "7. Payment and Possession",
                "subtitle": "If successful, follow payment deadlines and possession procedures specified by the bank.",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("💳 Day 1: 25% Deposit", "Pay balance 15% immediately (10% EMD is adjusted)."),
                    ("📅 Day 15: Balance 75%", "Pay remaining 75% within 15 days."),
                    ("📜 Sale Certificate", "Receive registered statutory Sale Certificate & physical keys.")
                ],
                "cta": "👉 Save This 7-Step Guide!"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 5. LOCATIONS
    # ---------------------------------------------------------------------
    "05_locations": {
        "name": "Locations",
        "badge": "Gujarat Markets",
        "photo": "luxury_building_modern.jpg",
        "stories": [
            {
                "badge": "Locations • 01",
                "title": "Bank Auctions in Ahmedabad",
                "subtitle": "Ahmedabad is Gujarat's premier property auction market:",
                "photo": "luxury_building_modern.jpg",
                "points": [
                    ("🏙️ High Deal Volume", "Dozens of fresh bank notices announced every month."),
                    ("📈 Strong Capital Appreciation", "Expanding infrastructure, metro rail & educational institutions.")
                ],
                "cta": "Next: SG Highway"
            },
            {
                "badge": "Locations • 02",
                "title": "SG Highway Corridor",
                "subtitle": "Ahmedabad's luxury corporate & high-rise avenue:",
                "photo": "luxury_apartment.jpg",
                "points": [
                    ("🏢 Commercial Hub", "Home to tech parks, luxury malls & premium hotels."),
                    ("💎 Luxury 3 & 4 BHKs", "Bank auction flats available at major discounts.")
                ],
                "cta": "Next: Satellite / Prahlad Nagar"
            },
            {
                "badge": "Locations • 03",
                "title": "Satellite & Prahlad Nagar",
                "subtitle": "Prime western residential & corporate district:",
                "photo": "luxury_villa.jpg",
                "points": [
                    ("🌳 Established Neighbourhood", "High-demand resale zone with schools, hospitals & parks."),
                    ("💼 Premium Resale Value", "Strong rental demand from corporate executives.")
                ],
                "cta": "Next: Gota & Vaishno Devi"
            },
            {
                "badge": "Locations • 04",
                "title": "Gota & Vaishno Devi Circle",
                "subtitle": "Northern growth hub connecting Ahmedabad to Gandhinagar:",
                "photo": "luxury_apartment.jpg",
                "points": [
                    ("🚀 High Appreciation Zone", "Immediate access to SG Highway & SP Ring Road."),
                    ("🏡 Modern Gated Townships", "Attractive reserve prices on 2 & 3 BHK flats.")
                ],
                "cta": "Next: Bopal & South Bopal"
            },
            {
                "badge": "Locations • 05",
                "title": "Bopal & South Bopal",
                "subtitle": "The family residential haven of Ahmedabad:",
                "photo": "luxury_villa.jpg",
                "points": [
                    ("🏡 Family Living", "Gated communities with clubhouses, schools & supermarkets."),
                    ("💰 Budget-Friendly Reserve Prices", "2 BHK auction deals starting from ₹28–38 Lakhs.")
                ],
                "cta": "Next: Gandhinagar Hub"
            },
            {
                "badge": "Locations • 06",
                "title": "Gandhinagar & GIFT City Hub",
                "subtitle": "Gujarat's capital and international financial corridor:",
                "photo": "luxury_building_modern.jpg",
                "points": [
                    ("🌐 GIFT City Growth", "Surging demand for residential housing from international finance firms."),
                    ("🌳 Planned Green Sectors", "Wide avenues, high quality of life & strong capital gains.")
                ],
                "cta": "Next: Surat & Vadodara"
            },
            {
                "badge": "Locations • 07",
                "title": "Surat, Vadodara & Rajkot",
                "subtitle": "Statewide opportunities across Gujarat's growth hubs:",
                "photo": "luxury_apartment.jpg",
                "points": [
                    ("💎 Surat (Vesu, Adajan)", "Diamond & textile capital with premium high-rises."),
                    ("🏭 Vadodara (Gotri, Alkapuri)", "Cultural capital with luxury residential bungalows."),
                    ("⚙️ Rajkot (150ft Ring Road)", "Industrial capital with prime commercial auctions.")
                ],
                "cta": "👉 DM Your Target City for Deals"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 6. FAQ
    # ---------------------------------------------------------------------
    "06_faq": {
        "name": "FAQ",
        "badge": "Buyer Q&A",
        "photo": "advisory_meeting.jpg",
        "stories": [
            {
                "badge": "FAQ • 01",
                "title": "Is Bank Auction Property Cheaper?",
                "subtitle": "It may be available below market value, but verify the valuation.",
                "photo": "emd_financial.jpg",
                "points": [
                    ("✅ 20% to 40% Discounts", "Banks price properties to recover debt, not to seek market speculation."),
                    ("💡 Independent Valuation", "Always compare against recent society registrations.")
                ],
                "important_note": "Still have questions? DM us.",
                "cta": "DM Us Your Question"
            },
            {
                "badge": "FAQ • 02",
                "title": "Can I Take a Home Loan?",
                "subtitle": "Financing may be possible; check with your lender before bidding.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("✅ Leading Banks Finance Auctions", "PSU & private banks offer home loans for auction purchases."),
                    ("⏱️ Pre-Approval Recommended", "Keep financing ready as remaining 75% is due in 15 days.")
                ],
                "important_note": "Still have questions? DM us.",
                "cta": "DM Us for Loan Guidance"
            },
            {
                "badge": "FAQ • 03",
                "title": "Can I Inspect the Property?",
                "subtitle": "Follow the inspection schedule in the auction notice.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📅 Scheduled Inspection Day", "Banks set official public visit dates in the sale notice."),
                    ("🔑 Accompanied by Bank Officer", "Physical inspection gives 100% confidence on condition.")
                ],
                "important_note": "Still have questions? DM us.",
                "cta": "DM Us for Inspection Help"
            },
            {
                "badge": "FAQ • 04",
                "title": "What Happens If I Lose the Auction?",
                "subtitle": "EMD refund follows the auction terms.",
                "photo": "emd_financial.jpg",
                "points": [
                    ("🛡️ 100% EMD Refunded", "Bank safely returns full EMD to your registered bank account."),
                    ("⚡ Within 48 to 72 Hours", "Zero penalties or deduction if you are outbid.")
                ],
                "important_note": "Still have questions? DM us.",
                "cta": "DM Us Any Questions"
            },
            {
                "badge": "FAQ • 05",
                "title": "Can I Resell Auction Property?",
                "subtitle": "Resale may be possible subject to legal and title checks.",
                "photo": "luxury_apartment.jpg",
                "points": [
                    ("✅ Complete Ownership Rights", "Once Sale Certificate is registered, you hold 100% legal title."),
                    ("📈 High Return Opportunity", "Renovate and resell at full market price for strong profits.")
                ],
                "important_note": "Still have questions? DM us.",
                "cta": "DM Us for Resale Advice"
            },
            {
                "badge": "FAQ • 06",
                "title": "Is Physical Possession Guaranteed?",
                "subtitle": "Check the actual possession status and legal circumstances.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🔍 Always Verify the Notice", "Look specifically for 'Physical' vs 'Symbolic' possession."),
                    ("🏡 Best for Home Buyers", "Physical possession provides immediate vacant handover.")
                ],
                "important_note": "Still have questions? DM us.",
                "cta": "DM Us for Possession Check"
            },
            {
                "badge": "FAQ • 07",
                "title": "Can I Participate Without Experience?",
                "subtitle": "Yes, if you satisfy the auction eligibility and registration conditions.",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("✅ Simple E-Auction Process", "Strictly governed by RBI & SARFAESI rules."),
                    ("🤝 Our Advisory Desk Guides You", "We help you register, pay EMD and bid smoothly.")
                ],
                "important_note": "Still have questions? DM us.",
                "cta": "👉 DM Us • We Guide You Free"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 7. SAFETY (Trust Building)
    # ---------------------------------------------------------------------
    "07_safety": {
        "name": "Safety",
        "badge": "Due Diligence",
        "photo": "advisory_meeting.jpg",
        "stories": [
            {
                "badge": "Safety Rule • 01",
                "title": "1. Read Full Sale Notice",
                "subtitle": "Never bid without reading the complete sale notice.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📰 Official Newspaper Annexure", "Read every legal clause, borrower details & encumbrances."),
                    ("⚠️ Avoid Social Media Summaries", "Only the bank's official notice is legally binding.")
                ],
                "cta": "Next: Title Verification"
            },
            {
                "badge": "Safety Rule • 02",
                "title": "2. Verify Title & Ownership",
                "subtitle": "Verify property title and ownership documents.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📜 30-Year Chain of Title", "Confirm the original registered deed was mortgaged to bank."),
                    ("⚖️ Search Sub-Registrar Records", "Ensure no unregistered prior claims or family disputes.")
                ],
                "cta": "Next: Possession Status"
            },
            {
                "badge": "Safety Rule • 03",
                "title": "3. Check Possession Status",
                "subtitle": "Check whether property has physical or symbolic possession.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🔑 Physical Possession = Safe", "Vacant handover directly by the bank with physical keys."),
                    ("⚖️ Symbolic Possession = Wait", "Requires magistrate eviction under Section 14.")
                ],
                "cta": "Next: Check Outstanding Dues"
            },
            {
                "badge": "Safety Rule • 04",
                "title": "4. Check Taxes & Dues",
                "subtitle": "Check outstanding taxes, dues and encumbrances.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("🏛️ Municipal Property Tax", "Check AMC municipal ledger for outstanding arrears."),
                    ("🏢 Society Maintenance", "Verify with society office for unpaid maintenance dues.")
                ],
                "cta": "Next: Payment Deadlines"
            },
            {
                "badge": "Safety Rule • 05",
                "title": "5. Understand Payment Deadlines",
                "subtitle": "Understand payment deadlines and consequences of default.",
                "photo": "emd_financial.jpg",
                "points": [
                    ("⏱️ 25% Deposit Immediately", "Must be deposited on the day of winning or next working day."),
                    ("📅 Balance 75% in 15 Days", "Default can cause forfeiture of EMD under SARFAESI rules.")
                ],
                "cta": "Next: Avoid Fraud"
            },
            {
                "badge": "Safety Rule • 06",
                "title": "6. Never Pay Middlemen",
                "subtitle": "Never transfer money to an unknown individual claiming to represent a bank.",
                "photo": "advisory_meeting.jpg",
                "highlight_card": {
                    "title": "BID SMART • STAY SAFE",
                    "value": "Zero Cash • Official Bank RTGS Only",
                    "sub": "Pay only to bank's nodal escrow account"
                },
                "important_note": "Verify bank notice • Verify payment details • Check documents • Understand auction conditions • Never rush into an investment.",
                "cta": "👉 Bid Smart • Stay Safe"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 8. ABOUT US
    # ---------------------------------------------------------------------
    "08_about_us": {
        "name": "About Us",
        "badge": "Our Brand",
        "photo": "advisory_meeting.jpg",
        "stories": [
            {
                "badge": "About Us • 01",
                "title": "Welcome to our Community",
                "subtitle": "Welcome to our property auction community.",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("🤝 Gujarat Property Investors", "Bringing transparency, education & verified auction deals."),
                    ("🏡 For Families & Investors", "Helping buyers acquire prime properties at true value.")
                ],
                "cta": "Next: Our Mission"
            },
            {
                "badge": "About Us • 02",
                "title": "Our Mission",
                "subtitle": "Helping buyers discover bank auction opportunities.",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("💡 Demystifying Bank Auctions", "Making complex legal notices simple and accessible to all."),
                    ("🛡️ High Integrity", "Strictly verified notices — no speculative hype or unverified claims.")
                ],
                "cta": "Next: What We Do"
            },
            {
                "badge": "About Us • 03",
                "title": "What We Do",
                "subtitle": "Property discovery, auction information and buyer guidance.",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("🔎 Daily Deal Discovery", "Curating bank auction notices across Ahmedabad & Gujarat."),
                    ("📋 Notice & Valuation Check", "Verifying reserve prices, EMD amounts & inspection schedules."),
                    ("💻 Bidding Guidance", "Helping you register on portals and bid with confidence.")
                ],
                "cta": "Next: Our Market"
            },
            {
                "badge": "About Us • 04",
                "title": "Our Market",
                "subtitle": "Ahmedabad and Gujarat real estate focus:",
                "photo": "luxury_building_modern.jpg",
                "points": [
                    ("📍 Ahmedabad Prime", "SG Highway, Bopal, Shela, Prahlad Nagar, Vaishno Devi, Chandkheda."),
                    ("📍 Gujarat Hubs", "Gandhinagar, Surat, Vadodara, Rajkot & growth corridors.")
                ],
                "cta": "Next: Our Approach"
            },
            {
                "badge": "About Us • 05",
                "title": "Our Approach",
                "subtitle": "Transparent information and informed decision-making.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📰 100% Verified Notices", "Sourced directly from leading public & private banks."),
                    ("⚖️ Informed Decision-Making", "Encouraging complete title, possession & legal scrutiny.")
                ],
                "important_note": "Do not claim to be an official bank representative or authorized bank auction agent unless you have the relevant authorization.",
                "cta": "Next: Meet the Team"
            },
            {
                "badge": "About Us • 06",
                "title": "Meet the Team",
                "subtitle": "Dedicated property researchers & real estate advisors:",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("👥 Auction Research Desk", "Tracking daily bank announcements and registrar records."),
                    ("🤝 Property Advisors", "Assisting you with notice interpretation & bidding strategy.")
                ],
                "cta": "Next: Connect With Us"
            },
            {
                "badge": "About Us • 07",
                "title": "Connect With Us",
                "subtitle": "Invite people to follow and contact you.",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("📲 Follow @bankauctions_deals", "Daily fresh property notices & educational reels."),
                    ("📩 Direct Advisory DM", "Message us anytime to discuss your property requirements.")
                ],
                "cta": "👉 Follow @bankauctions_deals Now"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 9. CONTACT
    # ---------------------------------------------------------------------
    "09_contact": {
        "name": "Contact",
        "badge": "Get In Touch",
        "photo": "advisory_meeting.jpg",
        "stories": [
            {
                "badge": "Contact • 01",
                "title": "Need Property Details?",
                "subtitle": "DM us for today's active bank auction catalogue.",
                "photo": "documents_checklist.jpg",
                "points": [
                    ("📩 Just DM 'DEAL'", "Receive active bank notices with photos, reserve prices & dates."),
                    ("⚡ Fast 15-Min Response", "Our advisory team replies promptly to your queries.")
                ],
                "cta": "👉 DM 'DEAL' NOW"
            },
            {
                "badge": "Contact • 02",
                "title": "WhatsApp Support",
                "subtitle": "Add your business WhatsApp number:",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("💬 WhatsApp Property Helpline", "Get auction notice PDFs & video walkthroughs on your phone."),
                    ("🔗 Link in Bio", "Tap the direct WhatsApp link on our Instagram profile.")
                ],
                "cta": "👉 Tap Link in Bio for WhatsApp"
            },
            {
                "badge": "Contact • 03",
                "title": "Property Enquiry",
                "subtitle": "Tell us your preferred city and budget:",
                "photo": "luxury_apartment.jpg",
                "points": [
                    ("📍 Preferred City", "Ahmedabad, Gandhinagar, Surat, Vadodara, or Rajkot."),
                    ("💰 Budget Range", "Under ₹30 Lakhs, ₹50 Lakhs, or Luxury ₹1 Crore+."),
                    ("🏡 Property Type", "2 BHK, 3 BHK, Penthouse, Bungalow, or Commercial.")
                ],
                "cta": "DM Your Preferred City & Budget"
            },
            {
                "badge": "Contact • 04",
                "title": "Investment Requirement",
                "subtitle": "Tell us what property type you need:",
                "photo": "luxury_building_modern.jpg",
                "points": [
                    ("🏢 High-Yield Commercial", "Pre-leased shops, offices & showrooms."),
                    ("🚜 Industrial & Land", "Plots, warehouses & industrial sheds in Gujarat corridors.")
                ],
                "cta": "DM 'INVESTOR' for Details"
            },
            {
                "badge": "Contact • 05",
                "title": "Business Hours",
                "subtitle": "Operating hours & advisory availability:",
                "photo": "advisory_meeting.jpg",
                "points": [
                    ("⏰ Monday to Saturday", "09:30 AM – 07:30 PM IST"),
                    ("☀️ Sunday Desk", "11:00 AM – 04:00 PM (Auction deadline assistance)")
                ],
                "cta": "Message Us Anytime"
            },
            {
                "badge": "Contact • 06",
                "title": "LET'S FIND YOUR NEXT PROPERTY",
                "subtitle": "Looking for bank auction properties in Ahmedabad?",
                "photo": "luxury_apartment.jpg",
                "highlight_card": {
                    "title": "DM 'DEAL' NOW",
                    "value": "Property Details • Guidance",
                    "sub": "Verified Bank Notices • Full Support"
                },
                "cta": "👉 DM 'DEAL' NOW"
            }
        ]
    }
}

def generate_all_pro_stories():
    base_out = Path("branding/highlights/full_series")
    base_out.mkdir(parents=True, exist_ok=True)

    total_count = sum(len(v["stories"]) for v in STORIES_DATA.values())
    print(f"Generating {total_count} Editorial Photography Stories across all 9 Highlights...")

    count = 0
    for series_key, series_info in STORIES_DATA.items():
        series_dir = base_out / series_key
        series_dir.mkdir(parents=True, exist_ok=True)

        stories = series_info["stories"]
        total_in_series = len(stories)
        print(f"\n[{series_key.upper()}] Generating {total_in_series} editorial stories for '{series_info['name']}'...")

        for idx, s in enumerate(stories, 1):
            out_file = series_dir / f"story_{idx:02d}.jpg"
            img = render_editorial_story(
                series_name=series_info["name"],
                story_num=idx,
                total_stories=total_in_series,
                badge=s.get("badge", series_info.get("badge", "AUCTION GUIDE")),
                title=s["title"],
                subtitle=s.get("subtitle", ""),
                photo_name=s.get("photo", series_info.get("photo", "luxury_apartment.jpg")),
                main_points=s.get("points"),
                highlight_card=s.get("highlight_card"),
                important_note=s.get("important_note"),
                cta_text=s.get("cta", "DM 'DEAL' FOR COMPLETE DETAILS")
            )
            img.save(str(out_file), quality=95)
            count += 1
            print(f"  ✓ Story {idx:02d}/{total_in_series:02d}: {s['title'][:40]}...")

    print(f"\n[SUCCESS] All {count} editorial stories generated in '{base_out}'!")
    return count

if __name__ == "__main__":
    generate_all_pro_stories()

