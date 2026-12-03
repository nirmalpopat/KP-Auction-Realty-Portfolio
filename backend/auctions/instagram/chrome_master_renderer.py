import os
import sys
import subprocess
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(backend_dir))


CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT_DIR = Path("branding/highlights")
TEMP_DIR = Path("branding/highlights/temp_html")
TEMP_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------------------------------
# BESPOKE METALLIC GOLD SVG ICONS (Ultra-Clean, Luxury Real Estate Aesthetic)
# -------------------------------------------------------------------------
GOLD_DEFS = """
<defs>
  <linearGradient id="goldGrad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="#FFFFFF" />
    <stop offset="25%" stop-color="#F5D48A" />
    <stop offset="70%" stop-color="#D6A642" />
    <stop offset="100%" stop-color="#9E7520" />
  </linearGradient>
  <linearGradient id="goldGrad2" x1="100%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="#FCE09C" />
    <stop offset="50%" stop-color="#D4AF37" />
    <stop offset="100%" stop-color="#7A5805" />
  </linearGradient>
</defs>
"""

ICONS_SVG = {
    "properties": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <path d="M50 12L14 42V86C14 87.1 14.9 88 16 88H84C85.1 88 86 87.1 86 86V42L50 12Z" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="M50 12L86 42M50 12L14 42" stroke="#ffffff" stroke-width="1.5" stroke-opacity="0.9"/>
      <rect x="28" y="48" width="14" height="18" rx="2" stroke="url(#goldGrad)" stroke-width="2.5"/>
      <rect x="58" y="48" width="14" height="18" rx="2" stroke="url(#goldGrad)" stroke-width="2.5"/>
      <path d="M42 88V68C42 63.6 45.6 60 50 60C54.4 60 58 63.6 58 68V88" stroke="url(#goldGrad)" stroke-width="2.8" stroke-linecap="round"/>
      <line x1="8" y1="92" x2="92" y2="92" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round"/>
    </svg>
    """,
    "learn": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- Mortarboard Cap -->
      <polygon points="50,16 92,34 50,52 8,34" fill="none" stroke="url(#goldGrad)" stroke-width="3.5" stroke-linejoin="round"/>
      <polygon points="50,22 82,34 50,46 18,34" fill="url(#goldGrad)" fill-opacity="0.15"/>
      <path d="M26 42V62C26 62 36 72 50 72C64 72 74 62 74 62V42" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round"/>
      <!-- Tassel -->
      <path d="M80 38V66" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round"/>
      <circle cx="80" cy="70" r="4.5" fill="url(#goldGrad)"/>
      <!-- Open Book Base -->
      <path d="M50 70C42 66 28 66 16 70V86C28 82 42 82 50 86C58 82 72 82 84 86V70C72 66 58 66 50 70Z" stroke="url(#goldGrad)" stroke-width="2.5" stroke-linejoin="round"/>
      <line x1="50" y1="70" x2="50" y2="86" stroke="url(#goldGrad)" stroke-width="2.5"/>
    </svg>
    """,
    "documents": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- Document Page -->
      <path d="M24 14H62L80 32V86C80 88.2 78.2 90 76 90H24C21.8 90 20 88.2 20 86V18C20 15.8 21.8 14 24 14Z" stroke="url(#goldGrad)" stroke-width="3" stroke-linejoin="round"/>
      <!-- Folded Corner -->
      <polygon points="62,14 62,32 80,32" stroke="url(#goldGrad)" stroke-width="2.5" fill="url(#goldGrad)" fill-opacity="0.3"/>
      <!-- Text Lines -->
      <line x1="32" y1="36" x2="52" y2="36" stroke="url(#goldGrad)" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="32" y1="48" x2="68" y2="48" stroke="url(#goldGrad)" stroke-width="2.5" stroke-linecap="round"/>
      <line x1="32" y1="60" x2="68" y2="60" stroke="url(#goldGrad)" stroke-width="2.5" stroke-linecap="round"/>
      <!-- Wax Stamp Seal with Ribbon -->
      <circle cx="50" cy="74" r="11" fill="#0A1829" stroke="url(#goldGrad)" stroke-width="2.5"/>
      <path d="M44 74L48 78L56 70" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """,
    "process": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- 5-Step Process Cycle & Compass -->
      <circle cx="50" cy="50" r="34" stroke="url(#goldGrad)" stroke-width="2.5" stroke-dasharray="6 4"/>
      <!-- 5 Node Circles -->
      <circle cx="50" cy="16" r="6" fill="url(#goldGrad)"/>
      <circle cx="82" cy="40" r="6" fill="url(#goldGrad)"/>
      <circle cx="70" cy="78" r="6" fill="url(#goldGrad)"/>
      <circle cx="30" cy="78" r="6" fill="url(#goldGrad)"/>
      <circle cx="18" cy="40" r="6" fill="url(#goldGrad)"/>
      <!-- Center Gavel / Arrow Emblem -->
      <path d="M50 32V68M32 50H68" stroke="#ffffff" stroke-width="2" stroke-linecap="round"/>
      <circle cx="50" cy="50" r="14" fill="#0A1829" stroke="url(#goldGrad)" stroke-width="2.5"/>
      <path d="M46 44L54 50L46 56" stroke="url(#goldGrad)" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """,
    "locations": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- Map Pin Contour -->
      <path d="M50 14C34.5 14 22 26.5 22 42C22 62 50 88 50 88C50 88 78 62 78 42C78 26.5 65.5 14 50 14Z" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
      <!-- Inner Compass Beacon -->
      <circle cx="50" cy="40" r="13" stroke="url(#goldGrad)" stroke-width="2.5" fill="url(#goldGrad)" fill-opacity="0.15"/>
      <circle cx="50" cy="40" r="5" fill="#ffffff"/>
      <!-- Concentric Ripple Base -->
      <ellipse cx="50" cy="88" rx="24" ry="5" stroke="url(#goldGrad)" stroke-width="2" stroke-opacity="0.6"/>
    </svg>
    """,
    "faq": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- Primary Speech Bubble -->
      <path d="M20 20H80C83.3 20 86 22.7 86 26V62C86 65.3 83.3 68 80 68H54L38 82V68H20C16.7 68 14 65.3 14 62V26C14 22.7 16.7 20 20 20Z" stroke="url(#goldGrad)" stroke-width="3" stroke-linejoin="round"/>
      <!-- Elegant Question Mark inside -->
      <path d="M44 38C44 34.7 46.7 32 50 32C53.3 32 56 34.7 56 38C56 42 50 44 50 48" stroke="#ffffff" stroke-width="3.5" stroke-linecap="round"/>
      <circle cx="50" cy="56" r="2.5" fill="#ffffff"/>
    </svg>
    """,
    "safety": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- Heraldic Royal Shield -->
      <path d="M50 14L82 24V50C82 70 50 88 50 88C50 88 18 70 18 50V24L50 14Z" stroke="url(#goldGrad)" stroke-width="3.2" stroke-linejoin="round"/>
      <!-- Inner Shield Inset -->
      <path d="M50 22L74 30V48C74 64 50 78 50 78C50 78 26 64 26 48V30L50 22Z" stroke="url(#goldGrad)" stroke-width="1.5" fill="url(#goldGrad)" fill-opacity="0.1"/>
      <!-- Bold Verified Checkmark -->
      <path d="M38 50L46 58L64 40" stroke="#ffffff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """,
    "about_us": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- 3 Crown Crest & Corporate Pillar -->
      <polygon points="50,16 60,34 80,34 64,46 70,66 50,54 30,66 36,46 20,34 40,34" fill="none" stroke="url(#goldGrad)" stroke-width="3" stroke-linejoin="round"/>
      <!-- Center Star -->
      <circle cx="50" cy="40" r="5" fill="#ffffff"/>
      <!-- Advisory Foundation Pedestal -->
      <path d="M24 74C32 70 68 70 76 74" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round"/>
      <rect x="20" y="78" width="60" height="8" rx="2" stroke="url(#goldGrad)" stroke-width="2.5"/>
    </svg>
    """,
    "contact": f"""
    <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
      {GOLD_DEFS}
      <!-- Chat Balloon & Phone Receiver -->
      <rect x="18" y="16" width="64" height="54" rx="16" stroke="url(#goldGrad)" stroke-width="3"/>
      <polygon points="34,70 24,84 46,70" stroke="url(#goldGrad)" stroke-width="2.5" fill="#0A1829"/>
      <!-- Telephone Handset -->
      <path d="M36 34C36 34 38 42 44 48C50 54 58 56 58 56L63 51C64 50 66 50 67 51L73 57C74 58 74 60 73 61C71 63 67 66 60 64C51 61 41 51 38 42C36 35 39 31 41 29C42 28 44 28 45 29L51 35C52 36 52 38 51 39L46 44" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>
    </svg>
    """
}

# -------------------------------------------------------------------------
# HIGHLIGHT COVERS MASTER TEMPLATE (1080x1080 & 1080x1920)
# -------------------------------------------------------------------------
def render_html_cover(spec, is_fullscreen=False):
    svg_icon = ICONS_SVG[spec["icon"]]
    w = 1080
    h = 1920 if is_fullscreen else 1080

    top_content = """
      <div class="top-brand">
        <span class="brand-pill">BANK AUCTION PROPERTIES • GUJARAT</span>
      </div>
    """ if is_fullscreen else ""

    bottom_content = """
      <div class="bottom-cta">
        <div class="cta-pill">👉 TAP TO EXPLORE FULL HIGHLIGHT</div>
        <div class="cta-sub">Verified Deals • Legal Due Diligence • SARFAESI Advisory</div>
      </div>
    """ if is_fullscreen else ""

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: {w}px;
    height: {h}px;
    background: radial-gradient(circle at center, #142a4a 0%, #0a1829 55%, #050d18 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    font-family: 'Montserrat', sans-serif;
    overflow: hidden;
    position: relative;
  }}

  /* Top brand border */
  .gold-bar {{
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 12px;
    background: linear-gradient(90deg, #9E7520, #F5D48A, #D6A642, #9E7520);
  }}

  .top-brand {{
    position: absolute;
    top: 130px;
    text-align: center;
  }}
  .brand-pill {{
    display: inline-block;
    padding: 8px 24px;
    border-radius: 30px;
    background: rgba(16, 42, 67, 0.85);
    border: 1px solid rgba(214, 166, 66, 0.6);
    color: #F5D48A;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 3px;
  }}

  /* Subtle Luxury Geometric Concentric Ring Grid */
  .bg-grid {{
    position: absolute;
    width: 960px;
    height: 960px;
    border-radius: 50%;
    border: 1px dashed rgba(214, 166, 66, 0.15);
  }}

  /* Main Luxury Highlight Emblem Circle (Fits Instagram 70px Profile Circle Impeccably) */
  .highlight-circle {{
    width: 820px;
    height: 820px;
    border-radius: 50%;
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 45% 35%, rgba(22, 52, 88, 0.95) 0%, rgba(10, 24, 42, 0.98) 75%);
    box-shadow: 
      0 0 90px rgba(0, 0, 0, 0.85),
      inset 0 0 50px rgba(214, 166, 66, 0.12);
  }}

  /* Concentric Hairline Gold Rings */
  .ring-outer {{
    position: absolute;
    inset: 12px;
    border-radius: 50%;
    border: 1.5px solid rgba(214, 166, 66, 0.35);
  }}
  .ring-accent {{
    position: absolute;
    inset: 22px;
    border-radius: 50%;
    border: 3.5px solid;
    border-color: #F5D48A #D6A642 #9E7520 #D6A642;
    box-shadow: 0 0 25px rgba(214, 166, 66, 0.3);
  }}
  .ring-inner {{
    position: absolute;
    inset: 40px;
    border-radius: 50%;
    border: 1px solid rgba(245, 212, 138, 0.4);
  }}

  /* 4 Cardinal Diamond Jewels */
  .diamond {{
    position: absolute;
    width: 14px;
    height: 14px;
    background: linear-gradient(135deg, #FFFFFF, #F5D48A, #D6A642);
    transform: rotate(45deg);
    box-shadow: 0 0 10px rgba(245, 212, 138, 0.7);
  }}
  .diamond.top {{ top: 15px; }}
  .diamond.bottom {{ bottom: 15px; }}
  .diamond.left {{ left: 15px; }}
  .diamond.right {{ right: 15px; }}

  /* Center Icon Container */
  .icon-wrap {{
    width: 250px;
    height: 250px;
    margin-bottom: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 12px 28px rgba(214, 166, 66, 0.5));
  }}
  .icon-wrap svg {{
    width: 100%;
    height: 100%;
  }}

  /* Typography */
  .title {{
    font-family: 'Cinzel', serif;
    font-size: 52px;
    font-weight: 700;
    letter-spacing: 12px;
    margin-left: 12px;
    background: linear-gradient(135deg, #FFFFFF 0%, #F5D48A 45%, #D6A642 80%, #9E7520 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-transform: uppercase;
    text-shadow: 0 4px 15px rgba(0,0,0,0.4);
  }}
  
  .sub {{
    font-family: 'Montserrat', sans-serif;
    font-size: 19px;
    font-weight: 600;
    letter-spacing: 6px;
    margin-left: 6px;
    color: #A0B2C6;
    text-transform: uppercase;
    margin-top: 14px;
  }}

  /* Bottom CTA (Fullscreen only) */
  .bottom-cta {{
    position: absolute;
    bottom: 120px;
    text-align: center;
  }}
  .cta-pill {{
    display: inline-block;
    padding: 18px 48px;
    border-radius: 40px;
    background: linear-gradient(135deg, #F5D48A, #D6A642);
    color: #0A1625;
    font-size: 22px;
    font-weight: 800;
    letter-spacing: 1px;
    box-shadow: 0 10px 30px rgba(214, 166, 66, 0.4);
    margin-bottom: 16px;
  }}
  .cta-sub {{
    color: #A0B2C6;
    font-size: 18px;
    letter-spacing: 0.5px;
  }}
</style>
</head>
<body>
  <div class="gold-bar"></div>
  {top_content}

  <div class="bg-grid"></div>
  <div class="highlight-circle">
    <div class="ring-outer"></div>
    <div class="ring-accent"></div>
    <div class="ring-inner"></div>
    
    <div class="diamond top"></div>
    <div class="diamond bottom"></div>
    <div class="diamond left"></div>
    <div class="diamond right"></div>

    <div class="icon-wrap">
      {svg_icon}
    </div>

    <div class="title">{spec["title"]}</div>
    <div class="sub">{spec["subtitle"]}</div>
  </div>

  {bottom_content}
</body>
</html>
"""
    return html

# -------------------------------------------------------------------------
# EDITORIAL STORY SLIDE HTML/CSS TEMPLATE (1080x1920)
# Matches user's uploaded Image 1 (minimal navy layout) & Image 4 (process steps)
# -------------------------------------------------------------------------
def render_html_story(story_data, series_name, story_num, total_stories):
    badge = story_data.get("badge", "AUCTION GUIDE")
    title = story_data["title"]
    subtitle = story_data.get("subtitle", "")
    photo_file = story_data.get("photo", "emd_financial.jpg")
    photo_path = Path("branding/assets") / photo_file
    photo_uri = "file:///" + str(photo_path.resolve()).replace("\\", "/")

    logo_path = Path("branding/kp_logo_transparent.png")
    logo_uri = "file:///" + str(logo_path.resolve()).replace("\\", "/")

    # Build Points Cards
    points_html = ""
    points = story_data.get("points", [])
    for idx, pt in enumerate(points, 1):
        if isinstance(pt, (tuple, list)):
            p_title, p_desc = pt[0], pt[1]
        elif isinstance(pt, dict):
            p_title, p_desc = pt.get("title", ""), pt.get("body", "")
        else:
            p_title, p_desc = str(pt), ""

        points_html += f"""
        <div class="point-card">
          <div class="point-num">{idx:02d}</div>
          <div class="point-content">
            <div class="point-title">{p_title}</div>
            <div class="point-desc">{p_desc}</div>
          </div>
        </div>
        """

    # Optional Highlight Card
    hl_html = ""
    if "highlight_card" in story_data:
        hl = story_data["highlight_card"]
        hl_html = f"""
        <div class="highlight-card">
          <div class="hl-tag">{hl.get('title', '').upper()}</div>
          <div class="hl-val">{hl.get('value', '')}</div>
          <div class="hl-sub">{hl.get('sub', '')}</div>
        </div>
        """

    # Optional Important Note
    note_html = ""
    if "important_note" in story_data:
        note_html = f"""
        <div class="note-box">
          <div class="note-icon">⚠️</div>
          <div class="note-text">{story_data['important_note']}</div>
        </div>
        """

    cta_text = story_data.get("cta", "DM 'DEAL' FOR COMPLETE DETAILS")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Montserrat:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px;
    height: 1920px;
    background: #081220;
    font-family: 'Montserrat', sans-serif;
    color: #FFFFFF;
    overflow: hidden;
    position: relative;
    display: flex;
    flex-direction: column;
  }}

  /* Top Gold Bar */
  .top-gold-bar {{
    position: absolute;
    top: 0; left: 0; right: 0; height: 12px;
    background: linear-gradient(90deg, #9E7520, #F5D48A, #D6A642, #9E7520);
    z-index: 10;
  }}

  /* Editorial Hero Photo Area */
  .hero-container {{
    position: relative;
    width: 1080px;
    height: 720px;
    overflow: hidden;
  }}
  .hero-photo {{
    width: 100%;
    height: 100%;
    object-fit: cover;
  }}
  .hero-overlay {{
    position: absolute;
    inset: 0;
    background: linear-gradient(to bottom, 
      rgba(8, 18, 32, 0.4) 0%, 
      rgba(8, 18, 32, 0.1) 40%, 
      rgba(8, 18, 32, 0.85) 80%, 
      #081220 100%);
  }}

  /* Floating Header Badges */
  .header-bar {{
    position: absolute;
    top: 50px;
    left: 60px;
    right: 60px;
    display: flex;
    justify-content: space-between;
    align-items: center;
    z-index: 5;
  }}
  .badge-pill {{
    background: rgba(10, 24, 42, 0.85);
    border: 1.5px solid #D6A642;
    padding: 10px 24px;
    border-radius: 30px;
    color: #F5D48A;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    backdrop-filter: blur(8px);
    box-shadow: 0 6px 20px rgba(0,0,0,0.4);
  }}
  .logo-capsule {{
    background: #FFFDF8;
    border: 2px solid #D6A642;
    border-radius: 22px;
    padding: 4px 16px;
    display: flex;
    align-items: center;
    justify-content: center;
    height: 52px;
    box-shadow: 0 6px 20px rgba(0,0,0,0.45);
  }}
  .kp-logo {{
    height: 42px;
    width: auto;
    object-fit: contain;
    display: block;
  }}
  .step-pill {{
    background: rgba(16, 42, 67, 0.9);
    border: 1px solid rgba(255,255,255,0.25);
    padding: 10px 22px;
    border-radius: 30px;
    color: #FFFFFF;
    font-size: 18px;
    font-weight: 700;
    letter-spacing: 1px;
    backdrop-filter: blur(8px);
  }}

  .series-tag {{
    position: absolute;
    bottom: 24px;
    left: 60px;
    color: #D6A642;
    font-size: 20px;
    font-weight: 700;
    letter-spacing: 4px;
    text-transform: uppercase;
    z-index: 5;
  }}

  /* Content Section (Lower Body) */
  .content-area {{
    flex: 1;
    padding: 10px 60px 40px 60px;
    display: flex;
    flex-direction: column;
    justify-content: flex-start;
  }}

  .main-title {{
    font-family: 'Cinzel', serif;
    font-size: 46px;
    font-weight: 700;
    color: #FFFFFF;
    line-height: 1.25;
    margin-bottom: 12px;
    text-shadow: 0 4px 15px rgba(0,0,0,0.6);
  }}

  .subtitle {{
    font-size: 22px;
    color: #CBD5E1;
    line-height: 1.5;
    margin-bottom: 28px;
    font-weight: 400;
  }}

  /* Highlight Card */
  .highlight-card {{
    background: linear-gradient(135deg, rgba(20, 48, 80, 0.9), rgba(12, 28, 48, 0.95));
    border: 2px solid #D6A642;
    border-radius: 20px;
    padding: 24px 30px;
    margin-bottom: 24px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.4);
  }}
  .hl-tag {{
    font-size: 16px;
    font-weight: 700;
    letter-spacing: 2px;
    color: #A0B2C6;
    margin-bottom: 8px;
  }}
  .hl-val {{
    font-size: 46px;
    font-weight: 800;
    color: #F5D48A;
    margin-bottom: 8px;
    font-family: 'Cinzel', serif;
  }}
  .hl-sub {{
    font-size: 20px;
    color: #34D399;
    font-weight: 600;
  }}

  /* Numbered Points Cards (From Reference Image 1 & 4) */
  .points-container {{
    display: flex;
    flex-direction: column;
    gap: 16px;
    margin-bottom: 24px;
  }}
  .point-card {{
    background: rgba(18, 40, 68, 0.65);
    border: 1px solid rgba(214, 166, 66, 0.25);
    border-radius: 16px;
    padding: 18px 24px;
    display: flex;
    align-items: flex-start;
    gap: 20px;
    backdrop-filter: blur(10px);
    box-shadow: 0 4px 15px rgba(0,0,0,0.25);
  }}
  .point-num {{
    background: linear-gradient(135deg, #1A4470, #0E2A4A);
    border: 1.5px solid #D6A642;
    color: #FFFFFF;
    font-weight: 800;
    font-size: 18px;
    min-width: 46px;
    height: 40px;
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 4px 10px rgba(0,0,0,0.3);
  }}
  .point-content {{
    flex: 1;
  }}
  .point-title {{
    font-size: 22px;
    font-weight: 700;
    color: #F5D48A;
    margin-bottom: 6px;
  }}
  .point-desc {{
    font-size: 19px;
    color: #F1F5F9;
    line-height: 1.45;
    font-weight: 400;
  }}

  /* Note Box */
  .note-box {{
    background: rgba(45, 30, 15, 0.85);
    border: 1.5px solid #F59E0B;
    border-radius: 16px;
    padding: 16px 22px;
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 24px;
  }}
  .note-icon {{ font-size: 26px; }}
  .note-text {{
    font-size: 18px;
    color: #FDE68A;
    line-height: 1.4;
    font-weight: 500;
  }}

  /* Bottom Fixed CTA Button */
  .cta-wrapper {{
    position: absolute;
    bottom: 50px;
    left: 60px;
    right: 60px;
    display: flex;
    flex-direction: column;
    align-items: center;
  }}
  .cta-btn {{
    width: 100%;
    padding: 22px 30px;
    border-radius: 35px;
    background: linear-gradient(135deg, #FFFFFF 0%, #F5D48A 30%, #D6A642 70%, #9E7520 100%);
    color: #0A1625;
    font-size: 24px;
    font-weight: 800;
    letter-spacing: 1.5px;
    text-align: center;
    box-shadow: 0 10px 30px rgba(214, 166, 66, 0.45);
    text-transform: uppercase;
  }}
  .watermark {{
    margin-top: 14px;
    color: #64748B;
    font-size: 16px;
    letter-spacing: 1px;
    font-weight: 500;
  }}
</style>
</head>
<body>
  <div class="top-gold-bar"></div>

  <!-- Hero Photo -->
  <div class="hero-container">
    <img class="hero-photo" src="{photo_uri}">
    <div class="hero-overlay"></div>
    <div class="header-bar">
      <div class="badge-pill">{badge}</div>
      <div class="logo-capsule">
        <img src="{logo_uri}" class="kp-logo" alt="KP Auction Reality">
      </div>
      <div class="step-pill">{story_num:02d} / {total_stories:02d}</div>
    </div>
    <div class="series-tag">{series_name}</div>
  </div>

  <!-- Lower Content Area -->
  <div class="content-area">
    <div class="main-title">{title}</div>
    {f'<div class="subtitle">{subtitle}</div>' if subtitle else ''}
    
    {hl_html}
    <div class="points-container">
      {points_html}
    </div>
    {note_html}
  </div>

  <!-- Bottom CTA -->
  <div class="cta-wrapper">
    <div class="cta-btn">{cta_text}</div>
    <div class="watermark">KP AUCTION REALITY • @bankauctions_deals • Gujarat Real Estate Advisory</div>
  </div>
</body>
</html>
"""
    return html

def render_with_chrome(html_content, output_image_path, width=1080, height=1080):
    temp_html = TEMP_DIR / "render_temp.html"
    with open(temp_html, "w", encoding="utf-8") as f:
        f.write(html_content)

    abs_html = "file:///" + str(temp_html.resolve()).replace("\\", "/")
    abs_out = str(Path(output_image_path).resolve())

    cmd = [
        CHROME_PATH,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={width},{height}",
        f"--screenshot={abs_out}",
        abs_html
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return output_image_path

# -------------------------------------------------------------------------
# BATCH PRODUCTION RUNNER
# -------------------------------------------------------------------------
from auctions.instagram.highlight_generator import HIGHLIGHT_SPECS
from auctions.instagram.story_pro_generator import STORIES_DATA

def build_all_assets():
    covers_dir = Path("branding/highlights/covers")
    covers_fs_dir = Path("branding/highlights/covers_fullscreen")
    series_base_dir = Path("branding/highlights/full_series")

    covers_dir.mkdir(parents=True, exist_ok=True)
    covers_fs_dir.mkdir(parents=True, exist_ok=True)
    series_base_dir.mkdir(parents=True, exist_ok=True)

    print("================================================================")
    print("CHROME HEADLESS LUXURY RENDERER: STARTING BATCH PRODUCTION")
    print("================================================================")

    # 1. RENDER 9 HIGHLIGHT COVERS (Square 1:1) & FULLSCREEN (9:16)
    print("\n[PHASE 1] Rendering 9 Luxury Highlight Covers (1080x1080 & 1080x1920)...")
    for spec in HIGHLIGHT_SPECS:
        cover_path = covers_dir / f"{spec['id']}_cover.jpg"
        cover_fs_path = covers_fs_dir / f"{spec['id']}_cover_fullscreen.jpg"
        
        # Render 1080x1080
        html_sq = render_html_cover(spec, is_fullscreen=False)
        render_with_chrome(html_sq, cover_path, width=1080, height=1080)
        
        # Render 1080x1920
        html_fs = render_html_cover(spec, is_fullscreen=True)
        render_with_chrome(html_fs, cover_fs_path, width=1080, height=1920)
        
        print(f"  ✓ Rendered Cover: {spec['title']}")

    # 2. RENDER 62 STORIES WITH EDITORIAL REAL PHOTOGRAPHY
    print("\n[PHASE 2] Rendering 62 Editorial Stories with Real Photography (1080x1920)...")
    total_stories = sum(len(v["stories"]) for v in STORIES_DATA.values())
    count = 0

    for series_key, series_info in STORIES_DATA.items():
        series_dir = series_base_dir / series_key
        series_dir.mkdir(parents=True, exist_ok=True)
        
        stories = series_info["stories"]
        tot = len(stories)
        print(f"\n  -> Rendering [{series_info['name'].upper()}] ({tot} stories)...")

        for idx, s in enumerate(stories, 1):
            out_file = series_dir / f"story_{idx:02d}.jpg"
            html_story = render_html_story(
                story_data=s,
                series_name=series_info["name"],
                story_num=idx,
                total_stories=tot
            )
            render_with_chrome(html_story, out_file, width=1080, height=1920)
            count += 1
            print(f"     ✓ Story {idx:02d}/{tot:02d}: {s['title'][:40]}...")

    print("\n================================================================")
    print(f"[SUCCESS] All {len(HIGHLIGHT_SPECS)*2} Covers & {count} Stories Rendered with Chrome!")
    print("================================================================")

if __name__ == "__main__":
    import sys
    sys.path.append(r"repo/backend")
    build_all_assets()

