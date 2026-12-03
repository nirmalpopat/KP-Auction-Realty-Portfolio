INDEX_PATH = r"e:\Projects\Bank Auction\repo\frontend\public\index.html"

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    html = f.read()

def replace_between(text, start_marker, end_marker, replacement):
    s = text.find(start_marker)
    assert s != -1, f"Start marker not found: {start_marker[:80]!r}"
    e = text.find(end_marker, s + len(start_marker))
    assert e != -1, f"End marker not found: {end_marker[:80]!r}"
    return text[:s] + replacement + "\n" + text[e:]

# 1. Update theme-color meta tag and tailwind.config to remap emerald/teal/brand to KP Auction Realty's Imperial Gold & Royal Navy palette
html = html.replace('<meta name="theme-color" content="#059669" />', '<meta name="theme-color" content="#0A1628" />')

new_tailwind_config = """  <script>
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          fontFamily: {
            sans: ['"Plus Jakarta Sans"', 'sans-serif'],
            mono: ['"JetBrains Mono"', 'monospace']
          },
          colors: {
            /* Remapped to KP Auction Realty Logo Palette:
               - Imperial Gold / Gavel Bronze (#C59235 / #A87922 / #8A6017)
               - Royal Midnight Navy (#0A1628 / #142847) */
            emerald: {
              50: '#FBF8F1',
              100: '#F5EBD6',
              200: '#EAD5AC',
              300: '#DFBA7B',
              400: '#D4A351',
              500: '#C59235',
              600: '#A87922',
              700: '#8A6017',
              800: '#6E4B12',
              900: '#54390F',
              950: '#2D1E07'
            },
            teal: {
              50: '#F2F5F9',
              100: '#E1E8F0',
              200: '#C3D1E1',
              300: '#94ACC6',
              400: '#5C7CFA',
              500: '#2B4C7E',
              600: '#142847',
              700: '#0F213A',
              800: '#0A1628',
              900: '#07101E',
              950: '#040911'
            },
            brand: {
              navy: '#0A1628',
              navyLight: '#162D4C',
              gold: '#C59235',
              goldLight: '#D4AF37',
              goldDark: '#8A6017',
              champagne: '#FBF8F1'
            }
          }
        }
      }
    }
  </script>"""

html = replace_between(
    html,
    "  <script>\n    tailwind.config =",
    "  <style>",
    new_tailwind_config + "\n"
)

# 2. Update custom CSS rules in <style> from green (#10B981 / #059669) to KP Royal Navy (#0A1628) & Imperial Gold (#C59235 / #A87922)
new_style_block = """  <style>
    body {
      background-color: #FAF8F5;
      background-image: 
        radial-gradient(at 0% 0%, rgba(197, 146, 53, 0.08) 0px, transparent 45%),
        radial-gradient(at 100% 0%, rgba(10, 22, 40, 0.06) 0px, transparent 45%),
        radial-gradient(at 50% 100%, rgba(212, 175, 55, 0.05) 0px, transparent 50%);
      color: #0A1628;
      min-height: 100vh;
    }

    .prop-card {
      background: #FFFFFF;
      border: 1px solid #E6E0D4;
      box-shadow: 0 2px 6px 0 rgba(10, 22, 40, 0.05), 0 1px 2px -1px rgba(10, 22, 40, 0.04);
      transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .prop-card:hover {
      border-color: #C59235;
      transform: translateY(-4px);
      box-shadow: 0 20px 28px -6px rgba(10, 22, 40, 0.10), 0 8px 12px -6px rgba(197, 146, 53, 0.14), 0 0 0 1px rgba(197, 146, 53, 0.25);
    }

    .light-panel {
      background: #FFFFFF;
      border: 1px solid #E6E0D4;
      box-shadow: 0 2px 5px 0 rgba(10, 22, 40, 0.04);
    }

    .light-subbox {
      background: #FAF8F5;
      border: 1px solid #EFE9DC;
    }

    .thumb-scroll::-webkit-scrollbar { height: 5px; }
    .thumb-scroll::-webkit-scrollbar-thumb { background: #D4C5A9; border-radius: 4px; }
    .thumb-scroll::-webkit-scrollbar-thumb:hover { background: #A87922; }

    html.dark body {
      background-color: #060D1A;
      background-image: 
        radial-gradient(at 0% 0%, rgba(197, 146, 53, 0.10) 0px, transparent 50%),
        radial-gradient(at 100% 0%, rgba(20, 40, 71, 0.25) 0px, transparent 50%);
      color: #F8FAFC;
    }
    html.dark .prop-card {
      background: rgba(10, 22, 40, 0.88);
      border-color: rgba(212, 175, 55, 0.16);
      box-shadow: 0 4px 12px -1px rgba(0, 0, 0, 0.45);
    }
    html.dark .prop-card:hover {
      border-color: rgba(212, 175, 55, 0.55);
      box-shadow: 0 20px 35px -10px rgba(0, 0, 0, 0.7);
    }
    html.dark .light-panel {
      background: rgba(10, 22, 40, 0.92);
      border-color: rgba(212, 175, 55, 0.15);
    }
    html.dark .light-subbox {
      background: rgba(6, 13, 26, 0.75);
      border-color: rgba(212, 175, 55, 0.10);
    }
  
    #leafletMapContainer .leaflet-popup-content-wrapper,
    #pdpLeafletMap .leaflet-popup-content-wrapper {
      border-radius: 1rem;
      padding: 0;
      overflow: hidden;
      box-shadow: 0 20px 25px -5px rgba(10, 22, 40, 0.15), 0 8px 10px -6px rgba(10, 22, 40, 0.1);
    }
    #leafletMapContainer .leaflet-popup-content,
    #pdpLeafletMap .leaflet-popup-content {
      margin: 0;
      line-height: 1.4;
    }
    #pdpLeafletMap {
      min-height: 240px;
      overflow: hidden !important;
      max-width: 100% !important;
      position: relative !important;
    }
    #pdpLeafletMap .leaflet-pane,
    #pdpLeafletMap .leaflet-tile-pane,
    #pdpLeafletMap .leaflet-map-pane {
      max-width: 100% !important;
    }
    #leafletMapContainer {
      overflow: hidden !important;
      max-width: 100% !important;
    }
    .custom-gis-pin {
      display: flex;
      align-items: center;
      justify-content: center;
      transition: transform 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .custom-gis-pin:hover {
      transform: scale(1.35);
      z-index: 9999 !important;
    }

    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
    }
    
    /* Mobile Touch & Safe Area Insets */
    .safe-bottom {
      padding-bottom: max(0.75rem, env(safe-area-inset-bottom, 0px));
    }
    .touch-scroll {
      -webkit-overflow-scrolling: touch;
      overscroll-behavior-x: contain;
    }
    * {
      -webkit-tap-highlight-color: transparent;
    }
    button:active, a:active {
      transform: scale(0.98);
    }
    @media (max-width: 639px) {
      .pdp-sticky-top {
        top: 4rem !important;
      }
    }

    .animate-fadeIn {
      animation: fadeIn 0.25s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    .pdp-sticky-card {
      position: -webkit-sticky;
      position: sticky;
      top: 5.5rem;
    }
    @media print {
      body { background: #ffffff !important; color: #000000 !important; }
      header, #catalogViewSection, #infiniteScrollContainer, #aiChatToggleBtn, #aiChatWindow, #scraperConsoleDrawer, .pdp-no-print {
        display: none !important;
      }
      #propertyDetailViewSection { display: block !important; }
      .pdp-sticky-card { position: static !important; }
    }

    /* Strict Mobile Viewport & Flex/Grid Overflow Containment */
    html, body {
      width: 100%;
      max-width: 100vw;
      overflow-x: hidden;
      position: relative;
    }
    main, #catalogViewSection, #propertyDetailViewSection, #cardsContainer {
      width: 100%;
      max-width: 100%;
      min-width: 0;
    }
    .prop-card, .light-panel {
      max-width: 100%;
      min-width: 0;
    }
    @media (max-width: 639px) {
      #pdpLeafletMap .leaflet-popup-content-wrapper {
        max-width: 230px !important;
      }
      #pdpLeafletMap .leaflet-popup-content {
        max-width: 210px !important;
        font-size: 11px !important;
      }
    }

    /* KP Auction Realty Luxury Royal Navy & Imperial Gold Design System */
    .kp-gold-gradient-text {
      background: linear-gradient(180deg, #D4AF37 0%, #B8860B 55%, #8A6017 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }
    .kp-navy-gold-btn {
      background: linear-gradient(135deg, #0A1628 0%, #162D4C 55%, #0A1628 100%);
      color: #FBF8F1 !important;
      border: 1px solid rgba(212, 175, 55, 0.55);
      box-shadow: 0 4px 14px rgba(10, 22, 40, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.12);
    }
    .kp-navy-gold-btn:hover {
      background: linear-gradient(135deg, #122440 0%, #1E3B63 55%, #122440 100%);
      border-color: #D4AF37;
      box-shadow: 0 6px 20px rgba(197, 146, 53, 0.28);
    }
    .bento-card {
      position: relative;
      overflow: hidden;
      transition: all 0.28s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .bento-card::before {
      content: '';
      position: absolute;
      inset: 0;
      background: radial-gradient(350px circle at var(--mouse-x, 50%) var(--mouse-y, 0%), rgba(197, 146, 53, 0.12), transparent 70%);
      opacity: 0;
      transition: opacity 0.3s ease;
      pointer-events: none;
    }
    .bento-card:hover::before {
      opacity: 1;
    }
    .bento-card:hover {
      border-color: rgba(197, 146, 53, 0.55);
      transform: translateY(-2px);
      box-shadow: 0 12px 24px -8px rgba(10, 22, 40, 0.14);
    }
    .glass-dock {
      background: rgba(10, 22, 40, 0.95);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border: 1px solid rgba(212, 175, 55, 0.35);
      box-shadow: 0 20px 40px -10px rgba(10, 22, 40, 0.6), 0 0 25px -5px rgba(197, 146, 53, 0.28);
    }
    .pdp-nav-pill.scroll-spy-active {
      background: linear-gradient(135deg, #0A1628 0%, #162D4C 100%) !important;
      color: #F5EBD6 !important;
      border: 1px solid rgba(212, 175, 55, 0.5) !important;
      font-weight: 700 !important;
      box-shadow: 0 2px 8px rgba(10, 22, 40, 0.25);
    }
    .corridor-chip-active {
      background: linear-gradient(135deg, #0A1628 0%, #162D4C 100%) !important;
      color: #F5EBD6 !important;
      border-color: #C59235 !important;
      box-shadow: 0 4px 12px rgba(10, 22, 40, 0.22);
    }
  </style>"""

html = replace_between(
    html,
    "  <style>",
    "</head>",
    new_style_block
)

# 3. Align Header Brand Identity 1:1 with kp_logo.png ("KP" in Metallic Gold, "AUCTION REALTY" in Deep Royal Navy, "SMART BIDS. BETTER INVESTMENTS." in Bronze-Gold)
old_logo_block = """        <!-- Logo & Brand Identity -->
        <div onclick="if(currentDetailProp) closePropertyDetail();" class="flex items-center gap-2 sm:gap-3.5 min-w-0 cursor-pointer group">
          <div class="h-9 sm:h-12 w-9 sm:w-12 flex-shrink-0 rounded-xl bg-white dark:bg-slate-800 p-0.5 flex items-center justify-center shadow-md border border-amber-500/40 ring-1 ring-amber-500/20 overflow-hidden">
            <img src="/kp_logo.png" alt="KP Auction Realty" class="h-full w-full object-contain transform group-hover:scale-105 transition-transform duration-200" />
          </div>
          <div class="min-w-0">
            <div class="flex items-center gap-1.5 sm:gap-2">
              <span class="font-black text-xs sm:text-xl tracking-tight text-slate-900 dark:text-white whitespace-nowrap">KP AUCTION <span class="text-amber-600 dark:text-amber-500">REALTY</span></span>
              <span class="hidden sm:inline-flex text-[9px] sm:text-[11px] font-bold px-1.5 sm:px-2.5 py-0.5 bg-amber-50 text-amber-800 dark:bg-amber-950 dark:text-amber-300 border border-amber-200 dark:border-amber-800 rounded-full font-mono items-center gap-1 shadow-xs whitespace-nowrap">
                <span class="w-1.5 h-1.5 sm:w-2 sm:h-2 bg-emerald-500 rounded-full animate-pulse"></span>
                <span id="navLiveBadgeText">10 Live</span>
              </span>
            </div>
            <p class="text-[8px] sm:text-xs text-amber-700 dark:text-amber-400 font-bold uppercase tracking-wider truncate">Smart Bids. Better Investments.</p>
          </div>
        </div>"""

new_logo_block = """        <!-- Logo & Brand Identity (Aligned 1:1 with KP Auction Realty Royal Navy & Gold Logo) -->
        <div onclick="if(currentDetailProp) closePropertyDetail();" class="flex items-center gap-2 sm:gap-3.5 min-w-0 cursor-pointer group">
          <div class="h-10 sm:h-14 w-12 sm:w-16 flex-shrink-0 rounded-xl bg-white dark:bg-slate-900 px-1 py-0.5 flex items-center justify-center shadow-md border border-[#C59235]/50 ring-1 ring-[#0A1628]/10 overflow-hidden">
            <img src="/kp_logo.png" alt="KP Auction Realty" class="h-full w-full object-contain transform group-hover:scale-105 transition-transform duration-200" />
          </div>
          <div class="min-w-0">
            <div class="flex items-center gap-1.5 sm:gap-2.5">
              <span class="font-black text-xs sm:text-xl tracking-tight whitespace-nowrap">
                <span class="kp-gold-gradient-text font-black">KP</span>
                <span class="text-[#0A1628] dark:text-white font-extrabold">AUCTION REALTY</span>
              </span>
              <span class="hidden sm:inline-flex text-[9px] sm:text-[11px] font-bold px-2 sm:px-2.5 py-0.5 bg-[#0A1628] text-[#F5EBD6] border border-[#C59235]/60 rounded-full font-mono items-center gap-1.5 shadow-xs whitespace-nowrap">
                <span class="w-1.5 h-1.5 sm:w-2 sm:h-2 bg-[#D4AF37] rounded-full animate-pulse"></span>
                <span id="navLiveBadgeText">10 Verified Live</span>
              </span>
            </div>
            <p class="text-[8px] sm:text-[11px] text-[#8A6017] dark:text-[#D4AF37] font-bold uppercase tracking-[0.14em] truncate">Smart Bids. Better Investments.</p>
          </div>
        </div>"""

html = html.replace(old_logo_block, new_logo_block, 1)

# 4. Upgrade Primary Brand Buttons ("All Properties", "AI Advisor", "View Property Details", "Place Bid on Official Bank Portal", "Bid on Portal", Floating AI Button) to use the signature KP Royal Navy & Imperial Gold theme (.kp-navy-gold-btn)
html = html.replace(
    'onclick="toggleAiChat()" class="px-2 sm:px-3.5 py-1.5 sm:py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-600 hover:from-emerald-500 hover:to-teal-500 text-white',
    'onclick="toggleAiChat()" class="px-2.5 sm:px-3.5 py-1.5 sm:py-2.5 rounded-xl kp-navy-gold-btn'
)
html = html.replace(
    'id="aiChatToggleBtn" onclick="toggleAiChat()" class="fixed bottom-6 right-4 sm:right-6 z-40 w-12 h-12 rounded-full sm:w-auto sm:h-auto sm:rounded-2xl p-0 sm:px-5 sm:py-3.5 bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-600 hover:from-emerald-500 hover:to-teal-500 text-white',
    'id="aiChatToggleBtn" onclick="toggleAiChat()" class="fixed bottom-6 right-4 sm:right-6 z-40 w-12 h-12 rounded-full sm:w-auto sm:h-auto sm:rounded-2xl p-0 sm:px-5 sm:py-3.5 kp-navy-gold-btn'
)
html = html.replace(
    'onclick="openPropertyDetail(\'${p.auctionId}\')" class="w-full sm:flex-1 py-2.5 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition shadow-sm cursor-pointer min-h-[44px]"',
    'onclick="openPropertyDetail(\'${p.auctionId}\')" class="w-full sm:flex-1 py-2.5 px-3 kp-navy-gold-btn font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition cursor-pointer min-h-[44px]"'
)
html = html.replace(
    'id="pdpSidebarBidBtn" href="#" target="_blank" class="w-full py-3 px-4 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition shadow-md shadow-emerald-600/20 cursor-pointer"',
    'id="pdpSidebarBidBtn" href="#" target="_blank" class="w-full py-3 px-4 kp-navy-gold-btn font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition cursor-pointer"'
)
html = html.replace(
    'id="pdpMobileBidBtn" href="#" target="_blank" class="py-2.5 px-3.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center gap-1 shadow-sm transition whitespace-nowrap"',
    'id="pdpMobileBidBtn" href="#" target="_blank" class="py-2.5 px-3.5 kp-navy-gold-btn font-bold rounded-xl text-xs flex items-center gap-1 transition whitespace-nowrap"'
)
html = html.replace(
    'onclick="setFilter(\'all\')" data-filter="all" class="filter-chip px-3 sm:px-4 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer flex-shrink-0"',
    'onclick="setFilter(\'all\')" data-filter="all" class="filter-chip px-3 sm:px-4 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex-shrink-0"'
)
html = html.replace(
    "btn.className = 'filter-chip px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer flex items-center gap-1.5';",
    "btn.className = 'filter-chip px-3.5 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0';"
)

# Update GIS Map Pin & Circle colors to KP Royal Navy (#0A1628) & Imperial Gold (#C59235)
html = html.replace("color: '#10B981',\n        fillColor: '#10B981',", "color: '#C59235',\n        fillColor: '#0A1628',")
html = html.replace("background: #059669; color: white; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 14px rgba(5,150,105,0.5); border: 2.5px solid white;", "background: #0A1628; color: #D4AF37; width: 36px; height: 36px; border-radius: 50%; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 14px rgba(10,22,40,0.55); border: 2px solid #D4AF37;")

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(html)

print("Successfully aligned entire UI color palette with KP Auction Realty Royal Navy & Imperial Gold logo!")
