import os
import re

INDEX_PATH = r"E:\Projects\Bank Auction\repo\frontend\public\index.html"

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    c = f.read()

# 1. Update Title & Meta
c = re.sub(
    r'<title>.*?</title>',
    '<title>KP Auction Realty — Smart Bids. Better Investments. | SARFAESI & DRT Intelligence</title>',
    c,
    count=1
)

# 2. Update Header Brand Block
target_brand_pattern = re.compile(
    r'<!-- Logo & Brand Identity -->\s*<div onclick="if\(currentDetailProp\) closePropertyDetail\(\);" class="flex items-center gap-2 sm:gap-3\.5 min-w-0 cursor-pointer">.*?</div>\s*</div>\s*</div>',
    re.DOTALL
)

new_brand = '''<!-- Logo & Brand Identity -->
        <div onclick="if(currentDetailProp) closePropertyDetail();" class="flex items-center gap-2 sm:gap-3.5 min-w-0 cursor-pointer group">
          <div class="h-10 sm:h-12 w-10 sm:w-12 flex-shrink-0 rounded-xl bg-white dark:bg-slate-800 p-0.5 flex items-center justify-center shadow-md border border-amber-500/40 ring-1 ring-amber-500/20 overflow-hidden">
            <img src="/kp_logo.png" alt="KP Auction Realty" class="h-full w-full object-contain transform group-hover:scale-105 transition-transform duration-200" />
          </div>
          <div class="min-w-0">
            <div class="flex items-center gap-1.5 sm:gap-2">
              <span class="font-black text-sm sm:text-xl tracking-tight text-slate-900 dark:text-white whitespace-nowrap">KP AUCTION <span class="text-amber-600 dark:text-amber-500">REALTY</span></span>
              <span class="inline-flex text-[9px] sm:text-[11px] font-bold px-1.5 sm:px-2.5 py-0.5 bg-amber-50 text-amber-800 dark:bg-amber-950 dark:text-amber-300 border border-amber-200 dark:border-amber-800 rounded-full font-mono items-center gap-1 shadow-xs whitespace-nowrap">
                <span class="w-1.5 h-1.5 sm:w-2 sm:h-2 bg-emerald-500 rounded-full animate-pulse"></span>
                <span id="navLiveBadgeText">10 Live</span>
              </span>
            </div>
            <p class="text-[9px] sm:text-xs text-amber-700 dark:text-amber-400 font-bold uppercase tracking-wider truncate">Smart Bids. Better Investments.</p>
          </div>
        </div>'''

if target_brand_pattern.search(c):
    c = target_brand_pattern.sub(new_brand, c, count=1)
    print("Successfully replaced Header Brand with KP Auction Realty logo and title!")
else:
    print("Regex brand pattern did not match directly, checking fallback...")
    fallback_old = '''<span class="font-extrabold text-sm sm:text-xl tracking-tight text-slate-900 dark:text-white whitespace-nowrap">BankAuction<span class="text-emerald-600 dark:text-emerald-400">.AI</span></span>'''
    if fallback_old in c:
        print("Found fallback text, applying exact substring replacement...")
        # Replace the entire div containing building-2 icon and BankAuction.AI
        part1 = c.split('<!-- Logo & Brand Identity -->')[0] + '<!-- Logo & Brand Identity -->\n        '
        part2 = c.split('<!-- Logo & Brand Identity -->')[1]
        # find the end of the brand div (before <!-- Center Search Bar -->)
        brand_end = part2.find('<!-- Center Search Bar -->')
        c = part1 + new_brand + '\n\n        ' + part2[brand_end:]
        print("Fallback replacement done!")

# 3. Update Hero Title
c = c.replace(
    'Bank Auction Properties in Ahmedabad',
    'KP Auction Realty — Bank Auction Properties in Ahmedabad'
)

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(c)

print("index.html fully updated!")
