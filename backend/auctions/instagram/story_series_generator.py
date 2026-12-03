import os
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# -------------------------------------------------------------------------
# BRAND PALETTE
# -------------------------------------------------------------------------
COLOR_BG_DEEP = (11, 23, 38)        # #0B1726 - Royal Deep Navy
COLOR_NAVY_PRIMARY = (16, 42, 67)   # #102A43 - Classic Navy Blue
COLOR_NAVY_CARD = (20, 48, 77)      # Glassmorphism Card
COLOR_GOLD = (214, 166, 66)         # #D6A642 - Rich Metallic Gold
COLOR_GOLD_LIGHT = (245, 212, 138)  # #F5D48A - Gleaming Gold
COLOR_GOLD_DARK = (168, 126, 40)    # Accent Gold
COLOR_CREAM = (246, 243, 234)       # #F6F3EA - Pure Cream
COLOR_MUTED = (160, 178, 198)       # Soft Slate
COLOR_ACCENT_GREEN = (52, 211, 153) # Highlight Green
COLOR_ACCENT_RED = (239, 68, 68)    # Urgency Red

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
    w, h = canvas.size
    cx, cy = w / 2, h / 2
    max_radius = math.hypot(cx, cy)
    draw = ImageDraw.Draw(canvas)
    steps = 100
    for i in range(steps, 0, -1):
        ratio = i / steps
        r = max_radius * ratio
        red = int(center_color[0] + (outer_color[0] - center_color[0]) * ratio)
        green = int(center_color[1] + (outer_color[1] - center_color[1]) * ratio)
        blue = int(center_color[2] + (outer_color[2] - center_color[2]) * ratio)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(red, green, blue))

def wrap_text(text, max_chars=46):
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

# -------------------------------------------------------------------------
# STORY TEMPLATE RENDERER (1080x1920)
# -------------------------------------------------------------------------
def render_story_card(series_name, story_num, total_stories, badge, title, subtitle, main_points, cta_text, footer_note=None, highlight_box=None):
    W, H = 1080, 1920
    canvas = Image.new('RGB', (W, H), color=COLOR_BG_DEEP)
    draw_radial_gradient(canvas, center_color=(20, 48, 78), outer_color=(9, 18, 30))
    draw = ImageDraw.Draw(canvas)

    # 1. Top Decorative Bar
    draw.line([(0, 0), (W, 0)], fill=COLOR_GOLD, width=14)

    # 2. Header Area
    # Step indicator (e.g. "01 / 07")
    font_step = get_font(22, bold=True)
    step_str = f"{story_num:02d} / {total_stories:02d}"
    draw.text((70, 75), series_name.upper(), fill=COLOR_MUTED, font=font_step)
    draw.text((W - 70, 75), step_str, fill=COLOR_GOLD_LIGHT, font=font_step, anchor="rt")

    # Header Badge Pill
    badge_y = 125
    font_badge = get_font(20, bold=True)
    safe_rounded_rectangle(draw, [70, badge_y, 450, badge_y + 44], radius=22, fill=COLOR_NAVY_PRIMARY, outline=COLOR_GOLD, width=2)
    draw.text((260, badge_y + 11), badge.upper(), fill=COLOR_GOLD_LIGHT, font=font_badge, anchor="mt")

    # 3. Main Title & Subtitle
    font_title = get_font(44, bold=True)
    font_sub = get_font(24, bold=False)
    
    t_lines = wrap_text(title, max_chars=32)
    y_title = 200
    for tl in t_lines:
        draw.text((70, y_title), tl, fill=COLOR_CREAM, font=font_title)
        y_title += 56

    if subtitle:
        s_lines = wrap_text(subtitle, max_chars=48)
        y_sub = y_title + 10
        for sl in s_lines:
            draw.text((70, y_sub), sl, fill=COLOR_MUTED, font=font_sub)
            y_sub += 34
        start_cards_y = y_sub + 35
    else:
        start_cards_y = y_title + 35

    # 4. Optional Prominent Highlight Box (e.g., Price or Big Stat)
    current_y = start_cards_y
    if highlight_box:
        hl_title = highlight_box.get("title", "")
        hl_val = highlight_box.get("value", "")
        hl_sub = highlight_box.get("sub", "")
        
        box_h = 160
        safe_rounded_rectangle(draw, [70, current_y, W - 70, current_y + box_h], radius=20,
                               fill=(26, 56, 92), outline=COLOR_GOLD, width=2)
        font_hl_t = get_font(20, bold=True)
        font_hl_v = get_font(52, bold=True)
        font_hl_s = get_font(22, bold=False)

        draw.text((105, current_y + 20), hl_title.upper(), fill=COLOR_MUTED, font=font_hl_t)
        draw.text((105, current_y + 50), hl_val, fill=COLOR_GOLD_LIGHT, font=font_hl_v)
        if hl_sub:
            draw.text((105, current_y + 115), hl_sub, fill=COLOR_ACCENT_GREEN, font=font_hl_s)
        current_y += box_h + 25

    # 5. Content Point Cards
    font_point_title = get_font(26, bold=True)
    font_point_body = get_font(21, bold=False)

    for p in main_points:
        if isinstance(p, (tuple, list)):
            p_title, p_body = p[0], p[1]
        else:
            p_title = p.get("title", "")
            p_body = p.get("body", "")
        b_lines = wrap_text(p_body, max_chars=48)
        
        card_h = 75 + len(b_lines) * 30
        safe_rounded_rectangle(draw, [70, current_y, W - 70, current_y + card_h], radius=16,
                               fill=COLOR_NAVY_CARD, outline=COLOR_GOLD_DARK, width=1)
        # Gold accent indicator
        safe_rounded_rectangle(draw, [70, current_y, 82, current_y + card_h], radius=4, fill=COLOR_GOLD)

        draw.text((105, current_y + 20), p_title, fill=COLOR_GOLD_LIGHT, font=font_point_title)
        
        body_y = current_y + 60
        for bl in b_lines:
            draw.text((105, body_y), bl, fill=COLOR_CREAM, font=font_point_body)
            body_y += 30

        current_y += card_h + 18

    # 6. Footer Note (if any)
    if footer_note:
        font_fn = get_font(19, bold=False)
        fn_lines = wrap_text(footer_note, max_chars=54)
        fn_y = H - 280
        for fn in fn_lines:
            draw.text((W // 2, fn_y), fn, fill=COLOR_MUTED, font=font_fn, anchor="mt")
            fn_y += 28

    # 7. CTA Button (Bottom Banner)
    cta_box = [70, H - 200, W - 70, H - 90]
    safe_rounded_rectangle(draw, cta_box, radius=24, fill=COLOR_GOLD, outline=COLOR_CREAM, width=2)
    font_cta = get_font(30, bold=True)
    draw.text((W // 2, H - 150), cta_text, fill=COLOR_BG_DEEP, font=font_cta, anchor="mt")

    # Brand watermark
    font_wm = get_font(18, bold=False)
    draw.text((W // 2, H - 50), "@bankauctions_deals • Gujarat Real Estate Advisory", fill=COLOR_MUTED, font=font_wm, anchor="mt")

    return canvas


# -------------------------------------------------------------------------
# COMPLETE CONTENT PLAN DATA (ALL 9 HIGHLIGHTS, 62 STORIES)
# -------------------------------------------------------------------------
ALL_SERIES = {
    # ---------------------------------------------------------------------
    # 1. PROPERTIES (7 Stories)
    # ---------------------------------------------------------------------
    "01_properties": {
        "name": "Properties",
        "badge": "Active Inventory",
        "stories": [
            {
                "badge": "Property Listings",
                "title": "Welcome to Bank Auction Property Listings",
                "subtitle": "Discover bank-seized residential, commercial & land opportunities across Gujarat at 20% to 40% below market value.",
                "points": [
                    ("🏛️ Verified Bank Notices", "Direct from SBI, Bank of Baroda, HDFC, Canara, PNB & ICICI."),
                    ("📍 Prime Gujarat Localities", "Ahmedabad, Surat, Vadodara, Rajkot & surrounding growth zones."),
                    ("⚖️ Clear SARFAESI Legal Track", "Official public e-auction notices with verified inspection schedules.")
                ],
                "cta": "👉 Tap Next to Explore Today's Deals"
            },
            {
                "badge": "Ahmedabad Spotlight",
                "title": "Latest Ahmedabad Property Auction",
                "subtitle": "Freshly announced SARFAESI auction notice in northern Ahmedabad's fastest growing hub.",
                "highlight_box": {
                    "title": "Upcoming Prime Auction",
                    "value": "Chandkheda, Ahmedabad",
                    "sub": "2 BHK & 3 BHK Apartments Available"
                },
                "points": [
                    ("🏙️ High-Demand Micro Market", "Close to SG Highway, SP Ring Road & upcoming metro connectivity."),
                    ("📈 Instant Rental & Appreciation", "Ready residential neighborhood with schools, hospitals & markets.")
                ],
                "cta": "DM 'DEAL' for Notice PDF"
            },
            {
                "badge": "Featured Deal",
                "title": "Devkrupa Glory • 3 BHK Luxury Apartment",
                "subtitle": "Located near Vaishno Devi Circle, SG Highway, Ahmedabad.",
                "points": [
                    ("🏢 Property Type", "3 BHK High-Rise Residential Flat with dedicated parking."),
                    ("📐 Super Built-Up Area", "1,650 Sq. Ft. spacious modern layout with premium amenities."),
                    ("📍 Strategic Location", "Prime Vaishno Devi Circle — immediate access to SG Highway & GIFT City route.")
                ],
                "cta": "DM 'DEAL' to Request Video"
            },
            {
                "badge": "Valuation & Upside",
                "title": "Auction Reserve Price vs Market Value",
                "subtitle": "Significant discount compared to prevailing market prices in the same society.",
                "highlight_box": {
                    "title": "Auction Reserve Price",
                    "value": "₹ 48.50 Lakhs",
                    "sub": "Est. Market Value: ₹ 65.00 Lakhs (+₹ 16.5L Upside)"
                },
                "points": [
                    ("💎 25% Instant Savings", "Acquire at bank valuation rather than inflated speculative rates."),
                    ("💡 Verified Market Research", "Checked against recent registrar transactions in Vaishno Devi zone.")
                ],
                "footer_note": "Note: Buyers must independently inspect property and review official sale terms.",
                "cta": "DM 'DEAL' for Valuation Details"
            },
            {
                "badge": "Auction Details",
                "title": "Bank Name, Auction Date & EMD",
                "subtitle": "Official parameters specified in the SARFAESI public sale announcement:",
                "points": [
                    ("🏦 Authorised Bank", "State Bank of India (SBI Stressed Assets Recovery Branch)."),
                    ("📅 Auction Date & Time", "28 November 2026 • 11:00 AM to 01:00 PM (with auto-extension)."),
                    ("💳 EMD Deposit (10%)", "₹ 4.85 Lakhs (Refundable if you are outbid).")
                ],
                "cta": "DM 'DEAL' for Bidding Link"
            },
            {
                "badge": "Inspection & Possession",
                "title": "Possession Status & Inspection Days",
                "subtitle": "Crucial physical verification details before submitting your tender form:",
                "points": [
                    ("🔑 Possession Status", "PHYSICAL POSSESSION (Bank has vacant physical charge)."),
                    ("👁️ Public Inspection Schedule", "Available for inspection on 21 & 24 November 2026 (11 AM - 3 PM)."),
                    ("📋 Bank Officer Assistance", "Authorized nodal officer present on-site during inspection hours.")
                ],
                "cta": "DM 'INSPECT' for Officer Contact"
            },
            {
                "badge": "Next Steps",
                "title": "Want Complete Property Details?",
                "subtitle": "Get the official bank notice, tender application form, and title summary directly on WhatsApp.",
                "points": [
                    ("📩 Instant PDF Notice", "Send us a direct message with 'DEAL'."),
                    ("🤝 End-to-End Guidance", "We assist you with EMD remittance, KYC portal upload & bidding steps."),
                    ("🔔 Daily Alert Club", "Join 300+ Gujarat property investors receiving daily fresh deals.")
                ],
                "cta": "👉 DM 'DEAL' Right Now!"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 2. LEARN (8 Stories)
    # ---------------------------------------------------------------------
    "02_learn": {
        "name": "Bank Auction School",
        "badge": "Auction Education",
        "stories": [
            {
                "badge": "Lesson 01",
                "title": "What is a Bank Auction?",
                "subtitle": "When a borrower defaults on a secured loan, banks are legally empowered under the SARFAESI Act 2002 to auction the mortgaged property to recover unpaid dues.",
                "points": [
                    ("🏛️ Legal Enforcement", "Conducted under strict statutory SARFAESI provisions without civil court delays."),
                    ("🤝 Direct Sale", "Bank issues a registered Sale Certificate directly to the winning bidder.")
                ],
                "cta": "Next: Why Do Banks Auction?"
            },
            {
                "badge": "Lesson 02",
                "title": "Why Buy Through Bank Auctions?",
                "subtitle": "Why smart real estate investors prefer bank auctions over ordinary market purchases:",
                "points": [
                    ("💰 20% to 40% Discounts", "Priced to recover debt based on certified government valuer reports."),
                    ("📄 Transparent Legal History", "Property was originally thoroughly scrutinized and mortgaged by the bank."),
                    ("⚡ Rapid Transfer", "Direct statutory vesting of title via official Sale Certificate.")
                ],
                "cta": "Next: What is EMD?"
            },
            {
                "badge": "Lesson 03",
                "title": "What is EMD (Earnest Money Deposit)?",
                "subtitle": "The security deposit required by the bank to verify serious bidders before auction entry.",
                "points": [
                    ("💳 Standard 10% Amount", "Typically 10% of the reserve price, submitted via RTGS/NEFT or DD."),
                    ("🛡️ 100% Refundable", "If you are outbid or don't win, the bank refunds the full amount in 48-72 hours."),
                    ("✅ Adjusted for Winner", "If you win, EMD counts directly towards your 25% down payment.")
                ],
                "cta": "Next: What is Reserve Price?"
            },
            {
                "badge": "Lesson 04",
                "title": "What is the Reserve Price?",
                "subtitle": "The minimum baseline price set by the bank below which no bids are accepted.",
                "points": [
                    ("📊 Determined by Certified Valuers", "Based on fair market value, realizable value, and distress value."),
                    ("🎯 Starting Bid Level", "Bidding opens at the reserve price. You can bid at reserve price or higher.")
                ],
                "cta": "Next: What is Bid Increment?"
            },
            {
                "badge": "Lesson 05",
                "title": "What is a Bid Increment?",
                "subtitle": "The pre-set minimum amount by which every subsequent auction bid must increase.",
                "points": [
                    ("💵 Fixed Slabs", "Commonly ₹10,000, ₹25,000, or ₹50,000 depending on property value."),
                    ("⏳ Auto-Extension Window", "If a bid arrives in the final 5 minutes, the auction extends by 5 minutes.")
                ],
                "cta": "Next: Physical vs Symbolic"
            },
            {
                "badge": "Lesson 06",
                "title": "Physical Possession Explained",
                "subtitle": "The most desirable possession status for bank auction home buyers:",
                "points": [
                    ("🔑 Vacant & Sealed", "The bank has taken physical handover with police/magistrate assistance."),
                    ("🏡 Immediate Handover", "Once the final 75% payment is made, the bank hands over physical keys immediately.")
                ],
                "cta": "Next: Symbolic Possession"
            },
            {
                "badge": "Lesson 07",
                "title": "Symbolic Possession Explained",
                "subtitle": "What it means when the bank has symbolic but not physical charge:",
                "points": [
                    ("📜 Legal Charge with Bank", "Bank holds legal title under Sec 13(4), but borrower or tenant is still on premises."),
                    ("⚖️ Requires DM/CMM Order", "Bank must apply under Sec 14 to District Magistrate for physical evacuation.")
                ],
                "footer_note": "Rule: Physical possession is always simpler and faster for home buyers.",
                "cta": "Next: How E-Auctions Work"
            },
            {
                "badge": "Lesson 08",
                "title": "How E-Auctions Work in Practice",
                "subtitle": "Step-by-step bidding on official portals like MSTC, e-Bikray, or BankAuctions.in:",
                "points": [
                    ("💻 100% Online & Anonymous", "Bid from home on laptop or phone with a secure login ID & password."),
                    ("⏱️ Real-Time Countdown", "Watch live bids and click '+ Increment' when you want to raise your offer.")
                ],
                "cta": "👉 Follow @bankauctions_deals for Daily Tips"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 3. DOCUMENTS (7 Stories)
    # ---------------------------------------------------------------------
    "03_documents": {
        "name": "Documents",
        "badge": "Buyer Checklist",
        "stories": [
            {
                "badge": "Check 01",
                "title": "Official Bank Auction Sale Notice",
                "subtitle": "The legal foundation of the entire auction transaction:",
                "points": [
                    ("📰 Public Advertisement", "Published in two leading newspapers (one English, one vernacular)."),
                    ("🔍 Key Details to Check", "Borrower name, outstanding dues, reserve price, EMD, and inspection date.")
                ],
                "cta": "Next: Title Documents"
            },
            {
                "badge": "Check 02",
                "title": "30-Year Title Search Report",
                "subtitle": "Verifying that the bank has a genuine, first-ranking legal mortgage:",
                "points": [
                    ("📜 Title Chain Documents", "Original registered sale deeds from previous owners to the borrower."),
                    ("⚖️ Sub-Registrar Records", "Verification in Gujarat IGR index records to ensure no prior unregistered transfers.")
                ],
                "cta": "Next: Encumbrance Certificate"
            },
            {
                "badge": "Check 03",
                "title": "Encumbrance Certificate (EC)",
                "subtitle": "Confirming no third-party claims or undisclosed charges on the property:",
                "points": [
                    ("🔍 Form 15 / 16 Records", "Covers the entire period the borrower owned the property."),
                    ("🚫 Court Attachment Check", "Confirms no civil court injunctions or attachments are recorded.")
                ],
                "cta": "Next: Property Tax Dues"
            },
            {
                "badge": "Check 04",
                "title": "Municipal Property Tax Dues",
                "subtitle": "Checking outstanding municipal assessments before you bid:",
                "points": [
                    ("🏛️ AMC / Municipal Receipts", "Verify property tax receipts from Ahmedabad Municipal Corporation or local body."),
                    ("💡 Payment Responsibility", "Check auction notice terms — some banks clear past taxes, others sell 'As-Is'.")
                ],
                "cta": "Next: Society Maintenance"
            },
            {
                "badge": "Check 05",
                "title": "Co-operative Society Dues & NOC",
                "subtitle": "Avoid surprise maintenance dues when taking possession:",
                "points": [
                    ("🏢 Society Secretary Inquiry", "Check if borrower owes months or years of unpaid society maintenance bills."),
                    ("📄 Society Transfer NOC", "Confirm society share certificate transfer procedures after auction.")
                ],
                "cta": "Next: Approved Building Plan"
            },
            {
                "badge": "Check 06",
                "title": "Approved Building Plan & BU Permission",
                "subtitle": "Confirming the physical construction conforms to legal municipal sanctions:",
                "points": [
                    ("📐 AUDA / AMC Sanctioned Plan", "Ensure the flat/bungalow is not built on unauthorized margins."),
                    ("🏗️ Building Use (BU) Permission", "Valid BU permission is essential for smooth future resale & home loans.")
                ],
                "cta": "Next: Legal Verification"
            },
            {
                "badge": "Check 07",
                "title": "Independent Legal Verification",
                "subtitle": "The single most important step before depositing your 10% EMD:",
                "points": [
                    ("⚖️ Consult a Property Lawyer", "Always get the notice & title documents reviewed by a qualified advocate."),
                    ("🛡️ 100% Peace of Mind", "Ensure there are no pending cases in Debt Recovery Tribunal (DRT).")
                ],
                "cta": "👉 DM 'DOCS' for Buyer Checklist PDF"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 4. PROCESS (7 Stories)
    # ---------------------------------------------------------------------
    "04_process": {
        "name": "Process",
        "badge": "Step-by-Step",
        "stories": [
            {
                "badge": "Step 01",
                "title": "Find & Identify a Suitable Property",
                "subtitle": "How to source genuine bank auction notices in your preferred city:",
                "points": [
                    ("🔎 Browse Verified Notices", "Follow our daily updates for verified SARFAESI announcements."),
                    ("🎯 Filter by Location & Budget", "Match reserve price against your financial budget.")
                ],
                "cta": "Next: Read the Notice"
            },
            {
                "badge": "Step 02",
                "title": "Read & Analyze the Sale Notice",
                "subtitle": "Understand every fine-print clause in the bank's tender advertisement:",
                "points": [
                    ("📋 Key Parameters", "Reserve price, EMD deadline, date of e-auction & nodal branch account."),
                    ("⚖️ Terms of Sale", "Check whether terms are 'As is where is' or 'Whatever there is' basis.")
                ],
                "cta": "Next: Inspect Property"
            },
            {
                "badge": "Step 03",
                "title": "Physically Inspect the Property",
                "subtitle": "Never buy a property unseen — always attend the bank's scheduled visit:",
                "points": [
                    ("👁️ On-Site Verification", "Inspect quality of construction, neighborhood, parking & flat condition."),
                    ("🗣️ Talk to Society Watchman", "Gather local neighborhood feedback regarding occupancy and possession.")
                ],
                "cta": "Next: Legal Verification"
            },
            {
                "badge": "Step 04",
                "title": "Complete Due Diligence & Legal Check",
                "subtitle": "Review title documents and ensure no legal disputes exist:",
                "points": [
                    ("📜 Title Deed Scrutiny", "Confirm original title documents are in the custody of the bank."),
                    ("⚖️ DRT Case Verification", "Verify borrower has not obtained a stay order from Debt Recovery Tribunal.")
                ],
                "cta": "Next: Register & Pay EMD"
            },
            {
                "badge": "Step 05",
                "title": "Register on Portal & Submit 10% EMD",
                "subtitle": "Official onboarding onto the secure government-approved e-auction portal:",
                "points": [
                    ("💻 KYC Portal Upload", "Upload PAN, Aadhaar & cancelled cheque to obtain bidding credentials."),
                    ("💳 Remit 10% EMD", "Pay via RTGS/NEFT to the nodal bank account before the deadline.")
                ],
                "cta": "Next: Live Online Bidding"
            },
            {
                "badge": "Step 06",
                "title": "Participate in Online Bidding",
                "subtitle": "The exciting e-auction day — bidding from your phone or computer:",
                "points": [
                    ("🖥️ Real-Time Bidding Screen", "Bidding opens at Reserve Price. Click to raise bids by increment slab."),
                    ("🎯 Discipline is Key", "Fix your maximum ceiling price beforehand — never bid emotionally.")
                ],
                "cta": "Next: Winning & Possession"
            },
            {
                "badge": "Step 07",
                "title": "Winning, Payment & Possession",
                "subtitle": "The final stage to clear, registered ownership:",
                "points": [
                    ("💳 Deposit 25% (Day 1)", "Pay remaining 15% (EMD counts as 10%) on the same or next day."),
                    ("📅 Deposit 75% in 15 Days", "Pay balance 75% within 15 days or mutually agreed extension."),
                    ("📜 Receive Sale Certificate", "Bank issues registered Sale Certificate & hands over physical keys.")
                ],
                "cta": "👉 Save This 7-Step Guide!"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 5. LOCATIONS (7 Stories)
    # ---------------------------------------------------------------------
    "05_locations": {
        "name": "Locations",
        "badge": "Gujarat Markets",
        "stories": [
            {
                "badge": "Market Overview",
                "title": "Bank Auction Properties in Ahmedabad",
                "subtitle": "Gujarat's commercial capital is the state's most active real estate auction hub:",
                "points": [
                    ("🏙️ High Deal Volume", "Dozens of fresh residential & commercial notices every month."),
                    ("📈 Steady Capital Growth", "Strong rental yield from corporate hubs and educational institutions.")
                ],
                "cta": "Next: SG Highway Hub"
            },
            {
                "badge": "Prime Corridor",
                "title": "SG Highway Corridor, Ahmedabad",
                "subtitle": "The backbone of Ahmedabad's modern luxury real estate:",
                "points": [
                    ("🏢 Corporate & IT Centers", "Home to major tech parks, luxury malls & premium hotels."),
                    ("💎 Luxury 3 & 4 BHK Deals", "Bank auction flats available in premier high-rise societies.")
                ],
                "cta": "Next: Satellite / Prahlad Nagar"
            },
            {
                "badge": "Central West",
                "title": "Satellite & Prahlad Nagar, Ahmedabad",
                "subtitle": "Established, premium, and self-sustained residential neighborhood:",
                "points": [
                    ("🌳 Mature Infrastructure", "Premier schools, fine dining, corporate offices & wide roads."),
                    ("💼 Rare Auction Opportunities", "High-demand resale zone where discounts create instant profits.")
                ],
                "cta": "Next: Gota & Vaishno Devi"
            },
            {
                "badge": "Northern Growth Hub",
                "title": "Gota & Vaishno Devi Circle, Ahmedabad",
                "subtitle": "The fastest-expanding corridor connecting Ahmedabad to Gandhinagar:",
                "points": [
                    ("🚀 High Appreciation Zone", "Immediate access to SG Highway, SP Ring Road & Nirma University."),
                    ("🏡 Modern Gated Townships", "Affordable to premium 2 BHK & 3 BHK flats at attractive reserve prices.")
                ],
                "cta": "Next: Bopal & South Bopal"
            },
            {
                "badge": "Western Residential",
                "title": "Bopal & South Bopal, Ahmedabad",
                "subtitle": "The family residential haven of Ahmedabad:",
                "points": [
                    ("🏡 Family Communities", "Gated townships with clubhouses, parks & retail high streets."),
                    ("💰 Affordable Reserve Prices", "Bank auction 2 BHK starting as low as ₹28–38 Lakhs.")
                ],
                "cta": "Next: Gandhinagar Capital"
            },
            {
                "badge": "Capital Corridor",
                "title": "Gandhinagar & GIFT City Hub",
                "subtitle": "Gujarat's capital and international financial tech hub:",
                "points": [
                    ("🌐 GIFT City Economic Magnet", "Surging demand for residential housing from international finance firms."),
                    ("🌳 Green & Planned City", "Clean sectors, wide avenues, and high future capital gains.")
                ],
                "cta": "Next: Surat & Vadodara"
            },
            {
                "badge": "Statewide Reach",
                "title": "Surat, Vadodara & Rajkot Deals",
                "subtitle": "Extending coverage across Gujarat's key tier-2 powerhouses:",
                "points": [
                    ("💎 Surat (Vesu, Adajan)", "Diamond & textile capital with premium high-rises."),
                    ("🏭 Vadodara (Gotri, Alkapuri)", "Cultural & industrial capital with prime bungalows."),
                    ("⚙️ Rajkot (150ft Ring Road)", "Engineering capital with high commercial potential.")
                ],
                "cta": "👉 DM Your Target City for Deals!"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 6. FAQ (7 Stories)
    # ---------------------------------------------------------------------
    "06_faq": {
        "name": "FAQ",
        "badge": "Buyer Queries",
        "stories": [
            {
                "badge": "FAQ 01",
                "title": "Are Bank Auction Properties Cheaper?",
                "subtitle": "Why do bank properties sell at significant discounts?",
                "points": [
                    ("✅ YES, Often 20% to 40% Below Market", "Banks are interested in recovering loan dues, not speculating on profit."),
                    ("💡 Independent Valuation Advice", "Always verify local market resale rates before deciding your maximum bid.")
                ],
                "cta": "Next: Home Loan Eligibility"
            },
            {
                "badge": "FAQ 02",
                "title": "Can I Get a Home Loan for Auction Property?",
                "subtitle": "The most common question from first-time property buyers:",
                "points": [
                    ("✅ YES, Most Banks Provide Financing", "Leading PSU & private banks finance auction purchases."),
                    ("⏱️ Time Management is Key", "Get pre-approved in advance, as balance 75% is due in 15 days.")
                ],
                "cta": "Next: Property Inspection"
            },
            {
                "badge": "FAQ 03",
                "title": "Can I Inspect the Property Before Bidding?",
                "subtitle": "Yes, public inspection is an official statutory right under SARFAESI:",
                "points": [
                    ("📅 Scheduled Public Inspection Dates", "Specified in the notice (usually 7–10 days before auction)."),
                    ("🔑 Accompanied by Bank Officer", "Bank officer opens the lock so you can inspect interiors.")
                ],
                "cta": "Next: What If I Lose?"
            },
            {
                "badge": "FAQ 04",
                "title": "What Happens If I Lose the Auction?",
                "subtitle": "What happens to the 10% EMD you deposited to participate?",
                "points": [
                    ("🛡️ 100% Refund Guaranteed", "Banks refund your full EMD back to your registered bank account within 48–72 hours."),
                    ("🚫 Zero Cancellation Penalties", "You lose nothing if another bidder wins with a higher offer.")
                ],
                "cta": "Next: Can I Resell?"
            },
            {
                "badge": "FAQ 05",
                "title": "Can I Resell an Auction Property Later?",
                "subtitle": "Understanding exit options and liquidity after winning:",
                "points": [
                    ("✅ Complete Ownership Rights", "Once Sale Certificate is registered, you hold 100% legal title."),
                    ("📈 Instant Capital Gain", "Many investors buy at 25% discount, renovate, and resell at full market price.")
                ],
                "cta": "Next: Possession Guarantee"
            },
            {
                "badge": "FAQ 06",
                "title": "Is Physical Possession Guaranteed?",
                "subtitle": "How to verify possession before committing your funds:",
                "points": [
                    ("🔍 Check the Official Notice", "Look for 'Physical Possession' vs 'Symbolic Possession'."),
                    ("💡 Safe Strategy for Home Buyers", "We always advise retail buyers to prioritize Physical Possession deals.")
                ],
                "cta": "Next: Can Beginners Join?"
            },
            {
                "badge": "FAQ 07",
                "title": "Can I Participate Without Any Experience?",
                "subtitle": "Do you need prior experience to buy an auction home?",
                "points": [
                    ("✅ Absolutely YES", "The e-auction portal is simple, transparent and strictly governed by RBI rules."),
                    ("🤝 Full Advisory Support", "Our team helps you check notices, register on portal & bid with confidence.")
                ],
                "cta": "👉 Still Have Questions? DM Us!"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 7. SAFETY (6 Stories)
    # ---------------------------------------------------------------------
    "07_safety": {
        "name": "Safety",
        "badge": "Due Diligence",
        "stories": [
            {
                "badge": "Safety Rule 01",
                "title": "Never Bid Without Reading the Full Sale Notice",
                "subtitle": "The sale notice is the binding legal contract governing the auction:",
                "points": [
                    ("⚠️ Avoid Summary Snippets", "Read the complete official annexure, not just social media summaries."),
                    ("🔍 Verify Encumbrance Clauses", "Check whether past statutory dues are covered by the bank or the buyer.")
                ],
                "cta": "Next: Title Verification"
            },
            {
                "badge": "Safety Rule 02",
                "title": "Verify 30-Year Chain of Title Documents",
                "subtitle": "Ensure the original owner had clear and marketable title:",
                "points": [
                    ("📜 Verify Original Deed Custody", "Confirm the bank physically holds the original registered sale deed."),
                    ("⚖️ Sub-Registrar Search", "Confirm no prior unregistered family settlements or partition claims.")
                ],
                "cta": "Next: Physical vs Symbolic"
            },
            {
                "badge": "Safety Rule 03",
                "title": "Always Clarify Physical vs Symbolic Possession",
                "subtitle": "Avoid getting caught in prolonged eviction proceedings:",
                "points": [
                    ("🔑 Prefer Physical Possession", "Vacant properties with keys held by the bank provide zero headache."),
                    ("⚖️ If Symbolic, Factor Legal Timeline", "Bank must obtain Sec 14 DM order, which may take several months.")
                ],
                "cta": "Next: Check Dues & Bills"
            },
            {
                "badge": "Safety Rule 04",
                "title": "Check Municipal Taxes & Society Maintenance",
                "subtitle": "Verify all past utility and municipal arrears before bidding:",
                "points": [
                    ("💡 Electricity & Water Meters", "Check whether power meter has unpaid dues or disconnected status."),
                    ("🏢 Society NOC & Dues", "Check with the society manager for pending maintenance charges.")
                ],
                "cta": "Next: Payment Timelines"
            },
            {
                "badge": "Safety Rule 05",
                "title": "Strictly Understand Payment Deadlines",
                "subtitle": "Failure to pay on time causes EMD forfeiture under SARFAESI rules:",
                "points": [
                    ("⏱️ Day 1: 25% Deposit", "You must pay 15% immediately upon winning (EMD covers 10%)."),
                    ("📅 Day 15: Balance 75%", "Keep your funds ready or ensure home loan disbursement is pre-arranged.")
                ],
                "cta": "Next: Avoid Scams"
            },
            {
                "badge": "Safety Rule 06",
                "title": "Never Transfer Money to Personal Accounts",
                "subtitle": "Protect yourself from unauthorized middlemen and fraudsters:",
                "points": [
                    ("🏛️ Pay ONLY to Official Bank Nodal Accounts", "EMD is always payable to the bank's official SARFAESI escrow account."),
                    ("🚫 Zero Cash Payments", "Legitimate bank auctions NEVER ask for cash or personal UPI transfers.")
                ],
                "cta": "👉 Bid Smart • Stay Safe"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 8. ABOUT US (7 Stories)
    # ---------------------------------------------------------------------
    "08_about_us": {
        "name": "About Us",
        "badge": "Who We Are",
        "stories": [
            {
                "badge": "Our Story",
                "title": "Welcome to Gujarat's Bank Auction Advisory",
                "subtitle": "Dedicated to bringing transparency, safety, and deep discounts to Gujarat property buyers.",
                "points": [
                    ("🎯 Our Focus", "Bank auction residential homes, commercial shops & investment deals across Gujarat."),
                    ("🤝 For Families & Investors", "Helping retail buyers navigate legal notices with total peace of mind.")
                ],
                "cta": "Next: Our Mission"
            },
            {
                "badge": "Core Purpose",
                "title": "Our Mission & Guiding Principles",
                "subtitle": "Transforming complex, intimidating bank auction notices into simple, actionable opportunities:",
                "points": [
                    ("💡 100% Transparency", "No misleading promises, no hidden costs, and zero speculative claims."),
                    ("🛡️ Safety First", "Every property listing is verified against official bank publications.")
                ],
                "cta": "Next: What We Do"
            },
            {
                "badge": "Our Services",
                "title": "What We Do for Property Buyers",
                "subtitle": "End-to-end guidance from property discovery to key handover:",
                "points": [
                    ("🔎 Deal Discovery & Alerts", "Daily curated bank notices filtered by city, budget & locality."),
                    ("📋 Due Diligence Guidance", "Checklist for physical possession, title documents & encumbrances."),
                    ("💻 E-Auction Bidding Support", "Assisting you with KYC registration, EMD payment & bidding rules.")
                ],
                "cta": "Next: Our Market"
            },
            {
                "badge": "Geographic Focus",
                "title": "Our Market Coverage Across Gujarat",
                "subtitle": "Deep ground-level insights into Gujarat's premier growth corridors:",
                "points": [
                    ("📍 Ahmedabad Core", "SG Highway, Bopal, Shela, Prahlad Nagar, Vaishno Devi, Chandkheda."),
                    ("📍 Regional Hubs", "Gandhinagar, Surat, Vadodara, Rajkot & surrounding growth belts.")
                ],
                "cta": "Next: Our Approach"
            },
            {
                "badge": "Our Standard",
                "title": "Our Approach to Verification",
                "subtitle": "Why property investors trust our listings:",
                "points": [
                    ("📰 Sourced Directly from Banks", "Direct tracking of SBI, Bank of Baroda, HDFC, Canara, PNB notices."),
                    ("⚖️ Clear Legal Disclaimer", "We are independent real estate advisors guiding buyers through public auctions.")
                ],
                "cta": "Next: Why Choose Us"
            },
            {
                "badge": "The Advantage",
                "title": "Why Work With Us?",
                "subtitle": "Save weeks of research time and avoid costly legal errors:",
                "points": [
                    ("⚡ Instant Deal Notifications", "Hear about fresh notices before other retail buyers discover them."),
                    ("🛡️ Risk Mitigation", "Learn which properties to bid on and which ones to avoid.")
                ],
                "cta": "Next: Connect With Us"
            },
            {
                "badge": "Stay Connected",
                "title": "Join 300+ Gujarat Property Investors",
                "subtitle": "Follow @bankauctions_deals and start building smart property wealth:",
                "points": [
                    ("📲 Daily Instagram Stories", "Fresh property notices posted every morning at 9:00 AM."),
                    ("📩 Direct Advice", "DM us anytime to discuss your specific property requirements.")
                ],
                "cta": "👉 Follow @bankauctions_deals Now!"
            }
        ]
    },

    # ---------------------------------------------------------------------
    # 9. CONTACT (6 Stories)
    # ---------------------------------------------------------------------
    "09_contact": {
        "name": "Contact Desk",
        "badge": "Get in Touch",
        "stories": [
            {
                "badge": "Instant Deals",
                "title": "Need Today's Active Auction List?",
                "subtitle": "Looking for current bank auction listings in Ahmedabad or Gujarat?",
                "points": [
                    ("📩 Just Send DM 'DEAL'", "We will reply with today's top verified properties with reserve prices & dates."),
                    ("⚡ Rapid Response", "Our advisory team typically replies within 15–30 minutes.")
                ],
                "cta": "👉 DM 'DEAL' Now!"
            },
            {
                "badge": "WhatsApp Support",
                "title": "Direct WhatsApp Property Support",
                "subtitle": "Get auction notices, video walkthroughs, and PDFs sent directly to your phone:",
                "points": [
                    ("💬 Instant Chat Guidance", "Send us the property title you are interested in."),
                    ("📄 Notice & Form PDFs", "Receive official bank tender annexures without hassle.")
                ],
                "cta": "👉 Tap Link in Bio for WhatsApp"
            },
            {
                "badge": "Custom Sourcing",
                "title": "Tell Us Your Property Requirement",
                "subtitle": "Looking for something specific? We match you with upcoming bank auctions:",
                "points": [
                    ("📍 Your Preferred City", "Ahmedabad, Gandhinagar, Surat, Vadodara, or Rajkot."),
                    ("💰 Your Target Budget", "Under ₹30 Lakhs, ₹50 Lakhs, or Luxury ₹1 Crore+."),
                    ("🏡 Property Type", "2 BHK, 3 BHK, Penthouse, Bungalow, Office, or Commercial Shop.")
                ],
                "cta": "DM Your Requirement"
            },
            {
                "badge": "Investor Desk",
                "title": "Commercial & High-ROI Investor Club",
                "subtitle": "Custom sourcing for bulk investors and high-yield commercial buyers:",
                "points": [
                    ("🏢 Commercial Buildings & Shops", "Pre-leased bank auction commercial assets with immediate rental yield."),
                    ("🚜 Industrial Sheds & Plots", "Industrial auction opportunities in Sanand, Changodar, Vatva & Surat.")
                ],
                "cta": "DM 'INVESTOR' for Details"
            },
            {
                "badge": "Working Hours",
                "title": "Operating Hours & Advisory Availability",
                "subtitle": "We are available 6 days a week to assist you with auction queries:",
                "points": [
                    ("⏰ Monday to Saturday", "09:30 AM – 07:30 PM IST."),
                    ("☀️ Sunday", "11:00 AM – 04:00 PM (Emergency auction deadline support).")
                ],
                "cta": "Message Us Anytime"
            },
            {
                "badge": "Let's Connect",
                "title": "Let's Find Your Next Property Deal",
                "subtitle": "Smart deals. Smarter investments. Bid with 100% confidence.",
                "points": [
                    ("👇 Step 1", "Tap the link in our bio or send us a direct message."),
                    ("👇 Step 2", "Type 'DEAL' or mention your preferred locality & budget."),
                    ("👇 Step 3", "Receive verified auction opportunities today!")
                ],
                "cta": "👉 DM 'DEAL' • Start Now!"
            }
        ]
    }
}

def generate_all_full_series():
    base_out = Path("branding/highlights/full_series")
    base_out.mkdir(parents=True, exist_ok=True)

    total_count = sum(len(v["stories"]) for v in ALL_SERIES.values())
    print(f"Generating COMPLETE set of {total_count} high-aesthetic Instagram stories across 9 Highlights...")

    count = 0
    for series_key, series_info in ALL_SERIES.items():
        series_dir = base_out / series_key
        series_dir.mkdir(parents=True, exist_ok=True)
        
        stories = series_info["stories"]
        total_in_series = len(stories)
        print(f"\n[{series_key.upper()}] Generating {total_in_series} stories for '{series_info['name']}'...")

        for idx, story_data in enumerate(stories, 1):
            out_file = series_dir / f"story_{idx:02d}.jpg"
            img = render_story_card(
                series_name=series_info["name"],
                story_num=idx,
                total_stories=total_in_series,
                badge=story_data.get("badge", series_info.get("badge", "AUCTION GUIDE")),
                title=story_data["title"],
                subtitle=story_data.get("subtitle", ""),
                main_points=story_data.get("points", []),
                cta_text=story_data["cta"],
                footer_note=story_data.get("footer_note"),
                highlight_box=story_data.get("highlight_box")
            )
            img.save(str(out_file), quality=95)
            count += 1
            print(f"  ✓ Story {idx:02d}/{total_in_series:02d}: {story_data['title'][:40]}...")

    print(f"\n[SUCCESS] All {count} high-resolution 1080x1920 Instagram stories generated in '{base_out}'!")
    return count

if __name__ == "__main__":
    generate_all_full_series()
