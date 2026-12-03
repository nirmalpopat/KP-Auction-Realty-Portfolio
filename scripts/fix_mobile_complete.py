import os

INDEX_PATH = r"e:\Projects\Bank Auction\repo\frontend\public\index.html"

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    html = f.read()

def replace_between(text, start_marker, end_marker, new_block):
    s_idx = text.find(start_marker)
    assert s_idx != -1, f"Start marker not found: {start_marker}"
    e_idx = text.find(end_marker, s_idx)
    assert e_idx != -1, f"End marker not found: {end_marker}"
    return text[:s_idx] + new_block + "\n\n" + text[e_idx:]

# 0. Fix fatal JS bug: .endswith('.pdf') -> .endsWith('.pdf')
html = html.replace(".endswith('.pdf')", ".endsWith('.pdf')")

# 1. Add strict viewport & flex/grid containment CSS rules in <style>
strict_mobile_css = """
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
"""

if "Strict Mobile Viewport & Flex/Grid Overflow Containment" not in html:
    html = html.replace("  </style>", strict_mobile_css + "\n  </style>", 1)

# 2. Replace Header through View Switcher using exact markers
new_header_to_cards = """  <!-- TOP APP NAVBAR -->
  <header class="light-panel sticky top-0 z-30 border-b backdrop-blur-xl bg-white/95 dark:bg-slate-900/95 transition-colors duration-300 w-full">
    <div class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8">
      <div class="flex justify-between h-14 sm:h-20 items-center gap-1.5 sm:gap-4">
        
        <!-- Logo & Brand Identity -->
        <div onclick="if(currentDetailProp) closePropertyDetail();" class="flex items-center gap-2 sm:gap-3.5 min-w-0 cursor-pointer">
          <div class="w-8 h-8 sm:w-11 sm:h-11 flex-shrink-0 rounded-xl sm:rounded-2xl bg-gradient-to-tr from-emerald-600 via-teal-600 to-emerald-500 flex items-center justify-center text-white shadow-md shadow-emerald-600/20 ring-1 ring-emerald-500/30">
            <i data-lucide="building-2" class="w-4 h-4 sm:w-5 sm:h-5"></i>
          </div>
          <div class="min-w-0">
            <div class="flex items-center gap-1.5 sm:gap-2">
              <span class="font-extrabold text-sm sm:text-xl tracking-tight text-slate-900 dark:text-white whitespace-nowrap">BankAuction<span class="text-emerald-600 dark:text-emerald-400">.AI</span></span>
              <span class="inline-flex text-[9px] sm:text-[11px] font-bold px-1.5 sm:px-2.5 py-0.5 bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 rounded-full font-mono items-center gap-1 shadow-xs whitespace-nowrap">
                <span class="w-1.5 h-1.5 sm:w-2 sm:h-2 bg-emerald-500 rounded-full animate-pulse"></span>
                <span id="navLiveBadgeText">10 Live</span>
              </span>
            </div>
            <p class="text-[9px] sm:text-xs text-slate-500 dark:text-slate-400 font-medium truncate">Ahmedabad SARFAESI &amp; DRT Intelligence</p>
          </div>
        </div>

        <!-- Center Search Bar -->
        <div class="hidden md:flex flex-1 max-w-lg mx-4">
          <div class="relative w-full">
            <i data-lucide="search" class="w-4 h-4 text-slate-400 absolute left-3.5 top-1/2 -translate-y-1/2"></i>
            <input 
              id="searchInput" 
              type="text" 
              oninput="handleSearch(this.value)"
              placeholder="Search by Locality (Paldi, Vatva, Naroda), Bank, or Auction ID..." 
              class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-white/10 focus:bg-white focus:border-emerald-500 focus:ring-4 focus:ring-emerald-500/10 rounded-xl pl-10 pr-4 py-2.5 text-xs placeholder-slate-400 outline-none transition font-medium text-slate-800 dark:text-slate-200"
            />
          </div>
        </div>

        <!-- Right Controls -->
        <div class="flex items-center gap-1 sm:gap-2.5 flex-shrink-0">
          
          <!-- Shortlist / Saved Button -->
          <button onclick="filterBySaved()" id="navSavedBtn" class="px-2 sm:px-3.5 py-1.5 sm:py-2.5 rounded-xl border border-slate-200 dark:border-white/10 hover:border-rose-400 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold transition items-center gap-1 sm:gap-1.5 cursor-pointer flex shadow-xs" title="View Saved / Shortlisted Properties">
            <i data-lucide="heart" class="w-3.5 h-3.5 sm:w-4 sm:h-4 text-rose-500 fill-rose-500/20"></i>
            <span class="hidden sm:inline">Saved</span>
            <span id="navSavedCount" class="px-1.5 py-0.5 rounded-full bg-rose-500 text-white text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>

          <button onclick="toggleScraperConsole()" class="hidden sm:flex px-3.5 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 text-xs font-semibold border border-slate-200 dark:border-white/10 transition items-center gap-1.5 cursor-pointer">
            <i data-lucide="terminal" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
            <span>Engine</span>
          </button>

          <button onclick="toggleAiChat()" class="px-2.5 py-1.5 sm:px-4 sm:py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold text-[11px] sm:text-xs transition shadow-md shadow-emerald-600/25 flex items-center gap-1 sm:gap-2 cursor-pointer whitespace-nowrap">
            <i data-lucide="sparkles" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i>
            <span class="hidden sm:inline">AI Advisor</span>
            <span class="inline sm:hidden">AI</span>
          </button>

          <button onclick="toggleTheme()" id="themeToggleBtn" class="p-1.5 sm:p-2.5 rounded-xl border border-slate-200 dark:border-white/10 hover:border-emerald-500 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 transition cursor-pointer" title="Toggle Light / Dark Mode">
            <i data-lucide="moon" class="w-4 h-4 inline dark:hidden text-slate-600"></i>
            <i data-lucide="sun" class="w-4 h-4 hidden dark:inline text-amber-400"></i>
          </button>
        </div>

      </div>
    </div>
  
    <!-- MOBILE SEARCH BAR (Prominent on small screens, auto-hidden inside PDP) -->
    <div id="mobileSearchBarWrapper" class="md:hidden px-3 py-1.5 border-t border-slate-100 dark:border-white/5 bg-slate-50/95 dark:bg-slate-900/95 backdrop-blur-md">
      <div class="relative w-full">
        <i data-lucide="search" class="w-3.5 h-3.5 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2"></i>
        <input 
          id="mobileSearchInput" 
          type="text" 
          oninput="handleSearch(this.value)"
          placeholder="Search Locality (Paldi, Vatva), Bank, or #Auction ID..." 
          class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 focus:border-emerald-500 rounded-xl pl-8 pr-8 py-1.5 text-xs placeholder-slate-400 outline-none transition font-medium text-slate-800 dark:text-slate-200 shadow-xs"
        />
        <button id="mobileSearchClearBtn" onclick="clearMobileSearch()" class="hidden absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-white p-1">
          <i data-lucide="x" class="w-3.5 h-3.5"></i>
        </button>
      </div>
    </div>

  </header>

  <!-- STATS & MARKET HIGHLIGHTS BAR (Compact 2x2 on Mobile, 4-Col on Desktop) -->
  <section id="topStatsSection" class="border-b border-slate-200/80 dark:border-white/5 bg-white/70 dark:bg-slate-900/50 backdrop-blur-md w-full">
    <div class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 py-2 sm:py-3.5">
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-2 sm:gap-4">
        
        <div class="flex items-center gap-2 sm:gap-3 p-1.5 sm:p-2 rounded-xl bg-slate-50/70 sm:bg-transparent dark:bg-slate-800/40 sm:dark:bg-transparent border border-slate-100 sm:border-0 dark:border-white/5">
          <div class="w-7 h-7 sm:w-10 sm:h-10 flex-shrink-0 rounded-lg sm:rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800/60 text-emerald-600 dark:text-emerald-400 flex items-center justify-center font-bold shadow-xs">
            <i data-lucide="check-circle-2" class="w-3.5 h-3.5 sm:w-5 sm:h-5"></i>
          </div>
          <div class="min-w-0">
            <div class="text-[9px] sm:text-[11px] text-slate-500 dark:text-slate-400 font-medium truncate">Active Auctions</div>
            <div id="statTotalProps" class="text-xs sm:text-sm font-extrabold font-mono text-slate-900 dark:text-white truncate">10 Verified Live</div>
          </div>
        </div>

        <div class="flex items-center gap-2 sm:gap-3 p-1.5 sm:p-2 rounded-xl bg-slate-50/70 sm:bg-transparent dark:bg-slate-800/40 sm:dark:bg-transparent border border-slate-100 sm:border-0 dark:border-white/5">
          <div class="w-7 h-7 sm:w-10 sm:h-10 flex-shrink-0 rounded-lg sm:rounded-xl bg-teal-50 dark:bg-teal-950/60 border border-teal-200 dark:border-teal-800/60 text-teal-600 dark:text-teal-400 flex items-center justify-center font-bold shadow-xs">
            <i data-lucide="key" class="w-3.5 h-3.5 sm:w-5 sm:h-5"></i>
          </div>
          <div class="min-w-0">
            <div class="text-[9px] sm:text-[11px] text-slate-500 dark:text-slate-400 font-medium truncate">Physical Possession</div>
            <div id="statPhysical" class="text-xs sm:text-sm font-extrabold text-emerald-700 dark:text-emerald-400 font-mono truncate">7 Direct Bank Keys</div>
          </div>
        </div>

        <div class="flex items-center gap-2 sm:gap-3 p-1.5 sm:p-2 rounded-xl bg-slate-50/70 sm:bg-transparent dark:bg-slate-800/40 sm:dark:bg-transparent border border-slate-100 sm:border-0 dark:border-white/5">
          <div class="w-7 h-7 sm:w-10 sm:h-10 flex-shrink-0 rounded-lg sm:rounded-xl bg-amber-50 dark:bg-amber-950/60 border border-amber-200 dark:border-amber-800/60 text-amber-600 dark:text-amber-400 flex items-center justify-center font-bold shadow-xs">
            <i data-lucide="tag" class="w-3.5 h-3.5 sm:w-5 sm:h-5"></i>
          </div>
          <div class="min-w-0">
            <div class="text-[9px] sm:text-[11px] text-slate-500 dark:text-slate-400 font-medium truncate">Entry Ticket Size</div>
            <div class="text-xs sm:text-sm font-extrabold text-amber-700 dark:text-amber-400 font-mono truncate">From ₹1.89 Lakhs</div>
          </div>
        </div>

        <div class="flex items-center gap-2 sm:gap-3 p-1.5 sm:p-2 rounded-xl bg-slate-50/70 sm:bg-transparent dark:bg-slate-800/40 sm:dark:bg-transparent border border-slate-100 sm:border-0 dark:border-white/5">
          <div class="w-7 h-7 sm:w-10 sm:h-10 flex-shrink-0 rounded-lg sm:rounded-xl bg-indigo-50 dark:bg-indigo-950/60 border border-indigo-200 dark:border-indigo-800/60 text-indigo-600 dark:text-indigo-400 flex items-center justify-center font-bold shadow-xs">
            <i data-lucide="shield-check" class="w-3.5 h-3.5 sm:w-5 sm:h-5"></i>
          </div>
          <div class="min-w-0">
            <div class="text-[9px] sm:text-[11px] text-slate-500 dark:text-slate-400 font-medium truncate">AI Due Diligence</div>
            <div class="text-xs sm:text-sm font-extrabold text-indigo-700 dark:text-indigo-400 font-mono truncate">100% SARFAESI</div>
          </div>
        </div>

      </div>
    </div>
  </section>

  <!-- SCRAPER CONSOLE DRAWER -->
  <div id="scraperConsoleDrawer" class="hidden border-b border-emerald-500/20 bg-slate-900 text-white w-full">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 space-y-3">
      <div class="flex items-center justify-between">
        <div class="flex items-center gap-2">
          <div class="w-2.5 h-2.5 rounded-full bg-emerald-400 animate-ping"></div>
          <span class="text-xs font-bold text-white uppercase tracking-wider">eAuctionsIndia Automated Scraper</span>
        </div>
        <div class="flex items-center gap-2">
          <button onclick="triggerScraper()" id="runScraperBtn" class="px-3.5 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-xs rounded-lg transition flex items-center gap-1.5 cursor-pointer">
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

  <!-- MAIN CATALOG CONTENT -->
  <main class="w-full min-w-0 max-w-7xl mx-auto px-3 sm:px-6 lg:px-8 py-3 sm:py-8 flex-1 space-y-3 sm:space-y-6">

    <div id="catalogViewSection" class="w-full min-w-0 space-y-3 sm:space-y-6">

    <!-- HERO INTRO (Ultra-Responsive on Mobile) -->
    <div class="flex flex-col md:flex-row md:items-end justify-between gap-1.5 sm:gap-4 pb-0.5 sm:pb-2 min-w-0">
      <div class="min-w-0">
        <div class="flex items-center justify-between gap-2 mb-1 sm:mb-2">
          <div class="inline-flex items-center gap-1.5 px-2.5 py-0.5 sm:px-3 sm:py-1 rounded-full bg-emerald-50 dark:bg-emerald-950 border border-emerald-200 dark:border-emerald-800 text-emerald-800 dark:text-emerald-300 text-[10px] sm:text-xs font-semibold truncate">
            <i data-lucide="shield" class="w-3 h-3 sm:w-3.5 sm:h-3.5 text-emerald-600 flex-shrink-0"></i>
            <span class="truncate">Direct Bank Foreclosure Real Estate</span>
          </div>
          <span id="propCountPillMobile" class="md:hidden text-[10px] font-mono font-bold px-2.5 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 shadow-xs whitespace-nowrap flex-shrink-0">
            10 Found
          </span>
        </div>
        <h1 class="text-lg sm:text-3xl font-black tracking-tight text-slate-900 dark:text-white leading-snug">
          Bank Auction Properties in Ahmedabad
        </h1>
        <p class="text-xs sm:text-sm text-slate-500 dark:text-slate-400 mt-0.5 sm:mt-1 max-w-2xl line-clamp-2 sm:line-clamp-none">
          Explore authentic distressed assets from DRT-II, SBI, Bank of Baroda, PNB &amp; Scheduled Commercial Banks with verified statutory sale notices, surveyor photos, cadastral GIS maps, and architectural specifications.
        </p>
      </div>

      <div class="hidden md:flex items-center gap-3 self-start md:self-auto flex-shrink-0">
        <span id="propCountPill" class="text-xs font-mono font-bold px-3 py-1.5 rounded-xl bg-emerald-50 dark:bg-emerald-950 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 shadow-sm">
          10 Properties Found
        </span>
      </div>
    </div>

    <!-- FILTER & SORT CONTROLS -->
    <div class="light-panel rounded-2xl p-3 sm:p-5 space-y-2.5 sm:space-y-4 w-full min-w-0 overflow-hidden">
      
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-2.5 sm:gap-4 min-w-0">
        
        <!-- Filter Tabs -->
        <div class="flex items-center gap-1.5 sm:gap-2 overflow-x-auto thumb-scroll pb-1 w-full min-w-0 flex-1">
          <button onclick="setFilter('all')" data-filter="all" class="filter-chip px-3 sm:px-4 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer flex-shrink-0">
            All Properties (<span id="filterAllCount">10</span>)
          </button>
          <button onclick="setFilter('physical')" data-filter="physical" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            🔑 Physical Possession
          </button>
          <button onclick="setFilter('reauction')" data-filter="reauction" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-rose-50 hover:bg-rose-100 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300 border border-rose-200 dark:border-rose-800/60 hover:border-rose-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            🔥 Re-Auction (<span id="filterReAuctionCount">4</span>)
          </button>
          <button onclick="setFilter('symbolic')" data-filter="symbolic" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            📜 Symbolic
          </button>
          <button onclick="setFilter('under20')" data-filter="under20" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            💰 Under ₹20L
          </button>
          <button onclick="setFilter('20to50')" data-filter="20to50" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            🏷️ ₹20L – ₹50L
          </button>
          <button onclick="setFilter('above50')" data-filter="above50" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            🏛️ Above ₹50L
          </button>
          <button onclick="setFilter('residential')" data-filter="residential" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            🏡 Residential
          </button>
          <button onclick="setFilter('commercial')" data-filter="commercial" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            🏢 Commercial
          </button>
          <button onclick="setFilter('saved')" data-filter="saved" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-rose-50 hover:bg-rose-100 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300 border border-rose-200 dark:border-rose-800/60 hover:border-rose-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            ❤️ Saved (<span id="filterSavedCount">0</span>)
          </button>
          <button onclick="setFilter('land')" data-filter="land" class="filter-chip px-3 py-1.5 sm:py-2 rounded-xl text-[11px] sm:text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            📐 Plots &amp; Land
          </button>
        </div>

        <!-- Sort Select -->
        <div class="flex items-center justify-between sm:justify-start gap-2 w-full lg:w-auto flex-shrink-0 pt-1 sm:pt-0 border-t sm:border-t-0 border-slate-100 dark:border-white/5">
          <div class="flex items-center gap-1.5 min-w-0 flex-1 sm:flex-initial">
            <span class="text-[11px] sm:text-xs text-slate-500 dark:text-slate-400 font-medium whitespace-nowrap">Sort by:</span>
            <select id="sortSelect" onchange="handleSort(this.value)" class="w-full sm:w-auto bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-white/10 text-[11px] sm:text-xs rounded-xl px-2.5 py-1.5 sm:px-3 sm:py-2 outline-none focus:border-emerald-500 font-semibold text-slate-700 dark:text-slate-200 cursor-pointer truncate">
              <option value="featured">Featured / Highest AI Score</option>
              <option value="discount_desc">Highest Market Discount %</option>
              <option value="price_asc">Price: Low to High</option>
              <option value="price_desc">Price: High to Low</option>
              <option value="date_asc">Auction Date: Soonest</option>
            </select>
          </div>
        </div>
      </div>

      <!-- Smart Deep Intelligence Filter Bar (Relational DB Facets - Horizontal Scroll on Mobile) -->
      <div class="pt-2 sm:pt-3 border-t border-slate-100 dark:border-white/10 flex flex-nowrap sm:flex-wrap items-center gap-1.5 sm:gap-2 overflow-x-auto thumb-scroll pb-0.5 w-full min-w-0">
        <span class="text-[10px] sm:text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400 flex items-center gap-1 mr-1 whitespace-nowrap flex-shrink-0">
          <i data-lucide="database" class="w-3 h-3 sm:w-3.5 sm:h-3.5"></i>
          <span>Smart R&amp;D:</span>
        </span>
        <button onclick="setFilter('loan')" data-filter="loan" class="filter-chip px-2.5 sm:px-3 py-1 sm:py-1.5 rounded-xl text-[10px] sm:text-[11px] font-semibold bg-blue-50/80 hover:bg-blue-100 text-blue-800 dark:bg-blue-950/60 dark:text-blue-300 border border-blue-200 dark:border-blue-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
          🏦 Bank Loan (<span id="filterLoanCount">0</span>)
        </button>
        <button onclick="setFilter('pdf')" data-filter="pdf" class="filter-chip px-2.5 sm:px-3 py-1 sm:py-1.5 rounded-xl text-[10px] sm:text-[11px] font-semibold bg-indigo-50/80 hover:bg-indigo-100 text-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
          📄 Signed PDF (<span id="filterPdfCount">0</span>)
        </button>
        <button onclick="setFilter('discount20')" data-filter="discount20" class="filter-chip px-2.5 sm:px-3 py-1 sm:py-1.5 rounded-xl text-[10px] sm:text-[11px] font-semibold bg-emerald-50/80 hover:bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
          💎 20%+ Below Market (<span id="filterDiscountCount">0</span>)
        </button>
        <button onclick="setFilter('guarantors')" data-filter="guarantors" class="filter-chip px-2.5 sm:px-3 py-1 sm:py-1.5 rounded-xl text-[10px] sm:text-[11px] font-semibold bg-amber-50/80 hover:bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300 border border-amber-200 dark:border-amber-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
          👥 Guarantors (<span id="filterGuarantorCount">0</span>)
        </button>
        <button onclick="setFilter('video')" data-filter="video" class="filter-chip px-2.5 sm:px-3 py-1 sm:py-1.5 rounded-xl text-[10px] sm:text-[11px] font-semibold bg-purple-50/80 hover:bg-purple-100 text-purple-800 dark:bg-purple-950/60 dark:text-purple-300 border border-purple-200 dark:border-purple-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1 flex-shrink-0">
          🎥 Walkthrough Video (<span id="filterVideoCount">0</span>)
        </button>
      </div>

    </div>

    <!-- VIEW SWITCHER & GIS MAP CONTAINER -->
    <div class="flex flex-wrap items-center justify-between gap-2 mb-2 sm:mb-5">
      <div class="flex items-center gap-1.5 bg-slate-100 dark:bg-slate-800 p-1 rounded-xl sm:rounded-2xl border border-slate-200 dark:border-white/10 shadow-inner">
        <button id="viewGridBtn" onclick="setViewMode('grid')" class="px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg sm:rounded-xl text-[11px] sm:text-xs font-bold bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm flex items-center gap-1.5 transition cursor-pointer">
          <i data-lucide="layout-grid" class="w-3.5 h-3.5 sm:w-4 sm:h-4 text-emerald-600"></i>
          <span>Grid</span>
        </button>
        <button id="viewMapBtn" onclick="setViewMode('map')" class="px-3 sm:px-4 py-1.5 sm:py-2 rounded-lg sm:rounded-xl text-[11px] sm:text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white flex items-center gap-1.5 transition cursor-pointer">
          <i data-lucide="map-pin" class="w-3.5 h-3.5 sm:w-4 sm:h-4 text-emerald-600"></i>
          <span>GIS Map</span>
          <span class="px-1.5 py-0.5 rounded-full bg-emerald-500 text-white text-[8px] sm:text-[9px] font-mono font-bold">LIVE</span>
        </button>
      </div>

      <div class="flex items-center gap-2 sm:gap-3 text-[10px] sm:text-xs font-mono text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 px-2.5 sm:px-3.5 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 shadow-xs">
        <span class="inline-flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-emerald-500"></span> Physical</span>
        <span class="inline-flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-amber-500"></span> Symbolic</span>
        <span class="hidden sm:inline-flex items-center gap-1"><span class="w-2 h-2 rounded-full bg-blue-500"></span> Commercial</span>
      </div>
    </div>"""

html = replace_between(
    html,
    "  <!-- TOP APP NAVBAR -->",
    "        <!-- LEAFLET GIS MAP CONTAINER & CORRIDOR TOOLBAR -->",
    new_header_to_cards
)

# 3. Fix PDP Grid & Column Containment + Sticky Top Bar + Gallery + Deep Dossier + Simulator + Mobile Bottom Bar
html = html.replace(
    '<div id="propertyDetailViewSection" class="hidden space-y-5 sm:space-y-6 animate-fadeIn pb-28 lg:pb-16">',
    '<div id="propertyDetailViewSection" class="hidden w-full min-w-0 max-w-full space-y-4 sm:space-y-6 animate-fadeIn pb-28 lg:pb-16">'
)

html = html.replace(
    '<div class="light-panel sticky top-16 sm:top-20 z-20 rounded-2xl px-3 py-2 sm:p-4 flex items-center justify-between gap-2 border border-slate-200 dark:border-white/10 backdrop-blur-xl bg-white/95 dark:bg-slate-900/95 shadow-md">',
    '<div class="light-panel sticky top-14 sm:top-20 z-20 rounded-2xl px-2.5 py-2 sm:p-4 flex items-center justify-between gap-2 border border-slate-200 dark:border-white/10 backdrop-blur-xl bg-white/95 dark:bg-slate-900/95 shadow-md w-full min-w-0">'
)

html = html.replace(
    '<div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">',
    '<div class="grid grid-cols-1 lg:grid-cols-12 gap-5 sm:gap-8 items-start w-full min-w-0">'
)

html = html.replace(
    '<div class="lg:col-span-8 space-y-6">',
    '<div class="lg:col-span-8 space-y-4 sm:space-y-6 w-full min-w-0">'
)

html = html.replace(
    '<div class="lg:col-span-4 space-y-5 pdp-sticky-card">',
    '<div class="lg:col-span-4 space-y-4 sm:space-y-5 pdp-sticky-card w-full min-w-0">'
)

# Fix PDP Gallery Tabs container & Hero height on mobile
html = html.replace(
    '<div class="flex items-center justify-between gap-2 border-b border-slate-100 dark:border-white/10 pb-3 overflow-x-auto thumb-scroll">',
    '<div class="flex items-center justify-between gap-2 border-b border-slate-100 dark:border-white/10 pb-2.5 w-full min-w-0">'
)
html = html.replace(
    '<div class="flex items-center gap-1.5 flex-nowrap" id="pdpGalleryTabs">',
    '<div class="flex items-center gap-1.5 flex-nowrap overflow-x-auto thumb-scroll min-w-0 flex-1 pb-0.5" id="pdpGalleryTabs">'
)

html = html.replace(
    '<div class="relative h-72 sm:h-[440px] w-full rounded-2xl overflow-hidden bg-slate-950 shadow-inner group select-none flex items-center justify-center">',
    '<div class="relative h-60 sm:h-[440px] w-full rounded-2xl overflow-hidden bg-slate-950 shadow-inner group select-none flex items-center justify-center">'
)

# Fix In-Page Jump Navigation Bar containment on mobile
html = html.replace(
    '<div class="flex items-center gap-1.5 overflow-x-auto thumb-scroll p-1.5 bg-slate-100 dark:bg-slate-800/80 rounded-2xl border border-slate-200 dark:border-white/10">',
    '<div class="flex items-center gap-1.5 overflow-x-auto thumb-scroll p-1.5 bg-slate-100 dark:bg-slate-800/80 rounded-2xl border border-slate-200 dark:border-white/10 w-full min-w-0 whitespace-nowrap">'
)

# Fix 360 Deep Dossier Officer & Inspection key-value rows so they never overflow on 390px screens
new_dossier_row2 = """            <!-- Row 2: Authorised Officer & Physical Site Inspection Schedule -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3.5 sm:gap-4 text-xs min-w-0">
              <div class="bg-white dark:bg-slate-950 p-3.5 sm:p-4 rounded-xl border border-slate-200 dark:border-white/10 space-y-2 shadow-xs min-w-0">
                <div class="font-bold text-slate-900 dark:text-white uppercase tracking-wider text-[11px] flex items-center gap-1.5">
                  <i data-lucide="user-check" class="w-3.5 h-3.5 text-emerald-600 flex-shrink-0"></i>
                  <span class="truncate">Authorised Officer &amp; Recovery Desk</span>
                </div>
                <div class="space-y-1.5 text-[11px]">
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-slate-500 flex-shrink-0">Authorised Officer:</span>
                    <strong id="pdpDeepAoName" class="text-slate-900 dark:text-white truncate text-right">Gaurang Baldevbhai Anand</strong>
                  </div>
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-slate-500 flex-shrink-0">Officer Scale:</span>
                    <strong id="pdpDeepAoDesig" class="font-mono text-emerald-700 dark:text-emerald-400 truncate text-right">Assistant General Manager</strong>
                  </div>
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-slate-500 flex-shrink-0">Case Manager:</span>
                    <strong id="pdpDeepMaker" class="text-slate-700 dark:text-slate-300 truncate text-right">Ronak Anilkant Parmar</strong>
                  </div>
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-slate-500 flex-shrink-0">Official Email:</span>
                    <strong id="pdpDeepAoEmail" class="font-mono text-blue-600 dark:text-blue-400 truncate text-right">samb.ahm@sbi.co.in</strong>
                  </div>
                </div>
              </div>

              <div class="bg-white dark:bg-slate-950 p-3.5 sm:p-4 rounded-xl border border-slate-200 dark:border-white/10 space-y-2 shadow-xs min-w-0">
                <div class="font-bold text-slate-900 dark:text-white uppercase tracking-wider text-[11px] flex items-center gap-1.5">
                  <i data-lucide="calendar-check" class="w-3.5 h-3.5 text-amber-600 flex-shrink-0"></i>
                  <span class="truncate">Site Inspection &amp; Key Custody</span>
                </div>
                <div class="space-y-1.5 text-[11px]">
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-slate-500 flex-shrink-0">Inspection Officer:</span>
                    <strong id="pdpDeepInspName" class="text-slate-900 dark:text-white truncate text-right">RONAK PARMAR</strong>
                  </div>
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-slate-500 flex-shrink-0">Direct Mobile:</span>
                    <a id="pdpDeepInspMobile" href="tel:" class="font-mono font-bold text-emerald-700 dark:text-emerald-400 hover:underline truncate text-right">+91 7600050349</a>
                  </div>
                  <div class="flex items-center justify-between gap-2">
                    <span class="text-slate-500 flex-shrink-0">Inspection Window:</span>
                    <strong id="pdpDeepInspWindow" class="font-mono text-slate-800 dark:text-slate-200 truncate text-right">11:00 AM - 04:00 PM</strong>
                  </div>
                  <div class="text-[10px] text-slate-500 pt-1 border-t border-slate-100 dark:border-white/5 truncate" id="pdpDeepKeyBranch">
                    Key-Holding Branch: SAMB Ahmedabad, Lal Darwaja
                  </div>
                </div>
              </div>
            </div>"""

html = replace_between(
    html,
    "            <!-- Row 2: Authorised Officer & Physical Site Inspection Schedule -->",
    "            <!-- Row 3: Defaulting Borrower & Personal Guarantors Registry -->",
    new_dossier_row2
)

# Fix Bidding Simulator layout on mobile so both numbers and 5 buttons fit cleanly inside 358px
new_sim_box = """            <div class="bg-white dark:bg-slate-900 p-3.5 sm:p-4 rounded-xl border border-blue-100 dark:border-white/5 space-y-3 min-w-0">
              <div class="grid grid-cols-2 sm:flex sm:flex-wrap items-start sm:items-center justify-between gap-3">
                <div class="min-w-0">
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Simulated Winning Bid</div>
                  <div id="pdpSimBidAmount" class="text-lg sm:text-2xl font-black font-mono text-blue-900 dark:text-blue-300 truncate">₹78,00,000</div>
                  <div class="text-[10px] sm:text-[11px] text-slate-500 font-mono">Step: <strong id="pdpSimStepValue">₹25,000</strong></div>
                </div>

                <div class="text-right min-w-0 sm:order-3">
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Day-1 (25%) Deposit</div>
                  <div id="pdpSimDay1Due" class="text-base sm:text-xl font-black font-mono text-emerald-700 dark:text-emerald-400 truncate">₹19,50,000</div>
                  <div class="text-[10px] text-slate-500 font-mono">Due within 24h</div>
                </div>

                <div class="col-span-2 sm:col-span-1 sm:order-2 grid grid-cols-5 sm:flex sm:items-center gap-1.5 w-full sm:w-auto pt-1 sm:pt-0">
                  <button onclick="adjustPdpBidStep(1)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+1</button>
                  <button onclick="adjustPdpBidStep(2)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+2</button>
                  <button onclick="adjustPdpBidStep(5)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+5</button>
                  <button onclick="adjustPdpBidStep(10)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+10</button>
                  <button onclick="resetPdpBidStep()" class="py-2 sm:px-3 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-600 dark:text-slate-300 rounded-xl text-xs cursor-pointer transition text-center">Reset</button>
                </div>
              </div>

              <!-- Day 15 Balance Notice -->
              <div class="flex flex-wrap items-center justify-between gap-1 text-[11px] sm:text-xs pt-2 border-t border-slate-100 dark:border-white/5 font-mono text-slate-600 dark:text-slate-400">
                <span>75% Balance (Day 15): <strong id="pdpSimDay15Due" class="text-slate-900 dark:text-white">₹58,50,000</strong></span>
                <span class="text-[10px] text-blue-600 dark:text-blue-400">SARFAESI Rule 9(4)</span>
              </div>
            </div>"""

html = replace_between(
    html,
    '            <div class="bg-white dark:bg-slate-900 p-4 rounded-xl border border-blue-100 dark:border-white/5 space-y-3">',
    '            <p class="text-[11px] text-slate-500 dark:text-slate-400 italic">',
    new_sim_box
)

# 4. Fix updateStats and applyFiltersAndSort to also update propCountPillMobile and compact navLiveBadgeText
html = html.replace(
    "if (navBadge) navBadge.textContent = `${props.length} Verified Live`;",
    "if (navBadge) navBadge.textContent = window.innerWidth < 640 ? `${props.length} Live` : `${props.length} Verified Live`;"
)
html = html.replace(
    "document.getElementById('propCountPill').textContent = `${props.length} Properties Found`;",
    "const pPill = document.getElementById('propCountPill'); if (pPill) pPill.textContent = `${props.length} Properties Found`;\n      const pPillMob = document.getElementById('propCountPillMobile'); if (pPillMob) pPillMob.textContent = `${props.length} Found`;"
)
html = html.replace(
    "if (countPill) countPill.textContent = `${filteredProperties.length} Properties Found`;",
    "if (countPill) countPill.textContent = `${filteredProperties.length} Properties Found`;\n      const countPillMob = document.getElementById('propCountPillMobile');\n      if (countPillMob) countPillMob.textContent = `${filteredProperties.length} Found`;"
)

# 5. Fix openPropertyDetail & closePropertyDetail to properly toggle flex on #pdpMobileBottomBar and hide #mobileSearchBarWrapper + #topStatsSection when PDP is open
new_open_switch = """      // Switch views: hide catalog, show PDP
      const catalogSec = document.getElementById('catalogViewSection');
      const pdpSec = document.getElementById('propertyDetailViewSection');
      const infiniteSec = document.getElementById('infiniteScrollContainer');
      const mobileBar = document.getElementById('pdpMobileBottomBar');
      const mobileSearchWrap = document.getElementById('mobileSearchBarWrapper');
      const topStatsSec = document.getElementById('topStatsSection');

      if (catalogSec) catalogSec.classList.add('hidden');
      if (infiniteSec) infiniteSec.classList.add('hidden');
      if (mobileSearchWrap) mobileSearchWrap.classList.add('hidden');
      if (topStatsSec) topStatsSec.classList.add('hidden');
      if (pdpSec) pdpSec.classList.remove('hidden');
      if (mobileBar) {
        mobileBar.classList.remove('hidden');
        mobileBar.classList.add('flex');
      }"""

html = replace_between(
    html,
    "      // Switch views: hide catalog, show PDP",
    "      // Scroll smoothly to top",
    new_open_switch
)

new_close_switch = """      const catalogSec = document.getElementById('catalogViewSection');
      const pdpSec = document.getElementById('propertyDetailViewSection');
      const infiniteSec = document.getElementById('infiniteScrollContainer');
      const mobileBar = document.getElementById('pdpMobileBottomBar');
      const mobileSearchWrap = document.getElementById('mobileSearchBarWrapper');
      const topStatsSec = document.getElementById('topStatsSection');

      const aiBtn = document.getElementById('aiChatToggleBtn');
      if (aiBtn) {
        aiBtn.classList.remove('bottom-20');
        aiBtn.classList.add('bottom-6');
      }

      if (pdpSec) pdpSec.classList.add('hidden');
      if (mobileBar) {
        mobileBar.classList.add('hidden');
        mobileBar.classList.remove('flex');
      }
      if (mobileSearchWrap) mobileSearchWrap.classList.remove('hidden');
      if (topStatsSec) topStatsSec.classList.remove('hidden');
      if (catalogSec) catalogSec.classList.remove('hidden');
      if (infiniteSec) infiniteSec.classList.remove('hidden');"""

html = replace_between(
    html,
    "      const catalogSec = document.getElementById('catalogViewSection');\n      const pdpSec = document.getElementById('propertyDetailViewSection');",
    "      if (window.lucide) lucide.createIcons();\n    }\n\n    function handleHashChange()",
    new_close_switch
)

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(html)

print("Successfully updated", INDEX_PATH)
