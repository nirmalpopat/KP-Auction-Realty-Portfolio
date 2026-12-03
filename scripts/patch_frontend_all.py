from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TARGETS = [
    PROJECT_ROOT / 'frontend' / 'public' / 'index.html',
    PROJECT_ROOT / 'public' / 'index.html',
    PROJECT_ROOT / 'index.html',
]

content = TARGETS[0].read_text(encoding='utf-8').replace('\r\n', '\n')

# 1. Mobile Header Responsiveness & Dynamic Live Badge
old_header = """<body class="flex flex-col font-sans antialiased transition-colors duration-300">

  <!-- TOP APP NAVBAR -->
  <header class="light-panel sticky top-0 z-30 border-b backdrop-blur-xl bg-white/95 dark:bg-slate-900/95 transition-colors duration-300">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex justify-between h-20 items-center gap-4">
        
        <!-- Logo & Brand Identity -->
        <div class="flex items-center gap-3.5">
          <div class="w-11 h-11 rounded-2xl bg-gradient-to-tr from-emerald-600 via-teal-600 to-emerald-500 flex items-center justify-center text-white shadow-lg shadow-emerald-600/20 ring-1 ring-emerald-500/30">
            <i data-lucide="building-2" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <span class="font-extrabold text-xl tracking-tight text-slate-900 dark:text-white">BankAuction<span class="text-emerald-600 dark:text-emerald-400">.AI</span></span>
              <span class="text-[11px] font-bold px-2.5 py-0.5 bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 rounded-full font-mono flex items-center gap-1.5 shadow-sm">
                <span class="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></span>
                102 Verified Live
              </span>
            </div>
            <p class="text-xs text-slate-500 dark:text-slate-400 font-medium">Ahmedabad SARFAESI &amp; DRT Asset Intelligence</p>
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
        <div class="flex items-center gap-2.5">
          <button onclick="toggleScraperConsole()" class="hidden sm:flex px-3.5 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 text-xs font-semibold border border-slate-200 dark:border-white/10 transition items-center gap-1.5 cursor-pointer">
            <i data-lucide="terminal" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
            <span>Engine</span>
          </button>

          <button onclick="toggleAiChat()" class="px-4 py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold text-xs transition shadow-md shadow-emerald-600/25 flex items-center gap-2 cursor-pointer transform hover:scale-[1.02]">
            <i data-lucide="sparkles" class="w-4 h-4"></i>
            <span>AI Advisor</span>
          </button>

          <button onclick="toggleTheme()" id="themeToggleBtn" class="p-2.5 rounded-xl border border-slate-200 dark:border-white/10 hover:border-emerald-500 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 transition cursor-pointer" title="Toggle Light / Dark Mode">
            <i data-lucide="moon" class="w-4 h-4 inline dark:hidden text-slate-600"></i>
            <i data-lucide="sun" class="w-4 h-4 hidden dark:inline text-amber-400"></i>
          </button>
        </div>

      </div>
    </div>
  </header>"""

new_header = """<body class="flex flex-col font-sans antialiased transition-colors duration-300 overflow-x-hidden">

  <!-- TOP APP NAVBAR -->
  <header class="light-panel sticky top-0 z-30 border-b backdrop-blur-xl bg-white/95 dark:bg-slate-900/95 transition-colors duration-300">
    <div class="max-w-7xl mx-auto px-3 sm:px-6 lg:px-8">
      <div class="flex justify-between h-16 sm:h-20 items-center gap-2 sm:gap-4">
        
        <!-- Logo & Brand Identity -->
        <div class="flex items-center gap-2.5 sm:gap-3.5 min-w-0">
          <div class="w-9 h-9 sm:w-11 sm:h-11 flex-shrink-0 rounded-2xl bg-gradient-to-tr from-emerald-600 via-teal-600 to-emerald-500 flex items-center justify-center text-white shadow-lg shadow-emerald-600/20 ring-1 ring-emerald-500/30">
            <i data-lucide="building-2" class="w-4 h-4 sm:w-5 sm:h-5"></i>
          </div>
          <div class="min-w-0">
            <div class="flex items-center gap-2">
              <span class="font-extrabold text-base sm:text-xl tracking-tight text-slate-900 dark:text-white truncate">BankAuction<span class="text-emerald-600 dark:text-emerald-400">.AI</span></span>
              <span class="hidden sm:inline-flex text-[11px] font-bold px-2.5 py-0.5 bg-emerald-50 text-emerald-700 dark:bg-emerald-950 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 rounded-full font-mono items-center gap-1.5 shadow-sm whitespace-nowrap">
                <span class="w-2 h-2 bg-emerald-500 rounded-full animate-pulse"></span>
                <span id="navLiveBadgeText">52 Verified Live</span>
              </span>
            </div>
            <p class="text-[10px] sm:text-xs text-slate-500 dark:text-slate-400 font-medium truncate">Ahmedabad SARFAESI &amp; DRT Asset Intelligence</p>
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
        <div class="flex items-center gap-1.5 sm:gap-2.5 flex-shrink-0">
          <button onclick="toggleScraperConsole()" class="hidden sm:flex px-3.5 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-300 text-xs font-semibold border border-slate-200 dark:border-white/10 transition items-center gap-1.5 cursor-pointer">
            <i data-lucide="terminal" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
            <span>Engine</span>
          </button>

          <button onclick="toggleAiChat()" class="px-3 py-2 sm:px-4 sm:py-2.5 rounded-xl bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-600 hover:from-emerald-500 hover:to-teal-500 text-white font-bold text-xs transition shadow-md shadow-emerald-600/25 flex items-center gap-1.5 sm:gap-2 cursor-pointer transform hover:scale-[1.02] whitespace-nowrap">
            <i data-lucide="sparkles" class="w-3.5 h-3.5 sm:w-4 sm:h-4"></i>
            <span>AI Advisor</span>
          </button>

          <button onclick="toggleTheme()" id="themeToggleBtn" class="p-2 sm:p-2.5 rounded-xl border border-slate-200 dark:border-white/10 hover:border-emerald-500 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 transition cursor-pointer" title="Toggle Light / Dark Mode">
            <i data-lucide="moon" class="w-4 h-4 inline dark:hidden text-slate-600"></i>
            <i data-lucide="sun" class="w-4 h-4 hidden dark:inline text-amber-400"></i>
          </button>
        </div>

      </div>
    </div>
  </header>"""

assert old_header in content, "old_header not found"
content = content.replace(old_header, new_header, 1)

# 2. Filter Tabs (Add Symbolic & Plots/Land + Dynamic All Count)
old_filters = """        <!-- Filter Tabs -->
        <div class="flex items-center gap-2 overflow-x-auto thumb-scroll pb-1 flex-1">
          <button onclick="setFilter('all')" data-filter="all" class="filter-chip px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer">
            All Properties (52)
          </button>
          <button onclick="setFilter('physical')" data-filter="physical" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🔑 Physical Possession
          </button>
          <button onclick="setFilter('under20')" data-filter="under20" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            💰 Under ₹20 Lakhs
          </button>
          <button onclick="setFilter('20to50')" data-filter="20to50" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏷️ ₹20L – ₹50 Lakhs
          </button>
          <button onclick="setFilter('above50')" data-filter="above50" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏛️ Above ₹50 Lakhs
          </button>
          <button onclick="setFilter('residential')" data-filter="residential" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏡 Residential Flats
          </button>
          <button onclick="setFilter('commercial')" data-filter="commercial" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏢 Commercial &amp; Offices
          </button>
        </div>"""

new_filters = """        <!-- Filter Tabs -->
        <div class="flex items-center gap-2 overflow-x-auto thumb-scroll pb-1 flex-1">
          <button onclick="setFilter('all')" data-filter="all" class="filter-chip px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer">
            All Properties (<span id="filterAllCount">52</span>)
          </button>
          <button onclick="setFilter('physical')" data-filter="physical" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🔑 Physical Possession
          </button>
          <button onclick="setFilter('symbolic')" data-filter="symbolic" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            📜 Symbolic Possession
          </button>
          <button onclick="setFilter('under20')" data-filter="under20" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            💰 Under ₹20 Lakhs
          </button>
          <button onclick="setFilter('20to50')" data-filter="20to50" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏷️ ₹20L – ₹50 Lakhs
          </button>
          <button onclick="setFilter('above50')" data-filter="above50" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏛️ Above ₹50 Lakhs
          </button>
          <button onclick="setFilter('residential')" data-filter="residential" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏡 Residential Flats
          </button>
          <button onclick="setFilter('commercial')" data-filter="commercial" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            🏢 Commercial &amp; Offices
          </button>
          <button onclick="setFilter('land')" data-filter="land" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            📐 Plots &amp; Land
          </button>
        </div>"""

assert old_filters in content, "old_filters not found"
content = content.replace(old_filters, new_filters, 1)

# 3. Fix empty src="" on modals & 102->52 in infinite scroll
content = content.replace('id="imageModalImg" src=""', 'id="imageModalImg" src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"')
content = content.replace('id="detailHeroImg" \n            src=""', 'id="detailHeroImg" \n            src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7"')
content = content.replace('<strong id="totalVisibleCount" class="text-emerald-600 dark:text-emerald-400 font-bold">102</strong>', '<strong id="totalVisibleCount" class="text-emerald-600 dark:text-emerald-400 font-bold">52</strong>')
content = content.replace('<span id="endCatalogText">All 102 properties loaded</span>', '<span id="endCatalogText">All 52 properties loaded</span>')

# 4. Update updateStats, applyFiltersAndSort, and setFilter
old_stats_and_filter = """    function updateStats(props) {
      document.getElementById('statTotalProps').textContent = `${props.length} Verified Live`;
      const physicalCount = props.filter(p => (p.possessionType || '').toLowerCase().includes('physical')).length;
      document.getElementById('statPhysical').textContent = `${physicalCount} Direct Bank Keys`;
      document.getElementById('propCountPill').textContent = `${props.length} Properties Found`;
    }

    function parsePrice(val) {
      if (!val) return 0;
      const clean = String(val).replace(/,/g, '').replace(/₹/g, '').trim();
      const match = clean.match(/(\\d+(\\.\\d+)?)/);
      if (match) {
        const num = parseFloat(match[1]);
        if (num < 1000) return num * 100000;
        return num;
      }
      return 0;
    }

    function applyFiltersAndSort(resetPage = true) {
      if (resetPage) currentPage = 1;
      let filtered = [...allProperties];

      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        filtered = filtered.filter(p => {
          const text = (p.title + ' ' + (p.bank || '') + ' ' + (p.propertyAddress || '') + ' ' + (p.auctionId || '') + ' ' + (p.borrower || '')).toLowerCase();
          return text.includes(q);
        });
      }

      if (activeFilter === 'physical') {
        filtered = filtered.filter(p => (p.possessionType || '').toLowerCase().includes('physical'));
      } else if (activeFilter === 'under20') {
        filtered = filtered.filter(p => parsePrice(p.reservePrice || p.priceText) <= 2000000 && parsePrice(p.reservePrice || p.priceText) > 0);
      } else if (activeFilter === '20to50') {
        filtered = filtered.filter(p => {
          const price = parsePrice(p.reservePrice || p.priceText);
          return price > 2000000 && price <= 5000000;
        });
      } else if (activeFilter === 'above50') {
        filtered = filtered.filter(p => parsePrice(p.reservePrice || p.priceText) > 5000000);
      } else if (activeFilter === 'residential') {
        filtered = filtered.filter(p => {
          const t = ((p.propertyType || '') + ' ' + p.title).toLowerCase();
          return t.includes('flat') || t.includes('house') || t.includes('residential');
        });
      } else if (activeFilter === 'commercial') {
        filtered = filtered.filter(p => {
          const t = ((p.propertyType || '') + ' ' + p.title).toLowerCase();
          return t.includes('office') || t.includes('commercial') || t.includes('shop');
        });
      }"""

new_stats_and_filter = """    function formatAuctionDate(d) {
      if (!d) return 'Scheduled';
      const s = String(d).trim();
      if (/^\\d{4}-\\d{2}-\\d{2}T/.test(s)) {
        const parts = s.slice(0, 10).split('-');
        return `${parts[2]}-${parts[1]}-${parts[0]}`;
      }
      return s;
    }

    function updateStats(props) {
      document.getElementById('statTotalProps').textContent = `${props.length} Verified Live`;
      const navBadge = document.getElementById('navLiveBadgeText');
      if (navBadge) navBadge.textContent = `${props.length} Verified Live`;
      const filterAll = document.getElementById('filterAllCount');
      if (filterAll) filterAll.textContent = String(props.length);
      const physicalCount = props.filter(p => (p.possessionType || '').toLowerCase().includes('physical')).length;
      document.getElementById('statPhysical').textContent = `${physicalCount} Direct Bank Keys`;
      document.getElementById('propCountPill').textContent = `${props.length} Properties Found`;
    }

    function parsePrice(val) {
      if (!val) return 0;
      const clean = String(val).replace(/,/g, '').replace(/₹/g, '').trim();
      const match = clean.match(/(\\d+(\\.\\d+)?)/);
      if (match) {
        const num = parseFloat(match[1]);
        if (num < 1000) return num * 100000;
        return num;
      }
      return 0;
    }

    function applyFiltersAndSort(resetPage = true) {
      if (resetPage) currentPage = 1;
      let filtered = [...allProperties];

      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        filtered = filtered.filter(p => {
          const text = (p.title + ' ' + (p.bank || '') + ' ' + (p.branch || '') + ' ' + (p.propertyAddress || '') + ' ' + (p.auctionId || '') + ' ' + (p.borrower || '') + ' ' + (p.description || '')).toLowerCase();
          return text.includes(q);
        });
      }

      if (activeFilter === 'physical') {
        filtered = filtered.filter(p => (p.possessionType || '').toLowerCase().includes('physical'));
      } else if (activeFilter === 'symbolic') {
        filtered = filtered.filter(p => !(p.possessionType || '').toLowerCase().includes('physical'));
      } else if (activeFilter === 'under20') {
        filtered = filtered.filter(p => parsePrice(p.reservePrice || p.priceText) <= 2000000 && parsePrice(p.reservePrice || p.priceText) > 0);
      } else if (activeFilter === '20to50') {
        filtered = filtered.filter(p => {
          const price = parsePrice(p.reservePrice || p.priceText);
          return price > 2000000 && price <= 5000000;
        });
      } else if (activeFilter === 'above50') {
        filtered = filtered.filter(p => parsePrice(p.reservePrice || p.priceText) > 5000000);
      } else if (activeFilter === 'residential') {
        filtered = filtered.filter(p => {
          const cat = (p.assetCategory || '').toLowerCase();
          if (cat === 'residential') return true;
          if (cat === 'commercial' || cat === 'industrial' || cat === 'land') return false;
          const t = (p.title || '').toLowerCase();
          return t.includes('flat') || t.includes('house') || t.includes('apartment');
        });
      } else if (activeFilter === 'commercial') {
        filtered = filtered.filter(p => {
          const cat = (p.assetCategory || '').toLowerCase();
          if (cat === 'commercial' || cat === 'industrial') return true;
          if (cat === 'residential' || cat === 'land') return false;
          const t = (p.title || '').toLowerCase();
          return t.includes('office') || t.includes('commercial') || t.includes('shop') || t.includes('shed');
        });
      } else if (activeFilter === 'land') {
        filtered = filtered.filter(p => {
          const cat = (p.assetCategory || '').toLowerCase();
          if (cat === 'land') return true;
          const t = (p.title || '').toLowerCase();
          return (t.includes('plot') || t.includes('land')) && !t.includes('building');
        });
      }"""

assert old_stats_and_filter in content, "old_stats_and_filter not found"
content = content.replace(old_stats_and_filter, new_stats_and_filter, 1)

# Also update propCountPill when filtering
old_feed_call = """      filteredProperties = filtered;
      const container = document.getElementById('cardsContainer');"""
new_feed_call = """      filteredProperties = filtered;
      const countPill = document.getElementById('propCountPill');
      if (countPill) countPill.textContent = `${filteredProperties.length} Properties Found`;
      if (typeof currentViewMode !== 'undefined' && currentViewMode === 'map') {
        initOrUpdateLeafletMap();
      }
      const container = document.getElementById('cardsContainer');"""
assert old_feed_call in content, "old_feed_call not found"
content = content.replace(old_feed_call, new_feed_call, 1)

# Update setFilter dark mode classes
old_set_filter = """    function setFilter(filterKey) {
      activeFilter = filterKey;
      document.querySelectorAll('.filter-chip').forEach(btn => {
        if (btn.getAttribute('data-filter') === filterKey) {
          btn.className = 'filter-chip px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer';
        } else {
          btn.className = 'filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5';
        }
      });
      applyFiltersAndSort(true);
    }"""

new_set_filter = """    function setFilter(filterKey) {
      activeFilter = filterKey;
      document.querySelectorAll('.filter-chip').forEach(btn => {
        if (btn.getAttribute('data-filter') === filterKey) {
          btn.className = 'filter-chip px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer flex items-center gap-1.5';
        } else {
          btn.className = 'filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5';
        }
      });
      applyFiltersAndSort(true);
    }"""
assert old_set_filter in content, "old_set_filter not found"
content = content.replace(old_set_filter, new_set_filter, 1)

# 5. Dark Mode + Card ID + Formatted Date in renderCards
old_card_template = """        return `
          <div class="prop-card rounded-2xl overflow-hidden flex flex-col justify-between group">
            <div>
              
              <!-- MEDIA HEADER -->
              <div id="mediaBox_${p.auctionId}" class="relative h-60 w-full overflow-hidden bg-slate-900 cursor-pointer select-none" onclick="openGalleryModal('${p.auctionId}', 0)">
                <img 
                  id="heroImg_${p.auctionId}" 
                  src="${mainPhoto}" 
                  alt="${p.title}" 
                  class="w-full h-full ${mainPhoto.includes('notice_') || mainPhoto.includes('/notices/') ? 'object-contain bg-slate-950' : 'object-cover object-center'} group-hover:scale-105 transition-transform duration-500" 
                  loading="lazy"
                />
                <div class="absolute inset-0 bg-gradient-to-t from-black/85 via-transparent to-transparent pointer-events-none"></div>

                <!-- Possession Badge -->
                <div class="absolute top-3 left-3">
                  <span class="px-2.5 py-1 text-[11px] font-bold rounded-lg border backdrop-blur-md shadow-sm ${posClass} flex items-center gap-1.5">
                    <i data-lucide="${isPhysical ? 'key' : 'shield-alert'}" class="w-3.5 h-3.5"></i>
                    ${posText}
                  </span>
                </div>

                <!-- Auction ID Badge -->
                <div class="absolute top-3 right-3">
                  <a href="${p.detailUrl}" target="_blank" onclick="event.stopPropagation()" class="px-2.5 py-1 bg-white/95 hover:bg-white text-slate-800 hover:text-emerald-700 border border-slate-200 rounded-lg text-xs font-mono font-bold shadow-sm backdrop-blur-md transition flex items-center gap-1">
                    <span>#${p.auctionId}</span>
                    <i data-lucide="external-link" class="w-3 h-3"></i>
                  </a>
                </div>

                <!-- Bottom Document Type Label & Photo Counter -->
                <div class="absolute bottom-2.5 left-3 right-3 flex items-center justify-between text-[11px] text-white pointer-events-none">
                  <span id="cardBadge_${p.auctionId}" class="px-2.5 py-0.5 rounded-full border text-[10px] font-bold backdrop-blur-md ${badgeInfo.class}">
                    ${hasCameraPhotos ? `📷 ${photos.length} Verified Photos` : badgeInfo.label}
                  </span>
                  <span id="photoBadge_${p.auctionId}" class="font-mono bg-black/70 px-2 py-0.5 rounded backdrop-blur-md text-[10px]">
                    1 of ${photos.length}
                  </span>
                </div>
              </div>

              <!-- PHOTO THUMBNAIL RIBBON ON CARD -->
              <div class="px-3 pt-2 pb-1.5 bg-slate-50 border-b border-slate-200 flex items-center gap-2 overflow-x-auto thumb-scroll">
                ${photos.slice(0, 5).map((ph, pIdx) => {
                  let shortLabel = 'Notice';
                  if (ph.includes('cadastral')) shortLabel = 'Map';
                  else if (ph.includes('blueprint')) shortLabel = 'Plan';
                  else if (isPhoto(ph)) shortLabel = `Photo ${pIdx+1}`;
                  
                  return `
                    <button onclick="switchCardPhoto('${p.auctionId}', '${ph}', ${pIdx}, ${photos.length}, event)" class="flex-shrink-0 flex flex-col items-center group/btn cursor-pointer">
                      <div class="w-13 h-9 rounded-md overflow-hidden border border-slate-200 hover:border-emerald-500 focus:border-emerald-500 bg-slate-900 transition shadow-sm">
                        <img src="${ph}" alt="thumb" class="w-full h-full object-cover" />
                      </div>
                      <span class="text-[9px] text-slate-500 font-semibold mt-0.5">${shortLabel}</span>
                    </button>
                  `;
                }).join("")}
                ${photos.length > 5 ? `
                  <button onclick="openGalleryModal('${p.auctionId}', 5)" class="flex-shrink-0 text-[10px] font-mono font-bold text-emerald-700 bg-emerald-50 border border-emerald-200 px-2 py-2 rounded-md hover:bg-emerald-100 transition">
                    +${photos.length - 5}
                  </button>
                ` : ''}
              </div>

              <!-- CARD BODY -->
              <div class="p-5 space-y-4">
                
                <!-- Day 2 SARFAESI Calculators (Jantri Tax Gap & 24h Capital Flow) -->
                <div class="flex flex-wrap items-center gap-1.5 mb-2">
                  ${p.jantriAnalysis && p.jantriAnalysis.taxGapRiskLevel ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold ${p.jantriAnalysis.taxLiabilityTriggered ? 'bg-amber-100 text-amber-800 border border-amber-300' : 'bg-emerald-50 text-emerald-800 border border-emerald-300'}" title="${p.jantriAnalysis.advisoryNote || ''}">
                      <i data-lucide="scale" class="w-3 h-3"></i>
                      <span>${p.jantriAnalysis.taxGapRiskLevel}</span>
                    </span>
                  ` : ''}
                  ${p.capitalFlow && p.capitalFlow.day1Mandatory25 ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-blue-50 text-blue-800 border border-blue-200 font-mono" title="${p.capitalFlow.summary || ''}">
                      <i data-lucide="clock" class="w-3 h-3"></i>
                      <span>Day-1 25%: ${p.capitalFlow.day1Mandatory25}</span>
                    </span>
                  ` : ''}
                </div>

                <!-- Price & EMD -->
                <div class="flex items-baseline justify-between border-b border-slate-100 pb-3">
                  <div>
                    <div class="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Reserve Price</div>
                    <div class="text-2xl font-black text-slate-900 font-mono tracking-tight">
                      ${p.reservePrice || p.priceText || 'Price on Application'}
                    </div>
                  </div>
                  <div class="text-right">
                    <div class="text-[10px] text-slate-400 font-medium">EMD (10%)</div>
                    <div class="text-xs font-bold text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-lg font-mono inline-block">
                      ${p.emdAmount || '10% Required'}
                    </div>
                  </div>
                </div>

                <!-- Title & Location -->
                <div>
                  <h3 class="font-bold text-base text-slate-900 line-clamp-2 leading-snug group-hover:text-emerald-700 transition" title="${p.title}">
                    ${p.title}
                  </h3>
                  <div class="flex items-center gap-1.5 text-xs text-slate-500 mt-1">
                    <i data-lucide="map-pin" class="w-3.5 h-3.5 text-emerald-600 flex-shrink-0"></i>
                    <span class="truncate">${p.propertyAddress || 'Ahmedabad, Gujarat'}</span>
                  </div>
                </div>

                <!-- Bank & Date -->
                <div class="grid grid-cols-2 gap-2 text-[11px] light-subbox p-2.5 rounded-xl border border-slate-100">
                  <div>
                    <span class="text-slate-400 block text-[10px]">Seller Bank</span>
                    <strong class="font-semibold text-slate-800 truncate block" title="${p.bank}">${p.bank}</strong>
                  </div>
                  <div>
                    <span class="text-slate-400 block text-[10px]">Auction Date</span>
                    <strong class="text-amber-700 font-mono font-semibold block truncate">${p.auctionDate || 'Scheduled'}</strong>
                  </div>
                </div>

                <!-- AI Due Diligence Box -->
                <div class="rounded-xl p-3.5 bg-emerald-50/70 border border-emerald-200/80 space-y-2">
                  <div class="flex items-center justify-between">
                    <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-800 flex items-center gap-1">
                      <i data-lucide="sparkles" class="w-3.5 h-3.5 text-emerald-600"></i> AI Due Diligence
                    </span>
                    <span class="px-2 py-0.5 rounded-full text-[11px] font-mono font-bold bg-white text-emerald-800 border border-emerald-300 shadow-sm">
                      ⭐ ${ai.investmentScore}
                    </span>
                  </div>

                  <div class="flex items-start gap-1.5 text-[11px] text-slate-700">
                    <i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-600 flex-shrink-0 mt-0.5"></i>
                    <span class="line-clamp-2">${ai.advantages[0] || 'Verified high liquidity asset.'}</span>
                  </div>

                  <div class="flex items-start gap-1.5 text-[11px] text-slate-600">
                    <i data-lucide="alert-triangle" class="w-3.5 h-3.5 text-amber-600 flex-shrink-0 mt-0.5"></i>
                    <span class="line-clamp-2">${ai.disadvantages[0] || 'Inspect society maintenance dues.'}</span>
                  </div>
                </div>

              </div>
            </div>

            <!-- CARD FOOTER ACTIONS -->
            <div class="p-4 bg-slate-50/80 border-t border-slate-100 flex items-center gap-2">
              ${phone ? `
                <a href="tel:${phone}" class="flex-1 py-2.5 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-1.5 transition shadow-sm">
                  <i data-lucide="phone" class="w-3.5 h-3.5"></i>
                  <span>Call Officer</span>
                </a>
              ` : `
                <button onclick="openDetailModal('${p.auctionId}')" class="flex-1 py-2.5 px-3 bg-slate-200 hover:bg-slate-300 text-slate-800 font-semibold rounded-xl text-xs flex items-center justify-center gap-1.5 transition cursor-pointer">
                  <i data-lucide="file-text" class="w-3.5 h-3.5"></i>
                  <span>View Details</span>
                </button>
              `}

              <button onclick="openWhatsAppModal('${phone}', '${p.title.replace(/'/g, "\\\\'")}', '${p.auctionId}', '${p.reservePrice || p.priceText}')" class="py-2.5 px-3 bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300 rounded-xl text-xs font-bold flex items-center gap-1.5 transition cursor-pointer shadow-sm" title="WhatsApp Inquiry">
                <i data-lucide="message-square" class="w-3.5 h-3.5 text-emerald-600"></i>
                <span class="hidden sm:inline">WhatsApp</span>
              </button>

              <button onclick="openDetailModal('${p.auctionId}')" class="p-2.5 bg-white hover:bg-slate-100 rounded-xl border border-slate-200 transition cursor-pointer shadow-sm" title="Open Full Legal Due Diligence Report">
                <i data-lucide="clipboard-check" class="w-4 h-4 text-emerald-600"></i>
              </button>
            </div>

          </div>
        `;"""

new_card_template = """        return `
          <div id="prop-card-${p.auctionId}" class="prop-card rounded-2xl overflow-hidden flex flex-col justify-between group">
            <div>
              
              <!-- MEDIA HEADER -->
              <div id="mediaBox_${p.auctionId}" class="relative h-60 w-full overflow-hidden bg-slate-900 cursor-pointer select-none" onclick="openGalleryModal('${p.auctionId}', 0)">
                <img 
                  id="heroImg_${p.auctionId}" 
                  src="${mainPhoto}" 
                  alt="${p.title}" 
                  class="w-full h-full ${mainPhoto.includes('notice_') || mainPhoto.includes('/notices/') ? 'object-contain bg-slate-950' : 'object-cover object-center'} group-hover:scale-105 transition-transform duration-500" 
                  loading="lazy"
                />
                <div class="absolute inset-0 bg-gradient-to-t from-black/85 via-transparent to-transparent pointer-events-none"></div>

                <!-- Possession Badge -->
                <div class="absolute top-3 left-3">
                  <span class="px-2.5 py-1 text-[11px] font-bold rounded-lg border backdrop-blur-md shadow-sm ${posClass} flex items-center gap-1.5">
                    <i data-lucide="${isPhysical ? 'key' : 'shield-alert'}" class="w-3.5 h-3.5"></i>
                    ${posText}
                  </span>
                </div>

                <!-- Auction ID Badge -->
                <div class="absolute top-3 right-3">
                  <a href="${p.detailUrl}" target="_blank" onclick="event.stopPropagation()" class="px-2.5 py-1 bg-white/95 hover:bg-white text-slate-800 hover:text-emerald-700 border border-slate-200 rounded-lg text-xs font-mono font-bold shadow-sm backdrop-blur-md transition flex items-center gap-1">
                    <span>#${p.auctionId}</span>
                    <i data-lucide="external-link" class="w-3 h-3"></i>
                  </a>
                </div>

                <!-- Bottom Document Type Label & Photo Counter -->
                <div class="absolute bottom-2.5 left-3 right-3 flex items-center justify-between text-[11px] text-white pointer-events-none">
                  <span id="cardBadge_${p.auctionId}" class="px-2.5 py-0.5 rounded-full border text-[10px] font-bold backdrop-blur-md ${badgeInfo.class}">
                    ${hasCameraPhotos ? `📷 ${photos.length} Verified Photos` : badgeInfo.label}
                  </span>
                  <span id="photoBadge_${p.auctionId}" class="font-mono bg-black/70 px-2 py-0.5 rounded backdrop-blur-md text-[10px]">
                    1 of ${photos.length}
                  </span>
                </div>
              </div>

              <!-- PHOTO THUMBNAIL RIBBON ON CARD -->
              <div class="px-3 pt-2 pb-1.5 bg-slate-50 dark:bg-slate-900/90 border-b border-slate-200 dark:border-white/10 flex items-center gap-2 overflow-x-auto thumb-scroll">
                ${photos.slice(0, 5).map((ph, pIdx) => {
                  let shortLabel = 'Notice';
                  if (ph.includes('cadastral')) shortLabel = 'Map';
                  else if (ph.includes('blueprint')) shortLabel = 'Plan';
                  else if (isPhoto(ph)) shortLabel = `Photo ${pIdx+1}`;
                  
                  return `
                    <button onclick="switchCardPhoto('${p.auctionId}', '${ph}', ${pIdx}, ${photos.length}, event)" class="flex-shrink-0 flex flex-col items-center group/btn cursor-pointer">
                      <div class="w-13 h-9 rounded-md overflow-hidden border border-slate-200 dark:border-white/15 hover:border-emerald-500 focus:border-emerald-500 bg-slate-900 transition shadow-sm">
                        <img src="${ph}" alt="thumb" class="w-full h-full object-cover" />
                      </div>
                      <span class="text-[9px] text-slate-500 dark:text-slate-400 font-semibold mt-0.5">${shortLabel}</span>
                    </button>
                  `;
                }).join("")}
                ${photos.length > 5 ? `
                  <button onclick="openGalleryModal('${p.auctionId}', 5)" class="flex-shrink-0 text-[10px] font-mono font-bold text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-2 py-2 rounded-md hover:bg-emerald-100 transition">
                    +${photos.length - 5}
                  </button>
                ` : ''}
              </div>

              <!-- CARD BODY -->
              <div class="p-5 space-y-4">
                
                <!-- Day 2 SARFAESI Calculators (Jantri Tax Gap & 24h Capital Flow) -->
                <div class="flex flex-wrap items-center gap-1.5 mb-2">
                  ${p.jantriAnalysis && p.jantriAnalysis.taxGapRiskLevel ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold ${p.jantriAnalysis.taxLiabilityTriggered ? 'bg-amber-100 dark:bg-amber-950/70 text-amber-800 dark:text-amber-300 border border-amber-300 dark:border-amber-700' : 'bg-emerald-50 dark:bg-emerald-950/70 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700'}" title="${p.jantriAnalysis.advisoryNote || ''}">
                      <i data-lucide="scale" class="w-3 h-3"></i>
                      <span>${p.jantriAnalysis.taxGapRiskLevel}</span>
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
                    <div class="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Reserve Price</div>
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
                </div>

                <!-- Title & Location -->
                <div>
                  <h3 class="font-bold text-base text-slate-900 dark:text-white line-clamp-2 leading-snug group-hover:text-emerald-700 dark:group-hover:text-emerald-400 transition" title="${p.title}">
                    ${p.title}
                  </h3>
                  <div class="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400 mt-1">
                    <i data-lucide="map-pin" class="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400 flex-shrink-0"></i>
                    <span class="truncate">${p.branch || p.propertyAddress || 'Ahmedabad, Gujarat'}</span>
                  </div>
                </div>

                <!-- Bank & Date -->
                <div class="grid grid-cols-2 gap-2 text-[11px] light-subbox p-2.5 rounded-xl border border-slate-100 dark:border-white/10">
                  <div>
                    <span class="text-slate-400 block text-[10px]">Seller Bank</span>
                    <strong class="font-semibold text-slate-800 dark:text-slate-200 truncate block" title="${p.bank}">${p.bank}</strong>
                  </div>
                  <div>
                    <span class="text-slate-400 block text-[10px]">Auction Date</span>
                    <strong class="text-amber-700 dark:text-amber-400 font-mono font-semibold block truncate">${formatAuctionDate(p.auctionDate)}</strong>
                  </div>
                </div>

                <!-- AI Due Diligence Box -->
                <div class="rounded-xl p-3.5 bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200/80 dark:border-emerald-500/30 space-y-2">
                  <div class="flex items-center justify-between">
                    <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-800 dark:text-emerald-300 flex items-center gap-1">
                      <i data-lucide="sparkles" class="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400"></i> AI Due Diligence
                    </span>
                    <span class="px-2 py-0.5 rounded-full text-[11px] font-mono font-bold bg-white dark:bg-slate-900 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 shadow-sm">
                      ⭐ ${ai.investmentScore}
                    </span>
                  </div>

                  <div class="flex items-start gap-1.5 text-[11px] text-slate-700 dark:text-slate-300">
                    <i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400 flex-shrink-0 mt-0.5"></i>
                    <span class="line-clamp-2">${ai.advantages[0] || 'Verified high liquidity asset.'}</span>
                  </div>

                  <div class="flex items-start gap-1.5 text-[11px] text-slate-600 dark:text-slate-400">
                    <i data-lucide="alert-triangle" class="w-3.5 h-3.5 text-amber-600 dark:text-amber-400 flex-shrink-0 mt-0.5"></i>
                    <span class="line-clamp-2">${ai.disadvantages[0] || 'Inspect society maintenance dues.'}</span>
                  </div>
                </div>

              </div>
            </div>

            <!-- CARD FOOTER ACTIONS -->
            <div class="p-4 bg-slate-50/80 dark:bg-slate-900/80 border-t border-slate-100 dark:border-white/10 flex items-center gap-2">
              ${phone ? `
                <a href="tel:${phone}" class="flex-1 py-2.5 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-1.5 transition shadow-sm">
                  <i data-lucide="phone" class="w-3.5 h-3.5"></i>
                  <span>Call Officer</span>
                </a>
              ` : `
                <button onclick="openDetailModal('${p.auctionId}')" class="flex-1 py-2.5 px-3 bg-slate-200 dark:bg-slate-800 hover:bg-slate-300 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 font-semibold rounded-xl text-xs flex items-center justify-center gap-1.5 transition cursor-pointer">
                  <i data-lucide="file-text" class="w-3.5 h-3.5"></i>
                  <span>View Details</span>
                </button>
              `}

              <button onclick="openWhatsAppModal('${phone}', '${p.title.replace(/'/g, "\\\\'")}', '${p.auctionId}', '${p.reservePrice || p.priceText}')" class="py-2.5 px-3 bg-emerald-50 dark:bg-emerald-950/60 hover:bg-emerald-100 dark:hover:bg-emerald-900/60 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 rounded-xl text-xs font-bold flex items-center gap-1.5 transition cursor-pointer shadow-sm" title="WhatsApp Inquiry">
                <i data-lucide="message-square" class="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400"></i>
                <span class="hidden sm:inline">WhatsApp</span>
              </button>

              <button onclick="openDetailModal('${p.auctionId}')" class="p-2.5 bg-white dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 rounded-xl border border-slate-200 dark:border-white/10 transition cursor-pointer shadow-sm" title="Open Full Legal Due Diligence Report">
                <i data-lucide="clipboard-check" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
              </button>
            </div>

          </div>
        `;"""

assert old_card_template in content, "old_card_template not found"
content = content.replace(old_card_template, new_card_template, 1)

# 6. Update openDetailModal to use p.jantriAnalysis, p.capitalFlow, and p.possessionTimeline from Django API
old_detail_calc = """      document.getElementById('modalDate').textContent = p.auctionDate || 'Scheduled';

      // Populate Day-2 Calculators (Jantri Gap, 24h Capital Flow, Possession Timeline)
      const rawPrice = parsePrice(p.reservePrice || p.priceText);
      const isPhys = (p.possessionType || '').toLowerCase().includes('physical');
      const fmtINR = (v) => '₹' + Math.round(v).toLocaleString('en-IN');
      const day1El = document.getElementById('modalDay1Amount');
      const day15El = document.getElementById('modalDay15Amount');
      if (day1El) day1El.textContent = rawPrice > 0 ? fmtINR(rawPrice * 0.25) : '25% of Bid';
      if (day15El) day15El.textContent = rawPrice > 0 ? fmtINR(rawPrice * 0.75) : '75% of Bid';

      const jantriValEl = document.getElementById('modalJantriValue');
      const jantriBenchEl = document.getElementById('modalJantriBenchmark');
      const jantriNoteEl = document.getElementById('modalJantriNote');
      const jantriBadgeEl = document.getElementById('modalJantriBadge');
      if (jantriValEl && rawPrice > 0) {
        const estJantri = rawPrice * (isPhys ? 1.18 : 1.28);
        jantriValEl.textContent = fmtINR(estJantri);
        if (jantriBenchEl) jantriBenchEl.textContent = isPhys ? '₹42,500/sq.m' : '₹38,000/sq.m';
        if (jantriBadgeEl) jantriBadgeEl.textContent = isPhys ? 'Safe Zone' : 'Check Sec 56(2)(x)';
        if (jantriNoteEl) jantriNoteEl.textContent = isPhys
          ? ' statutory bank auction price within safe circle-rate corridor.'
          : ' 28% distress discount; verify Sec 56(2)(x) circle-rate gap with CA.';
      }

      const courtBadgeEl = document.getElementById('modalCourtBadge');
      const handoverEl = document.getElementById('modalHandoverDays');
      const evictionEl = document.getElementById('modalEvictionCost');
      const possVerdictEl = document.getElementById('modalPossessionVerdict');
      if (courtBadgeEl) courtBadgeEl.textContent = isPhys ? 'Sec 14 Executed' : 'Sec 13(4) Notice';
      if (handoverEl) handoverEl.textContent = isPhys ? 'Immediate (0-15 Days)' : '6-14 Months (CMM)';"""

new_detail_calc = """      document.getElementById('modalDate').textContent = formatAuctionDate(p.auctionDate);

      // Populate Day-2 Calculators using Django API enriched objects with math fallback
      const rawPrice = parsePrice(p.reservePrice || p.priceText);
      const isPhys = (p.possessionType || '').toLowerCase().includes('physical');
      const fmtINR = (v) => '₹' + Math.round(v).toLocaleString('en-IN');
      const cap = p.capitalFlow || {};
      const jan = p.jantriAnalysis || {};
      const pos = p.possessionTimeline || {};

      const day1El = document.getElementById('modalDay1Amount');
      const day15El = document.getElementById('modalDay15Amount');
      if (day1El) day1El.textContent = cap.day1Mandatory25 || (rawPrice > 0 ? fmtINR(rawPrice * 0.25) : '25% of Bid');
      if (day15El) day15El.textContent = cap.day15FinalBalance75 || (rawPrice > 0 ? fmtINR(rawPrice * 0.75) : '75% of Bid');

      const jantriValEl = document.getElementById('modalJantriValue');
      const jantriBenchEl = document.getElementById('modalJantriBenchmark');
      const jantriNoteEl = document.getElementById('modalJantriNote');
      const jantriBadgeEl = document.getElementById('modalJantriBadge');
      if (jantriValEl) {
        const estJantri = rawPrice * (isPhys ? 1.18 : 1.28);
        jantriValEl.textContent = jan.estimatedJantriValue || (rawPrice > 0 ? fmtINR(estJantri) : 'On Valuation');
        if (jantriBenchEl) jantriBenchEl.textContent = jan.jantriRatePerSqm || (isPhys ? '₹45,000/sq.m' : '₹38,000/sq.m');
        if (jantriBadgeEl) jantriBadgeEl.textContent = jan.taxLiabilityTriggered ? 'Check Sec 56(2)(x)' : 'Safe Zone';
        if (jantriNoteEl) jantriNoteEl.textContent = jan.advisoryNote || (isPhys
          ? 'Statutory bank auction price within safe circle-rate corridor.'
          : 'Distress discount; verify Sec 56(2)(x) circle-rate gap with CA.');
      }

      const courtBadgeEl = document.getElementById('modalCourtBadge');
      const handoverEl = document.getElementById('modalHandoverDays');
      const evictionEl = document.getElementById('modalEvictionCost');
      const possVerdictEl = document.getElementById('modalPossessionVerdict');
      if (courtBadgeEl) courtBadgeEl.textContent = isPhys ? 'Sec 14 Executed' : 'Sec 13(4) Notice';
      if (handoverEl) handoverEl.textContent = pos.estimatedHandoverDays || (isPhys ? 'Immediate (0-15 Days)' : '6-14 Months (CMM)');"""

assert old_detail_calc in content, "old_detail_calc not found"
content = content.replace(old_detail_calc, new_detail_calc, 1)

# 7. Fix Chatbot 102->52 count, Dark Mode in Chat Bubbles, and scrollToProperty
old_chat_block = """    function initAiChat() {
      addChatMessage({
        role: 'assistant',
        text: '👋 **Welcome to the Bank Auction AI Advisor!**\\n\\nI can search across all **102 verified auction properties (50+ Physical Possession)** in Ahmedabad by **budget**, **micro-market (Paldi, Vatva, Naroda, Nikol)**, or **possession status**.\\n\\nAsk me anything or tap the prompt chips above!'
      });
    }"""

new_chat_block = """    function initAiChat() {
      const totalCount = allProperties.length || 52;
      addChatMessage({
        role: 'assistant',
        text: `👋 **Welcome to the Bank Auction AI Advisor!**\\n\\nI can search across all **${totalCount} verified eAuction properties** in Ahmedabad by **budget**, **micro-market (Paldi, Vatva, Naroda, Nikol, Sanand)**, or **possession status (Physical vs Symbolic)**.\\n\\nAsk me anything or tap the prompt chips above!`
      });
    }"""
assert old_chat_block in content, "old_chat_block not found"
content = content.replace(old_chat_block, new_chat_block, 1)

content = content.replace('<span>Searching 102 verified auction properties...</span>', '<span>Searching 52 verified auction properties...</span>')

old_scroll_fn = """    function scrollToProperty(auctionId) {
      if (!auctionId) return;
      const targetId = String(auctionId).trim();

      // 1. Locate property in allProperties
      const propIndexInAll = allProperties.findIndex(p => String(p.auctionId) === targetId);
      if (propIndexInAll === -1) {
        console.warn('Property not found in allProperties:', targetId);
        return;
      }

      // 2. Check if currently filtered out by user filter or search query
      let propIndexInFiltered = filteredProperties.findIndex(p => String(p.auctionId) === targetId);
      if (propIndexInFiltered === -1) {
        // Reset filters & clear search so this property is visible in current catalog
        searchQuery = '';
        const searchInput = document.getElementById('globalSearchInput');
        if (searchInput) searchInput.value = '';
        activeFilter = 'all';
        document.querySelectorAll('.filter-chip').forEach(btn => {
          if (btn.getAttribute('data-filter') === 'all') {
            btn.className = 'filter-chip px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer';
          } else {
            btn.className = 'filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 border border-slate-200 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5';
          }
        });
        filteredProperties = [...allProperties];
        propIndexInFiltered = propIndexInAll;
      }

      // 3. Ensure visibleCount is expanded to include this property in the DOM
      if (propIndexInFiltered >= visibleCount) {
        visibleCount = Math.min(filteredProperties.length, propIndexInFiltered + 10);
        renderCards(filteredProperties.slice(0, visibleCount), false);
        updateFeedStatus();
      }

      // 4. On mobile/small screens, close or minimize the chat window so the card is visible
      if (window.innerWidth < 768 && isChatOpen) {
        toggleAiChat();
      }

      // 5. Scroll smoothly to center and highlight with a prominent ring and glow
      setTimeout(() => {
        const cards = document.querySelectorAll('#cardsContainer .prop-card');
        let matchedCard = null;
        for (let card of cards) {
          if (card.textContent.includes('#' + targetId) || card.textContent.includes(targetId)) {
            matchedCard = card;
            break;
          }
        }
        if (matchedCard) {
          matchedCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
          matchedCard.classList.add('ring-4', 'ring-emerald-500', 'shadow-2xl');
          setTimeout(() => {
            matchedCard.classList.remove('ring-4', 'ring-emerald-500', 'shadow-2xl');
          }, 4000);
        }
      }, 250);
    }"""

new_scroll_fn = """    function scrollToProperty(auctionId) {
      if (!auctionId) return;
      const targetId = String(auctionId).trim();

      // Switch to Grid view if currently on GIS Map view
      if (typeof currentViewMode !== 'undefined' && currentViewMode === 'map') {
        setViewMode('grid');
      }

      // 1. Locate property in allProperties
      const propIndexInAll = allProperties.findIndex(p => String(p.auctionId) === targetId);
      if (propIndexInAll === -1) {
        console.warn('Property not found in allProperties:', targetId);
        return;
      }

      // 2. Check if currently filtered out by user filter or search query
      let propIndexInFiltered = filteredProperties.findIndex(p => String(p.auctionId) === targetId);
      if (propIndexInFiltered === -1) {
        searchQuery = '';
        const searchInput = document.getElementById('searchInput') || document.getElementById('globalSearchInput');
        if (searchInput) searchInput.value = '';
        activeFilter = 'all';
        document.querySelectorAll('.filter-chip').forEach(btn => {
          if (btn.getAttribute('data-filter') === 'all') {
            btn.className = 'filter-chip px-4 py-2 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer flex items-center gap-1.5';
          } else {
            btn.className = 'filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-slate-50 hover:bg-slate-100 text-slate-700 dark:bg-slate-800 dark:text-slate-200 border border-slate-200 dark:border-white/10 hover:border-emerald-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5';
          }
        });
        filteredProperties = [...allProperties];
        propIndexInFiltered = propIndexInAll;
        visibleCount = Math.min(filteredProperties.length, Math.max(visibleCount, propIndexInFiltered + 6));
        renderCards(filteredProperties.slice(0, visibleCount), false);
        updateFeedStatus();
      } else if (propIndexInFiltered >= visibleCount) {
        // 3. Expand visibleCount to include this property in the DOM
        visibleCount = Math.min(filteredProperties.length, propIndexInFiltered + 6);
        renderCards(filteredProperties.slice(0, visibleCount), false);
        updateFeedStatus();
      }

      // 4. Scroll smoothly to center and highlight with a prominent ring and glow
      setTimeout(() => {
        let matchedCard = document.getElementById(`prop-card-${targetId}`);
        if (!matchedCard) {
          const cards = document.querySelectorAll('#cardsContainer .prop-card');
          for (let card of cards) {
            if (card.textContent.includes('#' + targetId)) {
              matchedCard = card;
              break;
            }
          }
        }
        if (matchedCard) {
          // If chat window is open on mobile OR overlaps the card's column on desktop, close chat drawer so card is unobstructed
          const chatWin = document.getElementById('aiChatWindow');
          if (isChatOpen && chatWin) {
            const cardRect = matchedCard.getBoundingClientRect();
            const chatRect = chatWin.getBoundingClientRect();
            const overlapsHorizontally = cardRect.right > chatRect.left - 16;
            if (window.innerWidth < 1024 || overlapsHorizontally) {
              toggleAiChat();
            }
          }
          matchedCard.scrollIntoView({ behavior: 'smooth', block: 'center' });
          matchedCard.classList.add('ring-4', 'ring-emerald-500', 'shadow-2xl');
          setTimeout(() => {
            matchedCard.classList.remove('ring-4', 'ring-emerald-500', 'shadow-2xl');
          }, 4000);
        }
      }, 150);
    }"""

assert old_scroll_fn in content, "old_scroll_fn not found"
content = content.replace(old_scroll_fn, new_scroll_fn, 1)

for target in TARGETS:
    if target.parent.exists():
        target.write_text(content, encoding='utf-8')
        print(f"Updated {target}")
