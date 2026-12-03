import os
import subprocess

html_content = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800&family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    width: 1080px;
    height: 1080px;
    background: radial-gradient(circle at center, #132a48 0%, #0a1829 60%, #050d18 100%);
    display: flex;
    align-items: center;
    justify-content: center;
    font-family: 'Montserrat', sans-serif;
    overflow: hidden;
    position: relative;
  }
  
  /* Subtle luxury geometric backdrop */
  .bg-grid {
    position: absolute;
    width: 1000px;
    height: 1000px;
    border-radius: 50%;
    border: 1px dashed rgba(214, 166, 66, 0.15);
  }
  
  /* Instagram Circular Highlight Boundary Guideline */
  .highlight-circle {
    width: 860px;
    height: 860px;
    border-radius: 50%;
    position: relative;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    background: radial-gradient(circle at 40% 30%, rgba(20, 48, 80, 0.9) 0%, rgba(10, 24, 42, 0.98) 75%);
    box-shadow: 
      0 0 80px rgba(0, 0, 0, 0.8),
      inset 0 0 60px rgba(214, 166, 66, 0.08);
  }
  
  /* Outer Metallic Gold Luxury Rings */
  .ring-outer {
    position: absolute;
    inset: 12px;
    border-radius: 50%;
    border: 2px solid rgba(214, 166, 66, 0.4);
  }
  .ring-accent {
    position: absolute;
    inset: 24px;
    border-radius: 50%;
    border: 3px solid;
    border-color: #f5d48a #d6a642 #a87e28 #d6a642;
    box-shadow: 0 0 25px rgba(214, 166, 66, 0.25);
  }
  .ring-inner {
    position: absolute;
    inset: 44px;
    border-radius: 50%;
    border: 1px solid rgba(245, 212, 138, 0.35);
  }

  /* 4 Cardinal Diamond Accents */
  .diamond {
    position: absolute;
    width: 14px;
    height: 14px;
    background: linear-gradient(135deg, #f5d48a, #d6a642);
    transform: rotate(45deg);
    box-shadow: 0 0 10px rgba(245, 212, 138, 0.6);
  }
  .diamond.top { top: 17px; }
  .diamond.bottom { bottom: 17px; }
  .diamond.left { left: 17px; }
  .diamond.right { right: 17px; }

  /* Center Icon Container */
  .icon-wrap {
    width: 240px;
    height: 240px;
    margin-bottom: 24px;
    display: flex;
    align-items: center;
    justify-content: center;
    filter: drop-shadow(0 10px 25px rgba(214, 166, 66, 0.45));
  }
  .icon-wrap svg {
    width: 100%;
    height: 100%;
  }

  /* Typography */
  .title {
    font-family: 'Cinzel', serif;
    font-size: 54px;
    font-weight: 700;
    letter-spacing: 12px;
    margin-left: 12px; /* optical center with letter spacing */
    background: linear-gradient(135deg, #ffffff 0%, #f5d48a 40%, #d6a642 80%, #a87e28 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    text-transform: uppercase;
    text-shadow: 0 4px 20px rgba(0,0,0,0.5);
  }
  
  .sub {
    font-family: 'Montserrat', sans-serif;
    font-size: 20px;
    font-weight: 600;
    letter-spacing: 6px;
    margin-left: 6px;
    color: #a0b2c6;
    text-transform: uppercase;
    margin-top: 14px;
  }
</style>
</head>
<body>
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
      <!-- Luxury Villa / Real Estate Emblem SVG -->
      <svg viewBox="0 0 100 100" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M50 14L15 44V84C15 85.1 15.9 86 17 86H83C84.1 86 85 85.1 85 84V44L50 14Z" stroke="url(#goldGrad)" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"/>
        <path d="M50 14L85 44M50 14L15 44" stroke="#ffffff" stroke-width="1.5" stroke-opacity="0.8"/>
        <!-- Luxury Tower Windows -->
        <rect x="32" y="46" width="12" height="16" rx="2" stroke="url(#goldGrad)" stroke-width="2.5"/>
        <rect x="56" y="46" width="12" height="16" rx="2" stroke="url(#goldGrad)" stroke-width="2.5"/>
        <!-- Grand Arch Doorway -->
        <path d="M42 86V68C42 63.6 45.6 60 50 60C54.4 60 58 63.6 58 68V86" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round"/>
        <!-- Foundation Plinth -->
        <line x1="10" y1="90" x2="90" y2="90" stroke="url(#goldGrad)" stroke-width="3" stroke-linecap="round"/>
        <defs>
          <linearGradient id="goldGrad" x1="10" y1="10" x2="90" y2="90" gradientUnits="userSpaceOnUse">
            <stop stop-color="#FFFFFF"/>
            <stop offset="0.2" stop-color="#F5D48A"/>
            <stop offset="0.6" stop-color="#D6A642"/>
            <stop offset="1" stop-color="#9E7520"/>
          </linearGradient>
        </defs>
      </svg>
    </div>

    <div class="title">Properties</div>
    <div class="sub">Verified Auctions</div>
  </div>
</body>
</html>
"""

with open("test_cover.html", "w", encoding="utf-8") as f:
    f.write(html_content)

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
abs_html = "file:///" + os.path.abspath("test_cover.html").replace("\\", "/")
abs_out = os.path.abspath("test_cover.png")

cmd = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1080,1080",
    f"--screenshot={abs_out}",
    abs_html
]
res = subprocess.run(cmd, capture_output=True, text=True)
print("Cover rendered. Exists:", os.path.exists(abs_out), "Size:", os.path.getsize(abs_out) if os.path.exists(abs_out) else 0)
