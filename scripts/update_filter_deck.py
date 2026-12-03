# -*- coding: utf-8 -*-
"""
Script to inject the unified filter deck (City, Auction Date, Price Range, Asset Class, Bank)
and the multi-criteria JavaScript filter state engine into repo/frontend/public/index.html.
"""
import sys

INDEX_PATH = 'repo/frontend/public/index.html'

with open(INDEX_PATH, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. NEW HTML FILTER DOCK REPLACEMENT
HTML_TARGET_START = '<!-- UNIFIED COMMAND & FILTER DOCK'
HTML_TARGET_END = '<!-- EDITORIAL MICRO-MARKET CORRIDOR TABS'

start_idx = content.find(HTML_TARGET_START)
end_idx = content.find(HTML_TARGET_END)

if start_idx == -1 or end_idx == -1:
    print(f"Error: HTML markers not found (start={start_idx}, end={end_idx})")
    sys.exit(1)

NEW_FILTER_DOCK_HTML = """<!-- UNIFIED COMMAND & MULTI-FILTER DECK (Executive Royal Navy & Imperial Gold) -->
    <div class="light-panel rounded-2xl p-3 sm:p-4 space-y-3 w-full min-w-0 overflow-hidden shadow-[0_8px_30px_rgba(10,22,40,0.06)] border border-slate-200/90">
      
      <!-- Row 1: Primary Quick Filter Chips + Sort + View Switcher -->
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-2.5 min-w-0">
        
        <!-- Quick Filter Pills -->
        <div class="flex items-center gap-1.5 overflow-x-auto thumb-scroll pb-1 w-full min-w-0 flex-1">
          <button onclick="setFilter('all')" data-filter="all" class="filter-chip px-3.5 py-1.5 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex-shrink-0">
            All Properties (<span id="filterAllCount">18</span>)
          </button>
          <button onclick="setFilter('days2')" data-filter="days2" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#8A6017] dark:bg-slate-800 dark:text-amber-300 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0 shadow-xs">
            <span class="w-2 h-2 rounded-full bg-red-500 animate-ping"></span>
            <span>⚡ In 2 Days (<span id="filterDays2Count">3</span>)</span>
          </button>
          <button onclick="setFilter('days5')" data-filter="days5" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0 shadow-xs">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
            <span>⏱️ In 5 Days (<span id="filterDays5Count">7</span>)</span>
          </button>
          <button onclick="setFilter('days7')" data-filter="days7" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0 shadow-xs">
            <span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
            <span>📅 In 7 Days (<span id="filterDays7Count">10</span>)</span>
          </button>
          <button onclick="setFilter('physical')" data-filter="physical" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-600"></span>
            <span>Physical Possession</span>
          </button>
          <button onclick="setFilter('reauction')" data-filter="reauction" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Price Markdowns (<span id="filterReAuctionCount">5</span>)</span>
          </button>
          <button onclick="setFilter('under20')" data-filter="under20" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Under ₹20L</span>
          </button>
          <button onclick="setFilter('saved')" data-filter="saved" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0">
            <span>Shortlisted (<span id="filterSavedCount">0</span>)</span>
          </button>
        </div>

        <!-- Right: Sort Select + Integrated Grid/Map Switcher -->
        <div class="flex items-center justify-between sm:justify-end gap-2 w-full lg:w-auto flex-shrink-0 pt-1 lg:pt-0 border-t lg:border-t-0 border-[#EFE9DC] dark:border-white/5">
          <div class="flex items-center gap-1.5 min-w-0 flex-1 sm:flex-initial">
            <span class="text-[11px] text-slate-500 dark:text-slate-400 font-medium whitespace-nowrap">Sort:</span>
            <select id="sortSelect" onchange="handleSort()" class="w-full sm:w-auto bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 text-[11px] sm:text-xs rounded-xl px-2.5 py-1.5 outline-none focus:border-[#C59235] font-semibold text-[#0A1628] dark:text-slate-200 cursor-pointer truncate">
              <option value="featured">Featured / Highest AI Score</option>
              <option value="date_asc">Auction Date: Soonest First</option>
              <option value="discount_desc">Highest Market Discount %</option>
              <option value="price_asc">Price: Low to High</option>
              <option value="price_desc">Price: High to Low</option>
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

      <!-- Row 2: Dedicated Dropdown Bar (City, Auction Date, Price Range, Asset Class, Bank) -->
      <div class="pt-2 border-t border-[#EFE9DC] dark:border-white/10 grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2 items-center w-full">
        
        <!-- City / Locality Dropdown -->
        <div class="relative">
          <label class="block text-[9px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] mb-1 flex items-center gap-1">
            <i data-lucide="map-pin" class="w-2.5 h-2.5"></i> City / Region
          </label>
          <select id="filterCitySelect" onchange="handleDropdownFilter('city', this.value)" class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 text-[11px] font-semibold rounded-xl px-2 py-1.5 outline-none focus:border-[#C59235] text-[#0A1628] dark:text-slate-200 cursor-pointer">
            <option value="all">All Locations</option>
            <option value="Ahmedabad">Ahmedabad</option>
            <option value="Gandhinagar">Gandhinagar</option>
            <option value="Paldi">Paldi</option>
            <option value="Nikol">Nikol</option>
            <option value="Vatva">Vatva</option>
            <option value="Naroda">Naroda</option>
            <option value="Gota">Gota</option>
            <option value="Viramgam">Viramgam</option>
            <option value="Daskroi">Daskroi</option>
            <option value="Sanand">Sanand</option>
          </select>
        </div>

        <!-- Auction Date / Timeline Dropdown -->
        <div class="relative">
          <label class="block text-[9px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] mb-1 flex items-center gap-1">
            <i data-lucide="calendar" class="w-2.5 h-2.5"></i> Auction Date
          </label>
          <select id="filterAuctionDateSelect" onchange="handleDropdownFilter('auctionTimeline', this.value)" class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 text-[11px] font-semibold rounded-xl px-2 py-1.5 outline-none focus:border-[#C59235] text-[#0A1628] dark:text-slate-200 cursor-pointer">
            <option value="all">All Dates</option>
            <option value="days2">⚡ Next 2 Days</option>
            <option value="days5">⏱️ Next 5 Days</option>
            <option value="days7">📅 Next 7 Days</option>
            <option value="days15">🗓️ Next 15 Days</option>
            <option value="days30">📆 Next 30 Days</option>
            <option value="custom">⚙️ Custom Range...</option>
          </select>
        </div>

        <!-- Price Range Dropdown -->
        <div class="relative">
          <label class="block text-[9px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] mb-1 flex items-center gap-1">
            <i data-lucide="indian-rupee" class="w-2.5 h-2.5"></i> Price Range
          </label>
          <select id="filterPriceSelect" onchange="handleDropdownFilter('price', this.value)" class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 text-[11px] font-semibold rounded-xl px-2 py-1.5 outline-none focus:border-[#C59235] text-[#0A1628] dark:text-slate-200 cursor-pointer">
            <option value="all">All Reserve Prices</option>
            <option value="under20">Under ₹20 Lakhs</option>
            <option value="20to50">₹20L – ₹50 Lakhs</option>
            <option value="50to100">₹50L – ₹1 Crore</option>
            <option value="100to500">₹1 Cr – ₹5 Crores</option>
            <option value="above500">Above ₹5 Crores</option>
            <option value="custom">⚙️ Custom Min/Max...</option>
          </select>
        </div>

        <!-- Asset Class Dropdown -->
        <div class="relative">
          <label class="block text-[9px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] mb-1 flex items-center gap-1">
            <i data-lucide="home" class="w-2.5 h-2.5"></i> Asset Type
          </label>
          <select id="filterCategorySelect" onchange="handleDropdownFilter('category', this.value)" class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 text-[11px] font-semibold rounded-xl px-2 py-1.5 outline-none focus:border-[#C59235] text-[#0A1628] dark:text-slate-200 cursor-pointer">
            <option value="all">All Types</option>
            <option value="residential">Residential (Flats/Houses)</option>
            <option value="commercial">Commercial (Offices/Shops)</option>
            <option value="industrial">Industrial</option>
            <option value="land">Land / Plots</option>
          </select>
        </div>

        <!-- Bank Dropdown -->
        <div class="relative">
          <label class="block text-[9px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] mb-1 flex items-center gap-1">
            <i data-lucide="building" class="w-2.5 h-2.5"></i> Seller Bank
          </label>
          <select id="filterBankSelect" onchange="handleDropdownFilter('bank', this.value)" class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 text-[11px] font-semibold rounded-xl px-2 py-1.5 outline-none focus:border-[#C59235] text-[#0A1628] dark:text-slate-200 cursor-pointer">
            <option value="all">All Banks</option>
            <option value="Punjab National Bank">Punjab National Bank (PNB)</option>
            <option value="Bank of Baroda">Bank of Baroda (BoB)</option>
            <option value="Canara Bank">Canara Bank</option>
            <option value="Union Bank of India">Union Bank of India</option>
            <option value="Punjab & Sind Bank">Punjab & Sind Bank</option>
            <option value="Tata Capital">Tata Capital Housing</option>
            <option value="Repco Home Finance">Repco Home Finance</option>
          </select>
        </div>

        <!-- Action Buttons: Custom Drawer & Clear All -->
        <div class="flex items-center gap-1.5 pt-3">
          <button onclick="toggleCustomFilterDrawer()" id="customRangeToggleBtn" class="flex-1 bg-[#FAF8F5] hover:bg-white text-[#8A6017] dark:bg-slate-800 dark:text-[#D4AF37] border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] rounded-xl px-2 py-1.5 text-[11px] font-bold flex items-center justify-center gap-1 transition shadow-xs cursor-pointer" title="Custom Price and Date Inputs">
            <i data-lucide="sliders" class="w-3.5 h-3.5"></i>
            <span>Custom</span>
          </button>
          <button onclick="resetAllFilters()" class="bg-[#FAF8F5] hover:bg-rose-50 text-rose-600 dark:bg-slate-800 dark:text-rose-400 border border-[#E2DACB] dark:border-white/10 hover:border-rose-300 rounded-xl px-2.5 py-1.5 text-[11px] font-bold flex items-center justify-center gap-1 transition shadow-xs cursor-pointer" title="Reset All Active Filters">
            <i data-lucide="rotate-ccw" class="w-3.5 h-3.5"></i>
            <span>Reset</span>
          </button>
        </div>

      </div>

      <!-- Row 3: Collapsible Custom Date & Price Drawer -->
      <div id="customFilterDrawer" class="hidden p-3 rounded-xl bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 animate-fadeIn">
        <div class="text-[10px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] mb-2 flex items-center justify-between">
          <span class="flex items-center gap-1.5"><i data-lucide="sliders" class="w-3 h-3"></i> Fine-Tuned Custom Search Criteria</span>
          <button onclick="toggleCustomFilterDrawer(false)" class="text-slate-400 hover:text-slate-700 text-xs cursor-pointer font-bold">✕ Close</button>
        </div>
        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 items-end">
          <div>
            <label class="block text-[10px] font-semibold text-slate-600 dark:text-slate-400 mb-1">Min Reserve Price (₹ Lakhs)</label>
            <input type="number" id="customMinPriceLakh" min="0" max="10000" step="1" placeholder="e.g. 15" class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 text-xs rounded-lg px-2.5 py-1.5 outline-none focus:border-[#C59235]" />
          </div>
          <div>
            <label class="block text-[10px] font-semibold text-slate-600 dark:text-slate-400 mb-1">Max Reserve Price (₹ Lakhs)</label>
            <input type="number" id="customMaxPriceLakh" min="0" max="10000" step="1" placeholder="e.g. 75" class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 text-xs rounded-lg px-2.5 py-1.5 outline-none focus:border-[#C59235]" />
          </div>
          <div>
            <label class="block text-[10px] font-semibold text-slate-600 dark:text-slate-400 mb-1">Auction Date From</label>
            <input type="date" id="customDateFrom" class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 text-xs rounded-lg px-2.5 py-1.5 outline-none focus:border-[#C59235]" />
          </div>
          <div>
            <label class="block text-[10px] font-semibold text-slate-600 dark:text-slate-400 mb-1">Auction Date To</label>
            <input type="date" id="customDateTo" class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 text-xs rounded-lg px-2.5 py-1.5 outline-none focus:border-[#C59235]" />
          </div>
        </div>
        <div class="flex items-center justify-end gap-2 mt-3 pt-2 border-t border-slate-200 dark:border-white/10">
          <button onclick="clearCustomRangeInputs()" class="px-3 py-1 rounded-lg text-xs font-semibold text-slate-600 hover:text-slate-900 bg-white border border-slate-200 transition cursor-pointer">Clear Custom</button>
          <button onclick="applyCustomRangeFilters()" class="px-4 py-1.5 rounded-lg text-xs font-bold kp-navy-gold-btn shadow-sm transition cursor-pointer">Apply Criteria</button>
        </div>
      </div>

      <!-- Row 4: Active Filter Tags Ribbon -->
      <div id="activeFilterPillsBar" class="hidden flex-wrap items-center gap-1.5 pt-2 border-t border-[#EFE9DC] dark:border-white/10 min-w-0">
        <span class="text-[10px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] flex items-center gap-1 mr-1 flex-shrink-0">
          <i data-lucide="check-circle-2" class="w-3 h-3"></i> Active Filters:
        </span>
        <div id="activeFilterPillsContainer" class="flex flex-wrap items-center gap-1.5">
          <!-- Dynamic Pills will be injected here -->
        </div>
        <button onclick="resetAllFilters()" class="text-[10px] font-bold text-rose-600 hover:underline ml-auto cursor-pointer">Clear All</button>
      </div>

      <!-- Row 5: Due Diligence Facets -->
      <div class="pt-2 border-t border-[#EFE9DC] dark:border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-2 w-full min-w-0">
        <div class="flex flex-nowrap items-center gap-1.5 overflow-x-auto thumb-scroll pb-0.5 min-w-0">
          <span class="text-[10px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] flex items-center gap-1 mr-1 whitespace-nowrap flex-shrink-0">
            <i data-lucide="sliders-horizontal" class="w-3 h-3"></i>
            <span>Due Diligence:</span>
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

    """

content = content[:start_idx] + NEW_FILTER_DOCK_HTML + content[end_idx:]
print("HTML Filter Deck successfully injected.")

# 2. JAVASCRIPT STATE ENGINE REPLACEMENT
# We will replace the activeFilter definition and applyFiltersAndSort/setFilter blocks.

JS_REPLACEMENT = """
    // =========================================================================
    // MULTI-CRITERIA FILTER ENGINE (City, Auction Date, Price Range, Type, Bank)
    // =========================================================================
    let filterState = {
      city: 'all',
      auctionTimeline: 'all', // 'all', 'days2', 'days5', 'days7', 'days15', 'days30', 'custom'
      customDateFrom: null,
      customDateTo: null,
      pricePreset: 'all', // 'all', 'under20', '20to50', '50to100', '100to500', 'above500', 'custom'
      minPrice: null, // in rupees
      maxPrice: null, // in rupees
      category: 'all', // 'all', 'residential', 'commercial', 'industrial', 'land'
      bank: 'all',
      possession: 'all', // 'all', 'physical', 'symbolic'
      reauctionOnly: false,
      savedOnly: false,
      dueDiligence: {
        loan: false,
        pdf: false,
        discount20: false,
        guarantors: false,
        video: false,
      }
    };
    let activeFilter = 'all'; // compatibility pointer
"""

# Replace 'let activeFilter = \'all\';'
content = content.replace("let activeFilter = 'all';", JS_REPLACEMENT, 1)

# Now replace applyFiltersAndSort up to resetFilters
old_func_start = content.find("function applyFiltersAndSort(resetPage = true) {")
old_func_end = content.find("// =========================================================================", old_func_start)
if old_func_start == -1 or old_func_end == -1:
    print(f"Error finding JS function bounds: start={old_func_start}, end={old_func_end}")
    sys.exit(1)

NEW_JS_FILTER_FUNCS = """function applyFiltersAndSort(resetPage = true) {
      if (resetPage) currentPage = 1;
      let filtered = [...allProperties];

      // Corridor Filter (Paldi, SG Hwy, etc.)
      if (typeof activeCorridor !== 'undefined' && activeCorridor !== 'all') {
        filtered = filtered.filter(p => matchPropertyCorridor(p, activeCorridor));
      }

      // Search Query
      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        filtered = filtered.filter(p => {
          const di = p.deepIntelligence || {};
          const guarStr = ((p.guarantors || (di.borrowerProfile && di.borrowerProfile.guarantors) || []).map(g => g.name || '')).join(' ');
          const aoName = (p.authorisedOfficer && p.authorisedOfficer.name) || (di.authorisedOfficer && di.authorisedOfficer.name) || '';
          const text = (
            p.title + ' ' + (p.bank || '') + ' ' + (p.branch || '') + ' ' +
            (p.propertyAddress || '') + ' ' + (p.auctionId || '') + ' ' +
            (p.borrower || '') + ' ' + (p.description || '') + ' ' +
            (p.bankPropertyCode || di.bankPropertyCode || '') + ' ' +
            (p.loanCustomerId || di.loanCustomerId || '') + ' ' +
            (p.subDistrict || di.subDistrict || '') + ' ' +
            (p.tenureType || di.tenureType || '') + ' ' +
            guarStr + ' ' + aoName
          ).toLowerCase();
          return text.includes(q);
        });
      }

      // 1. City / Region Multi-Filter
      if (filterState.city && filterState.city !== 'all') {
        const c = filterState.city.toLowerCase();
        filtered = filtered.filter(p => {
          const combined = (
            (p.city || '') + ' ' + 
            (p.branch || '') + ' ' + 
            (p.propertyAddress || '') + ' ' + 
            (p.title || '') + ' ' + 
            (p.description || '')
          ).toLowerCase();
          return combined.includes(c);
        });
      }

      // 2. Auction Date / Timeline Filter
      if (filterState.auctionTimeline === 'days2') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 2;
        });
      } else if (filterState.auctionTimeline === 'days5') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 5;
        });
      } else if (filterState.auctionTimeline === 'days7') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 7;
        });
      } else if (filterState.auctionTimeline === 'days15') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 15;
        });
      } else if (filterState.auctionTimeline === 'days30') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 30;
        });
      } else if (filterState.auctionTimeline === 'custom') {
        if (filterState.customDateFrom) {
          const fromDate = new Date(filterState.customDateFrom);
          filtered = filtered.filter(p => {
            const d = parseCustomDate(p.auctionDate || p.auctionStartDate);
            return d && d >= fromDate;
          });
        }
        if (filterState.customDateTo) {
          const toDate = new Date(filterState.customDateTo);
          toDate.setHours(23, 59, 59, 999);
          filtered = filtered.filter(p => {
            const d = parseCustomDate(p.auctionDate || p.auctionStartDate);
            return d && d <= toDate;
          });
        }
      }

      // 3. Price Preset or Custom Min/Max Filter
      if (filterState.pricePreset === 'under20') {
        filtered = filtered.filter(p => {
          const price = parsePrice(p.reservePrice || p.priceText);
          return price > 0 && price <= 2000000;
        });
      } else if (filterState.pricePreset === '20to50') {
        filtered = filtered.filter(p => {
          const price = parsePrice(p.reservePrice || p.priceText);
          return price > 2000000 && price <= 5000000;
        });
      } else if (filterState.pricePreset === '50to100') {
        filtered = filtered.filter(p => {
          const price = parsePrice(p.reservePrice || p.priceText);
          return price > 5000000 && price <= 10000000;
        });
      } else if (filterState.pricePreset === '100to500') {
        filtered = filtered.filter(p => {
          const price = parsePrice(p.reservePrice || p.priceText);
          return price > 10000000 && price <= 50000000;
        });
      } else if (filterState.pricePreset === 'above500') {
        filtered = filtered.filter(p => parsePrice(p.reservePrice || p.priceText) > 50000000);
      } else if (filterState.pricePreset === 'custom') {
        if (filterState.minPrice !== null && !isNaN(filterState.minPrice)) {
          filtered = filtered.filter(p => parsePrice(p.reservePrice || p.priceText) >= filterState.minPrice);
        }
        if (filterState.maxPrice !== null && !isNaN(filterState.maxPrice)) {
          filtered = filtered.filter(p => parsePrice(p.reservePrice || p.priceText) <= filterState.maxPrice);
        }
      }

      // 4. Asset Category Multi-Filter
      if (filterState.category && filterState.category !== 'all') {
        if (filterState.category === 'residential') {
          filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'residential');
        } else if (filterState.category === 'commercial') {
          filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'commercial');
        } else if (filterState.category === 'industrial') {
          filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'industrial');
        } else if (filterState.category === 'land') {
          filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'land');
        }
      }

      // 5. Seller Bank Multi-Filter
      if (filterState.bank && filterState.bank !== 'all') {
        const b = filterState.bank.toLowerCase();
        filtered = filtered.filter(p => (p.bank || '').toLowerCase().includes(b));
      }

      // 6. Possession Multi-Filter
      if (filterState.possession === 'physical') {
        filtered = filtered.filter(p => (p.possessionType || '').toLowerCase().includes('physical'));
      } else if (filterState.possession === 'symbolic') {
        filtered = filtered.filter(p => !(p.possessionType || '').toLowerCase().includes('physical'));
      }

      // 7. Re-Auction Markdown Only
      if (filterState.reauctionOnly) {
        filtered = filtered.filter(p => (p.reAuctionCount && p.reAuctionCount > 1) || (p.markdownPercentage && p.markdownPercentage > 0));
      }

      // 8. Saved Only
      if (filterState.savedOnly) {
        const savedIds = getSavedPropertyIds();
        filtered = filtered.filter(p => savedIds.includes(String(p.auctionId)));
      }

      // 9. Due Diligence Facets
      if (filterState.dueDiligence.loan) {
        filtered = filtered.filter(p => p.isLoanAvailable !== false && (!p.deepIntelligence || !p.deepIntelligence.biddingMechanics || p.deepIntelligence.biddingMechanics.isBankLoanAvailable !== false));
      }
      if (filterState.dueDiligence.pdf) {
        filtered = filtered.filter(p => Boolean(p.statutoryNoticePdf || (p.deepIntelligence && p.deepIntelligence.allDocuments && p.deepIntelligence.allDocuments.some(d => (d.url || '').toLowerCase().endsWith('.pdf')))));
      }
      if (filterState.dueDiligence.discount20) {
        filtered = filtered.filter(p => (Number(p.discountPct) >= 20) || (p.deepIntelligence && p.deepIntelligence.valuationIntel && parseFloat(p.deepIntelligence.valuationIntel.estimatedDiscountPct) >= 20));
      }
      if (filterState.dueDiligence.guarantors) {
        filtered = filtered.filter(p => (p.guarantors && p.guarantors.length > 0) || (p.deepIntelligence && p.deepIntelligence.borrowerProfile && p.deepIntelligence.borrowerProfile.guarantors && p.deepIntelligence.borrowerProfile.guarantors.length > 0));
      }
      if (filterState.dueDiligence.video) {
        filtered = filtered.filter(p => (p.walkthroughVideos && p.walkthroughVideos.length > 0) || (p.deepIntelligence && p.deepIntelligence.walkthroughVideos && p.deepIntelligence.walkthroughVideos.length > 0));
      }

      // Sorting
      const sortSelectEl = document.getElementById('sortSelect');
      const sortMode = sortSelectEl ? sortSelectEl.value : 'featured';

      if (sortMode === 'date_asc') {
        filtered.sort((a, b) => {
          const da = parseCustomDate(a.auctionDate || a.auctionStartDate) || new Date(9999, 0, 1);
          const db = parseCustomDate(b.auctionDate || b.auctionStartDate) || new Date(9999, 0, 1);
          return da - db;
        });
      } else if (sortMode === 'price_asc') {
        filtered.sort((a, b) => parsePrice(a.reservePrice || a.priceText) - parsePrice(b.reservePrice || b.priceText));
      } else if (sortMode === 'price_desc') {
        filtered.sort((a, b) => parsePrice(b.reservePrice || b.priceText) - parsePrice(a.reservePrice || a.priceText));
      } else if (sortMode === 'discount_desc') {
        filtered.sort((a, b) => {
          const da = Number(a.discountPct) || (a.deepIntelligence && a.deepIntelligence.valuationIntel && parseFloat(a.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(a.markdownPercentage) || 0;
          const db = Number(b.discountPct) || (b.deepIntelligence && b.deepIntelligence.valuationIntel && parseFloat(b.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(b.markdownPercentage) || 0;
          return db - da;
        });
      } else {
        // Featured: Sort by image accuracy + AI Score + upcoming date
        filtered.sort((a, b) => {
          const sa = Number(a.imageAccuracyScore || 90);
          const sb = Number(b.imageAccuracyScore || 90);
          return sb - sa;
        });
      }

      filteredProperties = filtered;
      const countEl = document.getElementById('filterPropCount');
      if (countEl) countEl.textContent = `${filtered.length} Properties Found`;

      renderActiveFilterPills();
      renderCatalog();
      if (viewMode === 'map' && typeof renderLeafletMap === 'function') {
        renderLeafletMap(filteredProperties);
      }
      if (window.lucide) window.lucide.createIcons();
    }

    function handleDropdownFilter(type, val) {
      if (type === 'city') {
        filterState.city = val;
      } else if (type === 'auctionTimeline') {
        filterState.auctionTimeline = val;
        if (val === 'custom') {
          toggleCustomFilterDrawer(true);
        }
      } else if (type === 'price') {
        filterState.pricePreset = val;
        if (val === 'custom') {
          toggleCustomFilterDrawer(true);
        } else {
          filterState.minPrice = null;
          filterState.maxPrice = null;
        }
      } else if (type === 'category') {
        filterState.category = val;
      } else if (type === 'bank') {
        filterState.bank = val;
      }
      applyFiltersAndSort(true);
    }

    function toggleCustomFilterDrawer(show) {
      const drawer = document.getElementById('customFilterDrawer');
      if (!drawer) return;
      if (typeof show === 'boolean') {
        if (show) drawer.classList.remove('hidden');
        else drawer.classList.add('hidden');
      } else {
        drawer.classList.toggle('hidden');
      }
      if (!drawer.classList.contains('hidden') && window.lucide) {
        window.lucide.createIcons();
      }
    }

    function applyCustomRangeFilters() {
      const minLakh = parseFloat(document.getElementById('customMinPriceLakh').value);
      const maxLakh = parseFloat(document.getElementById('customMaxPriceLakh').value);
      const dFrom = document.getElementById('customDateFrom').value;
      const dTo = document.getElementById('customDateTo').value;

      if (!isNaN(minLakh) || !isNaN(maxLakh)) {
        filterState.pricePreset = 'custom';
        filterState.minPrice = !isNaN(minLakh) ? minLakh * 100000 : null;
        filterState.maxPrice = !isNaN(maxLakh) ? maxLakh * 100000 : null;
        const priceSelect = document.getElementById('filterPriceSelect');
        if (priceSelect) priceSelect.value = 'custom';
      }

      if (dFrom || dTo) {
        filterState.auctionTimeline = 'custom';
        filterState.customDateFrom = dFrom || null;
        filterState.customDateTo = dTo || null;
        const dateSelect = document.getElementById('filterAuctionDateSelect');
        if (dateSelect) dateSelect.value = 'custom';
      }

      toggleCustomFilterDrawer(false);
      applyFiltersAndSort(true);
    }

    function clearCustomRangeInputs() {
      const minEl = document.getElementById('customMinPriceLakh');
      const maxEl = document.getElementById('customMaxPriceLakh');
      const dFrom = document.getElementById('customDateFrom');
      const dTo = document.getElementById('customDateTo');
      if (minEl) minEl.value = '';
      if (maxEl) maxEl.value = '';
      if (dFrom) dFrom.value = '';
      if (dTo) dTo.value = '';
      filterState.minPrice = null;
      filterState.maxPrice = null;
      filterState.customDateFrom = null;
      filterState.customDateTo = null;
      if (filterState.pricePreset === 'custom') filterState.pricePreset = 'all';
      if (filterState.auctionTimeline === 'custom') filterState.auctionTimeline = 'all';
      const ps = document.getElementById('filterPriceSelect');
      if (ps && ps.value === 'custom') ps.value = 'all';
      const ds = document.getElementById('filterAuctionDateSelect');
      if (ds && ds.value === 'custom') ds.value = 'all';
      applyFiltersAndSort(true);
    }

    function removeFilterPill(key) {
      if (key === 'city') {
        filterState.city = 'all';
        const el = document.getElementById('filterCitySelect');
        if (el) el.value = 'all';
      } else if (key === 'auctionTimeline') {
        filterState.auctionTimeline = 'all';
        filterState.customDateFrom = null;
        filterState.customDateTo = null;
        const el = document.getElementById('filterAuctionDateSelect');
        if (el) el.value = 'all';
      } else if (key === 'price') {
        filterState.pricePreset = 'all';
        filterState.minPrice = null;
        filterState.maxPrice = null;
        const el = document.getElementById('filterPriceSelect');
        if (el) el.value = 'all';
      } else if (key === 'category') {
        filterState.category = 'all';
        const el = document.getElementById('filterCategorySelect');
        if (el) el.value = 'all';
      } else if (key === 'bank') {
        filterState.bank = 'all';
        const el = document.getElementById('filterBankSelect');
        if (el) el.value = 'all';
      } else if (key === 'possession') {
        filterState.possession = 'all';
      } else if (key === 'reauction') {
        filterState.reauctionOnly = false;
      } else if (key === 'saved') {
        filterState.savedOnly = false;
      } else if (filterState.dueDiligence && key in filterState.dueDiligence) {
        filterState.dueDiligence[key] = false;
      }
      applyFiltersAndSort(true);
    }

    function renderActiveFilterPills() {
      const bar = document.getElementById('activeFilterPillsBar');
      const container = document.getElementById('activeFilterPillsContainer');
      if (!bar || !container) return;

      const pills = [];

      if (filterState.city && filterState.city !== 'all') {
        pills.push({ key: 'city', label: `City: ${filterState.city}` });
      }
      if (filterState.auctionTimeline && filterState.auctionTimeline !== 'all') {
        const labels = {
          days2: '⚡ In 2 Days',
          days5: '⏱️ In 5 Days',
          days7: '📅 In 7 Days',
          days15: '🗓️ In 15 Days',
          days30: '📆 In 30 Days',
          custom: `Dates: ${filterState.customDateFrom || 'Start'} to ${filterState.customDateTo || 'End'}`
        };
        pills.push({ key: 'auctionTimeline', label: labels[filterState.auctionTimeline] || 'Auction Date' });
      }
      if (filterState.pricePreset && filterState.pricePreset !== 'all') {
        const pLabels = {
          under20: 'Under ₹20L',
          '20to50': '₹20L – ₹50L',
          '50to100': '₹50L – ₹1Cr',
          '100to500': '₹1Cr – ₹5Cr',
          above500: 'Above ₹5Cr',
          custom: `₹${filterState.minPrice ? (filterState.minPrice/100000)+'L' : '0'} – ₹${filterState.maxPrice ? (filterState.maxPrice/100000)+'L' : 'Max'}`
        };
        pills.push({ key: 'price', label: pLabels[filterState.pricePreset] || 'Price Range' });
      }
      if (filterState.category && filterState.category !== 'all') {
        pills.push({ key: 'category', label: `Type: ${filterState.category}` });
      }
      if (filterState.bank && filterState.bank !== 'all') {
        pills.push({ key: 'bank', label: `Bank: ${filterState.bank}` });
      }
      if (filterState.possession && filterState.possession !== 'all') {
        pills.push({ key: 'possession', label: `Possession: ${filterState.possession}` });
      }
      if (filterState.reauctionOnly) {
        pills.push({ key: 'reauction', label: 'Price Markdowns' });
      }
      if (filterState.savedOnly) {
        pills.push({ key: 'saved', label: 'Shortlisted' });
      }
      if (filterState.dueDiligence) {
        if (filterState.dueDiligence.loan) pills.push({ key: 'loan', label: 'Loan Eligible' });
        if (filterState.dueDiligence.pdf) pills.push({ key: 'pdf', label: 'Notice PDF' });
        if (filterState.dueDiligence.discount20) pills.push({ key: 'discount20', label: '20%+ Below Market' });
        if (filterState.dueDiligence.guarantors) pills.push({ key: 'guarantors', label: 'Co-Borrowers' });
        if (filterState.dueDiligence.video) pills.push({ key: 'video', label: 'Video Tour' });
      }

      if (pills.length === 0) {
        bar.classList.add('hidden');
        bar.classList.remove('flex');
        container.innerHTML = '';
        return;
      }

      bar.classList.remove('hidden');
      bar.classList.add('flex');
      container.innerHTML = pills.map(p => `
        <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[10px] font-bold bg-[#0A1628] text-[#F5EBD6] border border-[#C59235]/60 shadow-xs">
          <span>${p.label}</span>
          <button onclick="removeFilterPill('${p.key}')" class="text-[#D4AF37] hover:text-white transition cursor-pointer font-extrabold text-[11px] leading-none" title="Remove filter">&times;</button>
        </span>
      `).join('');
    }

    function resetAllFilters() {
      filterState = {
        city: 'all',
        auctionTimeline: 'all',
        customDateFrom: null,
        customDateTo: null,
        pricePreset: 'all',
        minPrice: null,
        maxPrice: null,
        category: 'all',
        bank: 'all',
        possession: 'all',
        reauctionOnly: false,
        savedOnly: false,
        dueDiligence: {
          loan: false,
          pdf: false,
          discount20: false,
          guarantors: false,
          video: false,
        }
      };
      activeFilter = 'all';
      searchQuery = '';
      const sInput = document.getElementById('searchInput');
      if (sInput) sInput.value = '';

      const citySel = document.getElementById('filterCitySelect');
      if (citySel) citySel.value = 'all';
      const dateSel = document.getElementById('filterAuctionDateSelect');
      if (dateSel) dateSel.value = 'all';
      const priceSel = document.getElementById('filterPriceSelect');
      if (priceSel) priceSel.value = 'all';
      const catSel = document.getElementById('filterCategorySelect');
      if (catSel) catSel.value = 'all';
      const bankSel = document.getElementById('filterBankSelect');
      if (bankSel) bankSel.value = 'all';

      clearCustomRangeInputs();

      // Update quick chips visual styling
      document.querySelectorAll('.filter-chip').forEach(btn => {
        if (btn.getAttribute('data-filter') === 'all') {
          btn.className = 'filter-chip px-3.5 py-1.5 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex-shrink-0';
        } else {
          btn.className = 'filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0';
        }
      });

      applyFiltersAndSort(true);
    }

    function setFilter(filterKey) {
      activeFilter = filterKey;

      if (filterKey === 'all') {
        filterState.auctionTimeline = 'all';
        filterState.possession = 'all';
        filterState.reauctionOnly = false;
        filterState.savedOnly = false;
        filterState.pricePreset = 'all';
        filterState.category = 'all';
        const dSel = document.getElementById('filterAuctionDateSelect');
        if (dSel) dSel.value = 'all';
        const pSel = document.getElementById('filterPriceSelect');
        if (pSel) pSel.value = 'all';
      } else if (filterKey === 'days2') {
        filterState.auctionTimeline = 'days2';
        const dSel = document.getElementById('filterAuctionDateSelect');
        if (dSel) dSel.value = 'days2';
      } else if (filterKey === 'days5') {
        filterState.auctionTimeline = 'days5';
        const dSel = document.getElementById('filterAuctionDateSelect');
        if (dSel) dSel.value = 'days5';
      } else if (filterKey === 'days7') {
        filterState.auctionTimeline = 'days7';
        const dSel = document.getElementById('filterAuctionDateSelect');
        if (dSel) dSel.value = 'days7';
      } else if (filterKey === 'physical') {
        filterState.possession = 'physical';
      } else if (filterKey === 'reauction') {
        filterState.reauctionOnly = !filterState.reauctionOnly;
      } else if (filterKey === 'under20') {
        filterState.pricePreset = 'under20';
        const pSel = document.getElementById('filterPriceSelect');
        if (pSel) pSel.value = 'under20';
      } else if (filterKey === 'saved') {
        filterState.savedOnly = !filterState.savedOnly;
      } else if (filterState.dueDiligence && filterKey in filterState.dueDiligence) {
        filterState.dueDiligence[filterKey] = !filterState.dueDiligence[filterKey];
      }

      document.querySelectorAll('.filter-chip').forEach(btn => {
        const f = btn.getAttribute('data-filter');
        let isActive = false;
        if (f === 'all' && activeFilter === 'all') isActive = true;
        else if (f === 'days2' && filterState.auctionTimeline === 'days2') isActive = true;
        else if (f === 'days5' && filterState.auctionTimeline === 'days5') isActive = true;
        else if (f === 'days7' && filterState.auctionTimeline === 'days7') isActive = true;
        else if (f === 'physical' && filterState.possession === 'physical') isActive = true;
        else if (f === 'reauction' && filterState.reauctionOnly) isActive = true;
        else if (f === 'under20' && filterState.pricePreset === 'under20') isActive = true;
        else if (f === 'saved' && filterState.savedOnly) isActive = true;
        else if (filterState.dueDiligence && f in filterState.dueDiligence && filterState.dueDiligence[f]) isActive = true;

        if (isActive) {
          btn.className = 'filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0 shadow-sm';
        } else {
          btn.className = 'filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FAF8F5] hover:bg-white text-[#0A1628] dark:bg-slate-800 dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0';
        }
      });

      applyFiltersAndSort(true);
    }

    let searchDebounceTimer = null;
    function handleSearch(val) {
      clearTimeout(searchDebounceTimer);
      searchDebounceTimer = setTimeout(() => {
        searchQuery = val.trim();
        applyFiltersAndSort(true);
      }, 180);
    }

    function handleSort() {
      applyFiltersAndSort(false);
    }

    function resetFilters() {
      resetAllFilters();
    }
"""

content = content[:old_func_start] + NEW_JS_FILTER_FUNCS + content[old_func_end:]
print("JavaScript state engine successfully injected.")

with open(INDEX_PATH, 'w', encoding='utf-8') as f:
    f.write(content)

print(f"Successfully updated {INDEX_PATH}")
