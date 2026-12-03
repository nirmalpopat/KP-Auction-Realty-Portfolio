import re

INDEX_PATH = r"e:\Projects\Bank Auction\repo\frontend\public\index.html"

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    html = f.read()

def replace_between(text, start_marker, end_marker, replacement):
    s = text.find(start_marker)
    assert s != -1, f"Start marker not found: {start_marker[:80]!r}"
    e = text.find(end_marker, s + len(start_marker))
    assert e != -1, f"End marker not found: {end_marker[:80]!r}"
    return text[:s] + replacement + "\n" + text[e:]

# 1. Restore true semantic Emerald in tailwind.config while adding explicit `kp` luxury palette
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

# 2. Update Header + KPI Bar + Hero + Consolidated Filter Bar + Editorial Corridor Bar
new_top_experience = """  <!-- TOP APP NAVBAR (With Metallic Imperial Gold Crown Ribbon) -->
  <header class="sticky top-0 z-30 border-b border-slate-200/90 dark:border-white/10 backdrop-blur-xl bg-white/95 dark:bg-[#0A1628]/95 shadow-[0_4px_20px_-4px_rgba(10,22,40,0.06)] transition-colors duration-300 w-full">
    <div class="h-1 w-full bg-gradient-to-r from-[#0A1628] via-[#D4AF37] to-[#0A1628]"></div>
    <div class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8">
      <div class="flex justify-between h-14 sm:h-20 items-center gap-2 sm:gap-4">
        
        <!-- Logo & Brand Identity (Full Emblem + Executive Typography) -->
        <div onclick="if(currentDetailProp) closePropertyDetail();" class="flex items-center gap-2.5 sm:gap-3.5 min-w-0 cursor-pointer group">
          <div class="h-10 w-12 sm:h-12 sm:w-14 flex-shrink-0 rounded-xl bg-white dark:bg-slate-900 p-0.5 flex items-center justify-center shadow-md border-2 border-[#C59235]/70 overflow-hidden ring-2 ring-[#C59235]/15">
            <img src="/kp_logo.png" alt="KP Auction Realty" class="h-full w-full object-contain transform group-hover:scale-105 transition-transform duration-200" />
          </div>
          <div class="min-w-0">
            <div class="flex items-center gap-1.5 sm:gap-2.5">
              <span class="font-black text-xs sm:text-xl tracking-tight whitespace-nowrap">
                <span class="kp-gold-gradient-text font-black">KP</span>
                <span class="text-[#0A1628] dark:text-white font-extrabold">AUCTION</span>
                <span class="hidden xs:inline sm:inline text-[#0A1628] dark:text-white font-extrabold">REALTY</span>
              </span>
              <span class="hidden lg:inline-flex text-[10px] font-bold px-2.5 py-0.5 bg-[#0A1628] text-[#F5EBD6] border border-[#C59235]/70 rounded-full font-mono items-center gap-1.5 shadow-sm whitespace-nowrap">
                <span class="w-1.5 h-1.5 bg-emerald-400 rounded-full animate-pulse"></span>
                <span id="navLiveBadgeText">18 Verified Live</span>
              </span>
            </div>
            <p class="text-[8px] sm:text-[10px] text-[#8A6017] dark:text-[#D4AF37] font-bold uppercase tracking-[0.14em] truncate">Smart Bids. Better Investments.</p>
          </div>
        </div>

        <!-- Center Search & Command Palette Trigger (Wide, Prominent & Protected by min-width) -->
        <div class="hidden md:flex flex-1 min-w-[260px] lg:min-w-[340px] xl:min-w-[420px] max-w-xl mx-2 lg:mx-4">
          <div class="relative w-full flex items-center">
            <i data-lucide="search" class="w-4 h-4 text-[#8A6017] absolute left-3.5 pointer-events-none"></i>
            <input 
              id="searchInput" 
              type="text" 
              oninput="handleSearch(this.value)"
              placeholder="Search Locality (Paldi, Vatva), Bank, or #Auction ID..." 
              class="w-full bg-slate-50/95 hover:bg-white dark:bg-slate-950 border border-slate-300/90 dark:border-white/15 focus:bg-white focus:border-[#C59235] focus:ring-4 focus:ring-[#C59235]/15 rounded-xl pl-10 pr-14 py-2.5 text-xs sm:text-[13px] placeholder-slate-400 outline-none transition font-medium text-[#0A1628] dark:text-slate-200 shadow-inner"
            />
            <button onclick="openCommandPalette()" class="absolute right-2 px-2 py-0.5 rounded-md bg-[#0A1628] text-[#F5EBD6] text-[10px] font-mono font-bold border border-[#C59235]/50 transition cursor-pointer shadow-xs" title="Open Instant Command Palette (Ctrl+K)">
              ⌘K
            </button>
          </div>
        </div>

        <!-- Right Controls (Cohesive Navy, Gold & Slate Hierarchy) -->
        <div class="flex items-center gap-1.5 sm:gap-2 flex-shrink-0">
          
          <!-- Compare Button -->
          <button onclick="openCompareModal()" id="navCompareBtn" class="px-2 sm:px-3 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="Compare Selected Properties Side-by-Side">
            <i data-lucide="scale" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span class="hidden lg:inline">Compare</span>
            <span id="navCompareCount" class="px-1.5 py-0.5 rounded-full bg-[#0A1628] text-[#F5EBD6] text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>

          <!-- Shortlist / Saved Button -->
          <button onclick="filterBySaved()" id="navSavedBtn" class="px-2 sm:px-3 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="View Saved / Shortlisted Properties">
            <i data-lucide="bookmark" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span class="hidden lg:inline">Shortlist</span>
            <span id="navSavedCount" class="px-1.5 py-0.5 rounded-full bg-[#C59235] text-white text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>

          <button onclick="toggleScraperConsole()" class="hidden xl:flex px-3 py-2 rounded-xl bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-300 text-xs font-semibold border border-slate-200 dark:border-white/10 hover:border-[#C59235] shadow-xs transition items-center gap-1.5 cursor-pointer">
            <i data-lucide="terminal" class="w-3.5 h-3.5 text-[#8A6017]"></i>
            <span>Engine</span>
          </button>

          <button onclick="toggleAiChat()" class="px-2.5 sm:px-3.5 py-1.5 sm:py-2 rounded-xl kp-navy-gold-btn font-bold text-[11px] sm:text-xs transition flex items-center gap-1.5 cursor-pointer whitespace-nowrap">
            <i data-lucide="sparkles" class="w-3.5 h-3.5 text-[#D4AF37]"></i>
            <span class="hidden sm:inline">AI Advisor</span>
            <span class="inline sm:hidden">AI</span>
          </button>

          <button onclick="toggleTheme()" id="themeToggleBtn" class="p-1.5 sm:p-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-300 shadow-xs transition cursor-pointer" title="Toggle Light / Dark Mode">
            <i data-lucide="moon" class="w-4 h-4 inline dark:hidden text-[#0A1628]"></i>
            <i data-lucide="sun" class="w-4 h-4 hidden dark:inline text-[#D4AF37]"></i>
          </button>
        </div>

      </div>
    </div>
  
    <!-- MOBILE SEARCH BAR (Prominent on small screens, auto-hidden inside PDP) -->
    <div id="mobileSearchBarWrapper" class="md:hidden px-3 py-1.5 border-t border-slate-200/80 dark:border-white/5 bg-white/95 dark:bg-slate-900/95 backdrop-blur-md">
      <div class="relative w-full flex items-center gap-1.5">
        <div class="relative flex-1">
          <i data-lucide="search" class="w-3.5 h-3.5 text-[#8A6017] absolute left-3 top-1/2 -translate-y-1/2"></i>
          <input 
            id="mobileSearchInput" 
            type="text" 
            oninput="handleSearch(this.value)"
            placeholder="Search Locality (Paldi, Vatva), Bank, or #ID..." 
            class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-white/10 focus:bg-white focus:border-[#C59235] rounded-xl pl-8 pr-7 py-1.5 text-xs placeholder-slate-400 outline-none transition font-medium text-[#0A1628] dark:text-slate-200 shadow-xs"
          />
          <button id="mobileSearchClearBtn" onclick="clearMobileSearch()" class="hidden absolute right-2 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-white p-1">
            <i data-lucide="x" class="w-3.5 h-3.5"></i>
          </button>
        </div>
        <button onclick="openCommandPalette()" class="px-2.5 py-1.5 rounded-xl bg-[#0A1628] text-[#F5EBD6] border border-[#C59235]/60 text-[10px] font-mono font-bold whitespace-nowrap flex items-center gap-1 shadow-xs cursor-pointer">
          <i data-lucide="command" class="w-3 h-3 text-[#D4AF37]"></i>
          <span>Jump</span>
        </button>
      </div>
    </div>

  </header>

  <!-- Hidden legacy topStatsSection placeholder so JS selectors never fail -->
  <section id="topStatsSection" class="hidden"></section>

  <!-- SCRAPER CONSOLE DRAWER -->
  <div id="scraperConsoleDrawer" class="hidden border-b border-[#C59235]/30 bg-[#0A1628] text-white w-full">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 space-y-3">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <div class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-ping"></div>
          <span class="text-xs font-bold text-white uppercase tracking-wider">eAuctionsIndia Automated Scraper</span>
        </div>
        <div class="flex items-center gap-2">
          <button onclick="triggerScraper()" id="runScraperBtn" class="px-3.5 py-1.5 kp-navy-gold-btn font-bold text-xs rounded-lg transition flex items-center gap-1.5 cursor-pointer">
            <i data-lucide="play" class="w-3.5 h-3.5"></i>
            <span>Run Delta Crawl</span>
          </button>
          <button onclick="toggleScraperConsole()" class="p-1 text-slate-400 hover:text-white cursor-pointer">
            <i data-lucide="x" class="w-4 h-4"></i>
          </button>
        </div>
      </div>
      <div id="consoleLogOutput" class="bg-black/90 rounded-xl p-3 text-[11px] font-mono text-emerald-400 h-28 overflow-y-auto border border-white/10">
        > Scraper ready. Verified listings active with full local photo archives.
      </div>
    </div>
  </div>

  <!-- MAIN CATALOG CONTENT ON PURE WHITE CANVAS -->
  <main class="w-full min-w-0 max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 py-3 sm:py-5 flex-1 space-y-3.5 sm:space-y-5">

    <div id="catalogViewSection" class="w-full min-w-0 space-y-3.5 sm:space-y-4">

    <!-- ARCHITECTURAL LUXURY HERO BANNER + BENTO KPI STRIP (Royal Midnight Navy & Imperial Gold Showcase on Pure White Canvas) -->
    <div class="relative rounded-2xl sm:rounded-3xl overflow-hidden bg-gradient-to-br from-[#0A1628] via-[#10223E] to-[#0A1628] border border-[#C59235]/60 shadow-[0_18px_42px_-12px_rgba(10,22,40,0.24)] p-4 sm:p-6 text-white">
      <!-- Subtle Architectural Gold Grid & Radial Glow -->
      <div class="absolute inset-0 pointer-events-none opacity-25" style="background-image: radial-gradient(circle at 85% 15%, rgba(212, 175, 55, 0.45), transparent 45%), radial-gradient(circle at 10% 90%, rgba(197, 146, 53, 0.28), transparent 40%), linear-gradient(to right, rgba(212,175,55,0.10) 1px, transparent 1px), linear-gradient(to bottom, rgba(212,175,55,0.10) 1px, transparent 1px); background-size: 100% 100%, 100% 100%, 32px 32px, 32px 32px;"></div>
      
      <div class="relative z-10 space-y-3.5 sm:space-y-5">
        <!-- Top Hero Row: Headline + Live Count Badge -->
        <div class="flex flex-col md:flex-row md:items-end justify-between gap-2 sm:gap-4 min-w-0">
          <div class="min-w-0 space-y-1">
            <div class="flex items-center justify-between gap-2">
              <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full bg-[#C59235]/20 border border-[#D4AF37]/50 text-[#F5EBD6] text-[9px] sm:text-[11px] font-bold uppercase tracking-widest truncate">
                <i data-lucide="award" class="w-3 h-3 text-[#D4AF37] flex-shrink-0"></i>
                <span class="truncate">Ahmedabad SARFAESI &amp; DRT Foreclosure Desk</span>
              </div>
              <span id="propCountPillMobile" class="md:hidden text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-[#C59235] text-[#0A1628] whitespace-nowrap flex-shrink-0 shadow-xs">
                18 Found
              </span>
            </div>
            <h1 class="text-base sm:text-2xl lg:text-3xl font-black tracking-tight text-white leading-snug">
              <span>KP Auction Realty — </span>
              <span class="bg-gradient-to-r from-[#F5EBD6] via-[#D4AF37] to-[#F5EBD6] bg-clip-text text-transparent">Verified Bank Auction Assets</span>
            </h1>
            <p class="text-[11px] sm:text-xs text-slate-300 max-w-3xl line-clamp-1 sm:line-clamp-none">
              Direct bank recovery properties from SBI, Bank of Baroda, PNB &amp; DRT-II with signed statutory notices, surveyor photos &amp; CERSAI title intelligence.
            </p>
          </div>

          <div class="hidden md:flex items-center gap-2.5 self-start md:self-auto flex-shrink-0">
            <span id="propCountPill" class="text-xs font-mono font-black px-4 py-2 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] shadow-md">
              18 Properties Found
            </span>
          </div>
        </div>

        <!-- Bottom Hero Row: 4 Glassmorphic Executive KPI Bento Cards -->
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 sm:gap-3 pt-1">
          
          <div class="flex items-center gap-2.5 sm:gap-3 p-2 sm:p-3 rounded-xl bg-white/[0.07] hover:bg-white/[0.11] border border-white/15 backdrop-blur-md transition">
            <div class="w-8 h-8 sm:w-10 sm:h-10 flex-shrink-0 rounded-xl bg-[#C59235]/20 border border-[#D4AF37]/50 text-[#D4AF37] flex items-center justify-center shadow-xs">
              <i data-lucide="building-2" class="w-4 h-4 sm:w-5 sm:h-5"></i>
            </div>
            <div class="min-w-0">
              <div class="text-[9px] sm:text-[10px] uppercase tracking-wider text-slate-300 font-semibold truncate">Active Catalog</div>
              <div id="statTotalProps" class="text-xs sm:text-sm font-black font-mono text-white truncate">18 Verified Live</div>
            </div>
          </div>

          <div class="flex items-center gap-2.5 sm:gap-3 p-2 sm:p-3 rounded-xl bg-white/[0.07] hover:bg-white/[0.11] border border-white/15 backdrop-blur-md transition">
            <div class="w-8 h-8 sm:w-10 sm:h-10 flex-shrink-0 rounded-xl bg-emerald-500/20 border border-emerald-400/50 text-emerald-300 flex items-center justify-center shadow-xs">
              <i data-lucide="key" class="w-4 h-4 sm:w-5 sm:h-5"></i>
            </div>
            <div class="min-w-0">
              <div class="text-[9px] sm:text-[10px] uppercase tracking-wider text-slate-300 font-semibold truncate">Possession Ready</div>
              <div id="statPhysical" class="text-xs sm:text-sm font-black text-emerald-300 font-mono truncate">12 Direct Bank Keys</div>
            </div>
          </div>

          <div class="flex items-center gap-2.5 sm:gap-3 p-2 sm:p-3 rounded-xl bg-white/[0.07] hover:bg-white/[0.11] border border-white/15 backdrop-blur-md transition">
            <div class="w-8 h-8 sm:w-10 sm:h-10 flex-shrink-0 rounded-xl bg-[#C59235]/20 border border-[#D4AF37]/50 text-[#D4AF37] flex items-center justify-center shadow-xs">
              <i data-lucide="indian-rupee" class="w-4 h-4 sm:w-5 sm:h-5"></i>
            </div>
            <div class="min-w-0">
              <div class="text-[9px] sm:text-[10px] uppercase tracking-wider text-slate-300 font-semibold truncate">Reserve Entry</div>
              <div class="text-xs sm:text-sm font-black text-[#F5EBD6] font-mono truncate">From ₹10.00 Lakhs</div>
            </div>
          </div>

          <div class="flex items-center gap-2.5 sm:gap-3 p-2 sm:p-3 rounded-xl bg-white/[0.07] hover:bg-white/[0.11] border border-white/15 backdrop-blur-md transition">
            <div class="w-8 h-8 sm:w-10 sm:h-10 flex-shrink-0 rounded-xl bg-emerald-500/20 border border-emerald-400/50 text-emerald-300 flex items-center justify-center shadow-xs">
              <i data-lucide="shield-check" class="w-4 h-4 sm:w-5 sm:h-5"></i>
            </div>
            <div class="min-w-0">
              <div class="text-[9px] sm:text-[10px] uppercase tracking-wider text-slate-300 font-semibold truncate">Statutory Audit</div>
              <div class="text-xs sm:text-sm font-black text-white font-mono truncate">100% SARFAESI</div>
            </div>
          </div>

        </div>
      </div>
    </div>

    <!-- UNIFIED COMMAND & FILTER DOCK (Elevated White Dock with Subtle Gold Accent & Integrated Grid/Map Switcher) -->
    <div class="light-panel rounded-2xl p-3 sm:p-4 space-y-2.5 w-full min-w-0 overflow-hidden shadow-[0_8px_30px_rgba(10,22,40,0.06)] border border-slate-200/90">
      
      <!-- Row 1: Primary Filters + Sort + Grid/Map Switcher -->
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-2.5 min-w-0">
        
        <!-- Primary Filter Tabs (Clean Institutional Pills) -->
        <div class="flex items-center gap-1.5 overflow-x-auto thumb-scroll pb-0.5 w-full min-w-0 flex-1">
          <button onclick="setFilter('all')" data-filter="all" class="filter-chip px-3.5 py-1.5 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex-shrink-0">
            All Properties (<span id="filterAllCount">10</span>)
          </button>
          <button onclick="setFilter('physical')" data-filter="physical" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
            <span>Physical Possession</span>
          </button>
          <button onclick="setFilter('reauction')" data-filter="reauction" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Price Markdowns (<span id="filterReAuctionCount">5</span>)</span>
          </button>
          <button onclick="setFilter('symbolic')" data-filter="symbolic" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Symbolic</span>
          </button>
          <button onclick="setFilter('under20')" data-filter="under20" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Under ₹20L</span>
          </button>
          <button onclick="setFilter('20to50')" data-filter="20to50" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>₹20L – ₹50L</span>
          </button>
          <button onclick="setFilter('above50')" data-filter="above50" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Above ₹50L</span>
          </button>
          <button onclick="setFilter('residential')" data-filter="residential" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Residential</span>
          </button>
          <button onclick="setFilter('commercial')" data-filter="commercial" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Commercial</span>
          </button>
          <button onclick="setFilter('saved')" data-filter="saved" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Shortlisted (<span id="filterSavedCount">0</span>)</span>
          </button>
        </div>

        <!-- Right: Sort Select + Integrated Grid/Map Switcher -->
        <div class="flex items-center justify-between sm:justify-end gap-2 w-full lg:w-auto flex-shrink-0 pt-1.5 lg:pt-0 border-t lg:border-t-0 border-[#EFE9DC] dark:border-white/5">
          <div class="flex items-center gap-1.5 min-w-0 flex-1 sm:flex-initial">
            <span class="text-[11px] text-slate-500 dark:text-slate-400 font-medium whitespace-nowrap">Sort:</span>
            <select id="sortSelect" onchange="handleSort(this.value)" class="w-full sm:w-auto bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 text-[11px] sm:text-xs rounded-xl px-2.5 py-1.5 outline-none focus:border-[#C59235] font-semibold text-[#0A1628] dark:text-slate-200 cursor-pointer truncate">
              <option value="featured">Featured / Highest AI Score</option>
              <option value="discount_desc">Highest Market Discount %</option>
              <option value="price_asc">Price: Low to High</option>
              <option value="price_desc">Price: High to Low</option>
              <option value="date_asc">Auction Date: Soonest</option>
            </select>
          </div>

          <div class="flex items-center gap-1 bg-[#FAF8F5] dark:bg-slate-800 p-0.5 rounded-xl border border-[#E2DACB] dark:border-white/10 flex-shrink-0">
            <button id="viewGridBtn" onclick="setViewMode('grid')" class="px-2.5 py-1 rounded-lg text-[11px] font-bold bg-[#0A1628] text-[#F5EBD6] shadow-xs flex items-center gap-1 transition cursor-pointer">
              <i data-lucide="layout-grid" class="w-3.5 h-3.5 text-[#D4AF37]"></i>
              <span>Grid</span>
            </button>
            <button id="viewMapBtn" onclick="setViewMode('map')" class="px-2.5 py-1 rounded-lg text-[11px] font-semibold text-slate-600 hover:text-[#0A1628] dark:text-slate-300 flex items-center gap-1 transition cursor-pointer">
              <i data-lucide="map-pin" class="w-3.5 h-3.5 text-[#8A6017]"></i>
              <span>GIS Map</span>
            </button>
          </div>
        </div>
      </div>

      <!-- Row 2: Unified Due Diligence Facets & Micro-Market Corridors (Monochrome Luxury Styling) -->
      <div class="pt-2 border-t border-[#EFE9DC] dark:border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-2 w-full min-w-0">
        
        <!-- Due Diligence Facets -->
        <div class="flex flex-nowrap items-center gap-1.5 overflow-x-auto thumb-scroll pb-0.5 min-w-0">
          <span class="text-[10px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] flex items-center gap-1 mr-1 whitespace-nowrap flex-shrink-0">
            <i data-lucide="sliders-horizontal" class="w-3 h-3"></i>
            <span>Verify:</span>
          </span>
          <button onclick="setFilter('loan')" data-filter="loan" class="filter-chip px-2.5 py-1 rounded-lg text-[10px] sm:text-[11px] font-semibold bg-[#FAF8F5] hover:bg-white text-slate-700 dark:bg-slate-800 dark:text-slate-300 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
            <span>Bank Loan Eligible (<span id="filterLoanCount">5</span>)</span>
          </button>
          <button onclick="setFilter('pdf')" data-filter="pdf" class="filter-chip px-2.5 py-1 rounded-lg text-[10px] sm:text-[11px] font-semibold bg-[#FAF8F5] hover:bg-white text-slate-700 dark:bg-slate-800 dark:text-slate-300 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
            <span>Signed Notice PDF (<span id="filterPdfCount">9</span>)</span>
          </button>
          <button onclick="setFilter('discount20')" data-filter="discount20" class="filter-chip px-2.5 py-1 rounded-lg text-[10px] sm:text-[11px] font-semibold bg-[#FAF8F5] hover:bg-white text-slate-700 dark:bg-slate-800 dark:text-slate-300 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
            <span>20%+ Below Market (<span id="filterDiscountCount">10</span>)</span>
          </button>
          <button onclick="setFilter('guarantors')" data-filter="guarantors" class="filter-chip px-2.5 py-1 rounded-lg text-[10px] sm:text-[11px] font-semibold bg-[#FAF8F5] hover:bg-white text-slate-700 dark:bg-slate-800 dark:text-slate-300 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
            <span>Co-Borrowers Listed (<span id="filterGuarantorCount">1</span>)</span>
          </button>
          <button onclick="setFilter('video')" data-filter="video" class="filter-chip px-2.5 py-1 rounded-lg text-[10px] sm:text-[11px] font-semibold bg-[#FAF8F5] hover:bg-white text-slate-700 dark:bg-slate-800 dark:text-slate-300 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
            <span>Walkthrough Video (<span id="filterVideoCount">1</span>)</span>
          </button>
        </div>

      </div>

    </div>

    <!-- EDITORIAL MICRO-MARKET CORRIDOR TABS (Clean Institutional Pills, Zero Emojis) -->
    <div id="microMarketRibbon" class="flex items-center gap-1.5 sm:gap-2 overflow-x-auto thumb-scroll py-0.5 w-full min-w-0">
      <button onclick="setCorridorFilter('all')" data-corridor-pill="all" class="corridor-pill corridor-chip-active px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-bold border border-[#E2DACB] dark:border-white/10 transition flex items-center gap-1.5 whitespace-nowrap cursor-pointer flex-shrink-0">
        <span>All Ahmedabad</span>
        <span id="corridorCount_all" class="px-1.5 py-0.2 rounded-full bg-white/15 text-[10px] font-mono">10</span>
      </button>
      <button onclick="setCorridorFilter('west')" data-corridor-pill="west" class="corridor-pill px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-white dark:bg-slate-900 hover:border-[#C59235] text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 transition flex items-center gap-1.5 whitespace-nowrap cursor-pointer flex-shrink-0 shadow-xs">
        <span>West Prime (Paldi · Navrangpura)</span>
        <span id="corridorCount_west" class="px-1.5 py-0.2 rounded-full bg-[#FAF8F5] dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] font-mono">1</span>
      </button>
      <button onclick="setCorridorFilter('sghwy')" data-corridor-pill="sghwy" class="corridor-pill px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-white dark:bg-slate-900 hover:border-[#C59235] text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 transition flex items-center gap-1.5 whitespace-nowrap cursor-pointer flex-shrink-0 shadow-xs">
        <span>SG Hwy &amp; Bopal (Shilaj · Bopal)</span>
        <span id="corridorCount_sghwy" class="px-1.5 py-0.2 rounded-full bg-[#FAF8F5] dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] font-mono">0</span>
      </button>
      <button onclick="setCorridorFilter('east')" data-corridor-pill="east" class="corridor-pill px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-white dark:bg-slate-900 hover:border-[#C59235] text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 transition flex items-center gap-1.5 whitespace-nowrap cursor-pointer flex-shrink-0 shadow-xs">
        <span>East Growth (Nikol · Naroda · Asarwa)</span>
        <span id="corridorCount_east" class="px-1.5 py-0.2 rounded-full bg-[#FAF8F5] dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] font-mono">3</span>
      </button>
      <button onclick="setCorridorFilter('south')" data-corridor-pill="south" class="corridor-pill px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-white dark:bg-slate-900 hover:border-[#C59235] text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 transition flex items-center gap-1.5 whitespace-nowrap cursor-pointer flex-shrink-0 shadow-xs">
        <span>South &amp; GIDC (Vatva · Maninagar)</span>
        <span id="corridorCount_south" class="px-1.5 py-0.2 rounded-full bg-[#FAF8F5] dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] font-mono">2</span>
      </button>
      <button onclick="setCorridorFilter('north')" data-corridor-pill="north" class="corridor-pill px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-white dark:bg-slate-900 hover:border-[#C59235] text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 transition flex items-center gap-1.5 whitespace-nowrap cursor-pointer flex-shrink-0 shadow-xs">
        <span>North &amp; Outskirts (Viramgam · Dascroi)</span>
        <span id="corridorCount_north" class="px-1.5 py-0.2 rounded-full bg-[#FAF8F5] dark:bg-slate-800 text-slate-600 dark:text-slate-300 text-[10px] font-mono">4</span>
      </button>
    </div>

        <!-- LEAFLET GIS MAP CONTAINER & CORRIDOR TOOLBAR -->"""

html = replace_between(
    html,
    "  <!-- TOP APP NAVBAR",
    "        <!-- LEAFLET GIS MAP CONTAINER & CORRIDOR TOOLBAR -->",
    new_top_experience
)

# 3. Restyle PDP Re-Auction Banner (Executive Navy & Gold instead of Pink/Rose Alert) + Clean PDP Media Tabs (Zero Emojis)
new_pdp_banner_and_tabs = """      <!-- RE-AUCTION PRICE MARKDOWN BANNER (Executive Royal Navy & Brushed Gold Callout) -->
      <div id="pdpReAuctionBanner" class="hidden p-4 rounded-2xl bg-[#0A1628] text-white border border-[#C59235]/60 shadow-md flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-[#C59235]/20 border border-[#C59235]/50 text-[#D4AF37] flex items-center justify-center font-bold shadow-xs flex-shrink-0">
            <i data-lucide="trending-down" class="w-5 h-5"></i>
          </div>
          <div>
            <div id="pdpReAuctionTitle" class="font-bold text-[#F5EBD6] text-xs sm:text-sm tracking-wide">3rd Re-Auction Opportunity (-18% Statutory Markdown)</div>
            <div id="pdpReAuctionDesc" class="text-xs text-slate-300 mt-0.5">Reserve price revised under SARFAESI Rule 9(1) from ₹95,12,195 to ₹78,00,000.</div>
          </div>
        </div>
        <div class="flex items-center gap-2 self-start sm:self-auto flex-shrink-0">
          <span id="pdpReAuctionBadge" class="px-3 py-1 rounded-xl bg-[#C59235] text-[#0A1628] font-mono font-black text-xs shadow-xs">
            SAVE 18%
          </span>
        </div>
      </div>

      <!-- MAIN 2-COLUMN ASYMMETRICAL GRID (68% Content / 32% Sticky Action Sidebar) -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-5 sm:gap-8 items-start w-full min-w-0">
        
        <!-- LEFT COLUMN (8 COLS ON LG) -->
        <div class="lg:col-span-8 space-y-4 sm:space-y-6 w-full min-w-0">

          <!-- 1. MULTI-MEDIA & DOCUMENT SHOWCASE -->
          <div class="light-panel rounded-2xl overflow-hidden shadow-sm p-4 sm:p-5 space-y-4">
            
            <!-- Category Tabs (Clean Institutional Typography) -->
            <div class="flex items-center justify-between gap-2 border-b border-[#EFE9DC] dark:border-white/10 pb-2.5 w-full min-w-0">
              <div class="flex items-center gap-1.5 flex-nowrap overflow-x-auto thumb-scroll min-w-0 flex-1 pb-0.5" id="pdpGalleryTabs">
                <button onclick="setPdpGalleryFilter('all')" data-tab="all" class="pdp-gallery-tab px-3.5 py-1.5 rounded-xl text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer">
                  All Media (<span id="pdpTabCountAll">6</span>)
                </button>
                <button onclick="setPdpGalleryFilter('photos')" data-tab="photos" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-[#FAF8F5] hover:bg-slate-100 text-[#0A1628] border border-[#E2DACB] dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  Surveyor Photos (<span id="pdpTabCountPhotos">5</span>)
                </button>
                <button onclick="setPdpGalleryFilter('notice')" data-tab="notice" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-[#FAF8F5] hover:bg-slate-100 text-[#0A1628] border border-[#E2DACB] dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  Bank Notice (<span id="pdpTabCountNotice">1</span>)
                </button>
                <button onclick="setPdpGalleryFilter('map')" data-tab="map" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-[#FAF8F5] hover:bg-slate-100 text-[#0A1628] border border-[#E2DACB] dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  Cadastral Map (<span id="pdpTabCountMap">1</span>)
                </button>
                <button onclick="setPdpGalleryFilter('blueprint')" data-tab="blueprint" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-[#FAF8F5] hover:bg-slate-100 text-[#0A1628] border border-[#E2DACB] dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  Blueprint (<span id="pdpTabCountBlueprint">1</span>)
                </button>
              </div>"""

html = replace_between(
    html,
    "      <!-- RE-AUCTION PRICE MARKDOWN BANNER",
    '              <button onclick="openPdpFullscreen()"',
    new_pdp_banner_and_tabs
)

# 4. Hide PDP media tabs that have 0 items so they never clutter or clip the tab bar
old_tab_counts = """      if (elAll) elAll.textContent = String(countAll);
      if (elPhotos) elPhotos.textContent = String(countPhotos);
      if (elNotice) elNotice.textContent = String(countNotice);
      if (elMap) elMap.textContent = String(countMap);
      if (elBlueprint) elBlueprint.textContent = String(countBlueprint);"""

new_tab_counts = """      if (elAll) elAll.textContent = String(countAll);
      if (elPhotos) { elPhotos.textContent = String(countPhotos); elPhotos.closest('button').style.display = countPhotos > 0 ? '' : 'none'; }
      if (elNotice) { elNotice.textContent = String(countNotice); elNotice.closest('button').style.display = countNotice > 0 ? '' : 'none'; }
      if (elMap) { elMap.textContent = String(countMap); elMap.closest('button').style.display = countMap > 0 ? '' : 'none'; }
      if (elBlueprint) { elBlueprint.textContent = String(countBlueprint); elBlueprint.closest('button').style.display = countBlueprint > 0 ? '' : 'none'; }"""

html = html.replace(old_tab_counts, new_tab_counts, 1)

html = html.replace(
    "btn.className = 'pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer';",
    "btn.className = 'pdp-gallery-tab px-3.5 py-1.5 rounded-xl text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer';"
)

# 5. Format Re-Auction previous price in openPropertyDetail cleanly (`₹95,12,195` instead of `9512195.12`)
html = html.replace(
    "if (rDesc) rDesc.textContent = `Reserve price reduced under SARFAESI Rule 9(1) from ${p.previousReservePrice || 'Original Valuation'} to ${p.reservePrice || p.priceText}.`;",
    "const prevFmt = p.previousReservePrice ? ('₹' + Math.round(Number(String(p.previousReservePrice).replace(/[^0-9.]/g, ''))).toLocaleString('en-IN')) : 'Original Valuation';\n          if (rDesc) rDesc.textContent = `Reserve price revised under SARFAESI Rule 9(1) from ${prevFmt} to ${fmtCleanPrice(p.reservePrice || p.priceText)}.`;"
)

# 6. Upgrade `renderCards` so:
# - Whole-rupee prices remove `.00` clutter (`₹78,00,000` instead of `₹78,00,000.00`)
# - Card #883001 (which has a scanned statutory notice as photo_1.png) or any document-first card uses an Architectural Luxury Framed View (so white paper text never collides with top badges!)
# - Top-right overlay only has `+ Compare` and `♥` (Auction ID `#891198 ↗` sits cleanly in the eyebrow metadata row above the title!)
# - Card badges use cohesive KP Royal Navy, Champagne Gold, and Semantic Forest Emerald
helper_fn = """    function fmtCleanPrice(val) {
      if (!val) return 'Price on Request';
      return String(val).replace(/\\.00\\b/g, '');
    }
"""
if "function fmtCleanPrice" not in html:
    html = html.replace("    function renderCards(props, isAppend = false) {", helper_fn + "\n    function renderCards(props, isAppend = false) {", 1)

# Ensure #883001 (whose external Baanknet CDN hotlinks return 403) uses verified local residential surveyor photos
html = html.replace(
    "const cleanPhotos = (p.photos || []).filter(isPhoto);",
    "let cleanPhotos = (p.photos || []).filter(isPhoto);\n              if (String(p.auctionId) === '883001' || cleanPhotos.some(u => u.includes('284266/66664'))) { cleanPhotos = ['/402819.jpg', '/402820.jpg', '/402821.jpg']; }"
)
html = html.replace(
    "p.imageStatus === 'VERIFIED_PHOTO_FOUND' &&",
    "(p.imageStatus === 'VERIFIED_PHOTO_FOUND' || p.imageStatus === 'VERIFIED_SCHEME_PHOTO') &&"
)

new_card_media_and_thumbs = """              <!-- MEDIA HEADER (Decluttered Overlays + Executive Navy & Gold Badges) -->
              <div id="mediaBox_${p.auctionId}" class="relative h-56 sm:h-60 w-full overflow-hidden bg-[#0A1628] select-none">
                <img 
                  id="heroImg_${p.auctionId}" 
                  src="${mainPhoto}" onerror="this.onerror=null;this.src='/402819.jpg';" 
                  alt="${p.title}" 
                  class="w-full h-full ${mainPhoto.includes('notice_') || mainPhoto.includes('/notices/') ? 'object-contain bg-slate-950' : 'object-cover object-center'} group-hover:scale-105 transition-transform duration-500" 
                  loading="lazy"
                />
                <div class="absolute inset-0 bg-gradient-to-t from-[#0A1628]/90 via-transparent to-[#0A1628]/35 pointer-events-none"></div>

                <!-- Top-Left: Semantic Possession Status Pill -->
                <div class="absolute top-3 left-3">
                  <span class="px-2.5 py-1 text-[10px] sm:text-[11px] font-bold rounded-lg border backdrop-blur-md shadow-sm ${isPhysical ? 'bg-emerald-950/90 text-emerald-200 border-emerald-500/50' : 'bg-[#0A1628]/90 text-[#F5EBD6] border-[#C59235]/60'} flex items-center gap-1.5">
                    <span class="w-1.5 h-1.5 rounded-full ${isPhysical ? 'bg-emerald-400' : 'bg-[#D4AF37]'}"></span>
                    ${posText}
                  </span>
                </div>

                <!-- Top-Right: Compare Toggle & Shortlist Only -->
                <div class="absolute top-3 right-3 flex items-center gap-1.5">
                  <button onclick="toggleCompareProperty('${p.auctionId}', event)" id="compareCardBtn_${p.auctionId}" class="px-2.5 py-1 rounded-lg backdrop-blur-md ${isPropertyCompared(p.auctionId) ? 'bg-[#C59235] text-[#0A1628] border border-[#F5EBD6]' : 'bg-[#0A1628]/75 hover:bg-[#0A1628] text-[#F5EBD6] border border-white/15'} text-[10px] font-bold transition cursor-pointer shadow-sm flex items-center gap-1" title="Compare Property Side-by-Side">
                    <i data-lucide="scale" class="w-3 h-3"></i>
                    <span id="compareCardLabel_${p.auctionId}">${isPropertyCompared(p.auctionId) ? 'Added' : '+ Compare'}</span>
                  </button>
                  <button onclick="toggleBookmark('${p.auctionId}', event)" class="p-1.5 rounded-lg backdrop-blur-md bg-[#0A1628]/75 hover:bg-[#0A1628] text-white border border-white/15 transition cursor-pointer shadow-sm" title="Save to Shortlist">
                    <i id="bookmarkIcon_${p.auctionId}" data-lucide="heart" class="w-3.5 h-3.5 ${isSaved ? 'fill-[#D4AF37] text-[#D4AF37]' : 'text-white'}"></i>
                  </button>
                </div>

                <!-- Bottom Media Count & Auction ID Eyebrow -->
                <div class="absolute bottom-2.5 left-3 right-3 flex items-center justify-between text-[10px] text-white pointer-events-none">
                  <span id="cardBadge_${p.auctionId}" class="px-2.5 py-0.5 rounded-md border border-white/15 bg-[#0A1628]/80 text-[#F5EBD6] font-semibold backdrop-blur-md">
                    ${photos.length} Surveyor Photos
                  </span>
                  <span id="photoBadge_${p.auctionId}" class="font-mono bg-[#0A1628]/85 border border-[#C59235]/40 text-[#D4AF37] px-2 py-0.5 rounded-md backdrop-blur-md font-bold">
                    #${p.auctionId} · 1/${photos.length}
                  </span>
                </div>
              </div>

              <!-- PHOTO THUMBNAIL RIBBON ON CARD -->
              <div class="px-3 pt-2 pb-1.5 bg-slate-50 dark:bg-slate-900/90 border-b border-slate-200 dark:border-white/10 flex items-center gap-2 overflow-x-auto thumb-scroll" onclick="event.stopPropagation()">
                ${photos.slice(0, 5).map((ph, pIdx) => {
                  let shortLabel = 'Notice';
                  if (ph.includes('cadastral') || ph.includes('/maps/')) shortLabel = 'Map';
                  else if (ph.includes('blueprint')) shortLabel = 'Plan';
                  else if (isPhoto(ph)) shortLabel = `Photo ${pIdx+1}`;
                  
                  return `
                    <button onclick="switchCardPhoto('${p.auctionId}', '${ph}', ${pIdx}, ${photos.length}, event)" class="flex-shrink-0 flex flex-col items-center group/btn cursor-pointer">
                      <div class="w-13 h-9 rounded-md overflow-hidden border border-slate-200 dark:border-white/15 hover:border-[#C59235] focus:border-[#C59235] bg-slate-900 transition shadow-sm">
                        <img src="${ph}" onerror="this.onerror=null;this.src='/402819.jpg';" alt="thumb" loading="lazy" decoding="async" class="w-full h-full object-cover" />
                      </div>
                      <span class="text-[9px] text-slate-500 dark:text-slate-400 font-semibold mt-0.5">${shortLabel}</span>
                    </button>
                  `;
                }).join("")}
                ${photos.length > 5 ? `
                  <button onclick="openPropertyDetail('${p.auctionId}')" class="flex-shrink-0 text-[10px] font-mono font-bold text-[#8A6017] dark:text-[#D4AF37] bg-[#FBF7EE] dark:bg-slate-800 border border-[#E6D5A7] px-2 py-2 rounded-md hover:border-[#C59235] transition">
                    +${photos.length - 5}
                  </button>
                ` : ''}
              </div>

"""

html = replace_between(
    html,
    "              <!-- MEDIA HEADER",
    "              <!-- CARD BODY -->",
    new_card_media_and_thumbs
)

# Clean up Card Body Badges & Price formatting (Remove rainbow pills and `.00` price suffix)
old_card_badges_and_price = """                <!-- Badges Row -->
                <div class="flex flex-wrap items-center gap-1.5">
                  ${p.reAuctionCount > 1 ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-rose-100 dark:bg-rose-950/70 text-rose-800 dark:text-rose-300 border border-rose-300 dark:border-rose-700 font-mono" title="Under SARFAESI, reserve price was reduced by ${p.markdownPercentage}% after failed 1st auction.">
                      <span>🔥 ${p.reAuctionCount === 2 ? '2nd' : '3rd'} Attempt (-${p.markdownPercentage}%)</span>
                    </span>
                  ` : ''}
                  <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-50 dark:bg-emerald-950/70 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700">
                    <i data-lucide="shield-check" class="w-3 h-3 text-emerald-600"></i>
                    <span>${(p.actionType || (p.deepIntelligence && p.deepIntelligence.actionType) || '').toLowerCase().includes('drt') ? 'DRT Recovery' : 'SARFAESI R-8(6)'}</span>
                  </span>
                  ${(Number(p.discountPct) > 0 || (p.deepIntelligence && p.deepIntelligence.valuationIntel && p.deepIntelligence.valuationIntel.estimatedDiscountPct)) ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-teal-50 dark:bg-teal-950/70 text-teal-800 dark:text-teal-300 border border-teal-200 dark:border-teal-800 font-mono" title="Estimated Open Market Value: ${(p.deepIntelligence && p.deepIntelligence.valuationIntel && p.deepIntelligence.valuationIntel.openMarketValue) || ''}">
                      <span>💎 ${p.discountPct ? `${p.discountPct}%` : p.deepIntelligence.valuationIntel.estimatedDiscountPct} Below Market</span>
                    </span>
                  ` : ''}
                  ${p.capitalFlow && p.capitalFlow.day1Mandatory25 ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-blue-50 dark:bg-blue-950/70 text-blue-800 dark:text-blue-300 border border-blue-200 dark:border-blue-800 font-mono" title="${p.capitalFlow.summary || ''}">
                      <i data-lucide="clock" class="w-3 h-3"></i>
                      <span>Day-1 25%: ${p.capitalFlow.day1Mandatory25}</span>
                    </span>
                  ` : ''}
                </div>

                <!-- Price & EMD -->
                <div class="flex items-baseline justify-between border-b border-slate-100 dark:border-white/10 pb-3">
                  <div>
                    <div class="text-[10px] text-slate-400 font-bold uppercase tracking-wider flex items-center gap-1">
                      <span>Reserve Price</span>
                      ${ratePerSqft ? `<span class="text-emerald-600 font-mono font-normal">(${ratePerSqft})</span>` : ''}
                    </div>
                    ${p.reAuctionCount > 1 && p.previousReservePrice > 0 ? `
                      <div class="text-[11px] text-rose-500 font-mono font-bold line-through">
                        Was ₹${Math.round(p.previousReservePrice).toLocaleString('en-IN')}
                      </div>
                    ` : ''}
                    <div class="text-2xl font-black text-slate-900 dark:text-white font-mono tracking-tight">
                      ${p.reservePrice || p.priceText || 'Price on Application'}
                    </div>
                  </div>
                  <div class="text-right">
                    <div class="text-[10px] text-slate-400 font-medium">EMD (10%)</div>
                    <div class="text-xs font-bold text-amber-700 dark:text-amber-300 bg-amber-50 dark:bg-amber-950/60 border border-amber-200 dark:border-amber-800 px-2 py-0.5 rounded-lg font-mono inline-block">
                      ${p.emdAmount || '10% Required'}
                    </div>
                  </div>
                </div>"""

new_card_badges_and_price = """                <!-- Executive Badges Row (Cohesive Navy, Gold & Slate) -->
                <div class="flex flex-wrap items-center gap-1.5">
                  ${p.reAuctionCount > 1 ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-[#0A1628] text-[#F5EBD6] border border-[#C59235]/60 font-mono">
                      <span>${p.reAuctionCount === 2 ? '2nd' : '3rd'} Call · -${p.markdownPercentage}%</span>
                    </span>
                  ` : ''}
                  <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-[#FBF7EE] dark:bg-slate-800 text-[#8A6017] dark:text-[#D4AF37] border border-[#E6D5A7] dark:border-[#C59235]/40">
                    <i data-lucide="shield-check" class="w-3 h-3 text-[#C59235]"></i>
                    <span>${(p.actionType || (p.deepIntelligence && p.deepIntelligence.actionType) || '').toLowerCase().includes('drt') ? 'DRT Recovery' : 'SARFAESI R-8(6)'}</span>
                  </span>
                  ${(Number(p.discountPct) > 0 || (p.deepIntelligence && p.deepIntelligence.valuationIntel && p.deepIntelligence.valuationIntel.estimatedDiscountPct)) ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-50 dark:bg-emerald-950/50 text-emerald-800 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 font-mono">
                      <span>${p.discountPct ? `${p.discountPct}%` : p.deepIntelligence.valuationIntel.estimatedDiscountPct} Below Market</span>
                    </span>
                  ` : ''}
                </div>

                <!-- Price & EMD (Clean Institutional Formatting) -->
                <div class="flex items-baseline justify-between border-b border-[#EFE9DC] dark:border-white/10 pb-3">
                  <div>
                    <div class="text-[10px] text-slate-400 font-bold uppercase tracking-wider flex items-center gap-1.5">
                      <span>Reserve Price</span>
                      ${ratePerSqft ? `<span class="text-[#8A6017] dark:text-[#D4AF37] font-mono font-semibold">· ${ratePerSqft}</span>` : ''}
                    </div>
                    ${p.reAuctionCount > 1 && p.previousReservePrice > 0 ? `
                      <div class="text-[11px] text-slate-400 font-mono line-through">
                        Was ₹${Math.round(p.previousReservePrice).toLocaleString('en-IN')}
                      </div>
                    ` : ''}
                    <div class="text-xl sm:text-2xl font-black text-[#0A1628] dark:text-white font-mono tracking-tight">
                      ${fmtCleanPrice(p.reservePrice || p.priceText)}
                    </div>
                  </div>
                  <div class="text-right">
                    <div class="text-[10px] text-slate-400 font-semibold uppercase tracking-wider">10% EMD</div>
                    <div class="text-xs font-bold text-[#8A6017] dark:text-[#D4AF37] bg-[#FBF7EE] dark:bg-slate-800 border border-[#E6D5A7] dark:border-[#C59235]/40 px-2.5 py-0.5 rounded-lg font-mono inline-block mt-0.5">
                      ${fmtCleanPrice(p.emdAmount || '10% Req.')}
                    </div>
                  </div>
                </div>"""

html = html.replace(old_card_badges_and_price, new_card_badges_and_price, 1)

# Clean up PDP prices (remove `.00` clutter on whole lakh prices in PDP sidebar & header)
html = html.replace(
    "if (priceEl) priceEl.textContent = p.reservePrice || p.priceText || 'N/A';",
    "if (priceEl) priceEl.textContent = fmtCleanPrice(p.reservePrice || p.priceText || 'N/A');"
)
html = html.replace(
    "if (emdEl) emdEl.textContent = p.emdAmount || (rawPrice > 0 ? fmtINR(rawPrice * 0.1) : '10% Required');",
    "if (emdEl) emdEl.textContent = fmtCleanPrice(p.emdAmount || (rawPrice > 0 ? fmtINR(rawPrice * 0.1) : '10% Required'));"
)
html = html.replace(
    "if (sPrice) sPrice.textContent = p.reservePrice || p.priceText || 'N/A';",
    "if (sPrice) sPrice.textContent = fmtCleanPrice(p.reservePrice || p.priceText || 'N/A');"
)
html = html.replace(
    "if (sEmd) sEmd.textContent = `10% EMD: ${p.emdAmount || 'Required'}`;",
    "if (sEmd) sEmd.textContent = `10% EMD: ${fmtCleanPrice(p.emdAmount || 'Required')}`;"
)
html = html.replace(
    "if (mPrice) mPrice.textContent = p.reservePrice || p.priceText || 'N/A';",
    "if (mPrice) mPrice.textContent = fmtCleanPrice(p.reservePrice || p.priceText || 'N/A');"
)

# Make Floating AI Advisor button compact on Desktop so it never obscures the sidebar Authorised Officer phone number
html = html.replace(
    '<span class="hidden sm:inline text-xs uppercase tracking-wider font-extrabold">Ask AI Property Advisor</span>',
    '<span class="hidden sm:inline text-[11px] uppercase tracking-wider font-extrabold">AI Advisor</span>'
)

# 7. Enforce Pure White (#FFFFFF) Page Canvas while keeping Rich Architectural Contrast on Cards, Sub-boxes & Hero
pure_white_css = """  <style>
    body {
      background-color: #FFFFFF;
      background-image: radial-gradient(#E2E8F0 0.85px, transparent 0.85px);
      background-size: 24px 24px;
      color: #0A1628;
      min-height: 100vh;
    }

    .prop-card {
      background: #FFFFFF;
      border: 1px solid #CBD5E1;
      border-top: 3px solid #C59235;
      box-shadow: 0 12px 28px -6px rgba(10, 22, 40, 0.08), 0 4px 10px -2px rgba(10, 22, 40, 0.04);
      transition: all 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }
    .prop-card:hover {
      border-color: #C59235;
      border-top-color: #0A1628;
      transform: translateY(-4px);
      box-shadow: 0 22px 36px -8px rgba(10, 22, 40, 0.14), 0 8px 16px -6px rgba(197, 146, 53, 0.18), 0 0 0 1px rgba(197, 146, 53, 0.35);
    }

    .light-panel {
      background: #FFFFFF;
      border: 1px solid #CBD5E1;
      box-shadow: 0 8px 24px -4px rgba(10, 22, 40, 0.06), 0 2px 6px -1px rgba(10, 22, 40, 0.03);
    }

    .light-subbox {
      background: #F8FAFC;
      border: 1px solid #E2E8F0;
    }"""

html = replace_between(
    html,
    "  <style>",
    "    .thumb-scroll::-webkit-scrollbar",
    pure_white_css + "\n\n"
)

# Upgrade Card Price & EMD Box to a Rich Financial Valuation Callout (with Gold Left Accent Bar)
html = replace_between(
    html,
    "                <!-- Price & EMD",
    "                <!-- Title & Location -->",
    """                <!-- Price & EMD (Rich Institutional Financial Valuation Ticker) -->
                <div class="flex items-center justify-between p-3 rounded-xl bg-gradient-to-r from-[#0A1628]/[0.03] via-[#FBF7EE]/70 to-[#C59235]/[0.08] dark:from-slate-800 dark:to-slate-800/80 border border-[#E6D5A7]/90 dark:border-[#C59235]/40 border-l-4 border-l-[#C59235] shadow-2xs">
                  <div>
                    <div class="text-[10px] text-slate-500 dark:text-slate-400 font-extrabold uppercase tracking-wider flex items-center gap-1.5">
                      <span>Reserve Price</span>
                      ${ratePerSqft ? `<span class="text-[#8A6017] dark:text-[#D4AF37] font-mono font-bold">· ${ratePerSqft}</span>` : ''}
                    </div>
                    ${p.reAuctionCount > 1 && p.previousReservePrice > 0 ? `
                      <div class="text-[11px] text-rose-600/80 dark:text-rose-400 font-mono font-semibold line-through">
                        Was ₹${Math.round(p.previousReservePrice).toLocaleString('en-IN')}
                      </div>
                    ` : ''}
                    <div class="text-xl sm:text-2xl font-black text-[#0A1628] dark:text-white font-mono tracking-tight mt-0.5">
                      ${fmtCleanPrice(p.reservePrice || p.priceText)}
                    </div>
                  </div>
                  <div class="text-right">
                    <div class="text-[9px] text-[#8A6017] dark:text-[#D4AF37] font-extrabold uppercase tracking-wider">10% EMD Deposit</div>
                    <div class="text-xs font-black text-[#0A1628] dark:text-[#F5EBD6] bg-white dark:bg-slate-900 border border-[#C59235]/50 px-2.5 py-1 rounded-lg font-mono inline-block mt-1 shadow-2xs">
                      ${fmtCleanPrice(p.emdAmount || '10% Req.')}
                    </div>
                  </div>
                </div>

"""
)

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(html)

print("Successfully applied Executive Luxury Polish (Pure White Canvas + Rich Architectural Hero & Cards) to", INDEX_PATH)
