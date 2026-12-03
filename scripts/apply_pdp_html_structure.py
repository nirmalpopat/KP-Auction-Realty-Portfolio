import os
import re

INDEX_FILE = r"E:\Projects\Bank Auction\index.html"
FRONTEND_INDEX_FILE = r"E:\Projects\Bank Auction\frontend\public\index.html"

with open(INDEX_FILE, 'r', encoding='utf-8') as f:
    html = f.read()

# 1. Add extra styles for PDP, animations, toast, and print styles
extra_styles = """
    @keyframes fadeIn {
      from { opacity: 0; transform: translateY(6px); }
      to { opacity: 1; transform: translateY(0); }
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
"""

if '.animate-fadeIn' not in html:
    html = html.replace('</style>', extra_styles + '\n  </style>', 1)
    print("Added extra CSS styles.")

# 2. Add Saved Button to Top Header
saved_header_btn = """
          <!-- Shortlist / Saved Button -->
          <button onclick="filterBySaved()" id="navSavedBtn" class="px-2.5 sm:px-3.5 py-2 sm:py-2.5 rounded-xl border border-slate-200 dark:border-white/10 hover:border-rose-400 bg-slate-50 hover:bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-sm" title="View Saved / Shortlisted Properties">
            <i data-lucide="heart" class="w-4 h-4 text-rose-500 fill-rose-500/20"></i>
            <span class="hidden sm:inline">Saved</span>
            <span id="navSavedCount" class="px-1.5 py-0.5 rounded-full bg-rose-500 text-white text-[10px] font-mono font-bold leading-none">0</span>
          </button>
"""

if 'id="navSavedBtn"' not in html:
    html = html.replace('<button onclick="toggleScraperConsole()"', saved_header_btn + '\n          <button onclick="toggleScraperConsole()"', 1)
    print("Added Saved button to top header.")

# 3. Add Saved filter chip in Filter bar
saved_filter_chip = """
          <button onclick="setFilter('saved')" data-filter="saved" class="filter-chip px-3.5 py-2 rounded-xl text-xs font-semibold bg-rose-50 hover:bg-rose-100 text-rose-700 dark:bg-rose-950/60 dark:text-rose-300 border border-rose-200 dark:border-rose-800/60 hover:border-rose-400 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
            ❤️ Saved (<span id="filterSavedCount">0</span>)
          </button>
"""

if 'data-filter="saved"' not in html:
    html = html.replace('<button onclick="setFilter(\'land\')"', saved_filter_chip + '\n          <button onclick="setFilter(\'land\')"', 1)
    print("Added Saved filter chip.")

# 4. Wrap Catalog inside #catalogViewSection
if 'id="catalogViewSection"' not in html:
    hero_needle = '<!-- HERO INTRO -->'
    html = html.replace(hero_needle, '<div id="catalogViewSection" class="space-y-6">\n\n    ' + hero_needle, 1)
    
    # Close #catalogViewSection right before </main>
    # Note: No Results State is the last element before </main>
    no_results_close = """    </div>

  </main>"""
    replacement_close = """    </div>
    </div>
    <!-- /catalogViewSection -->

    <!-- ========================================================================= -->
    <!-- DEDICATED FULL PROPERTY DETAIL VIEW (PDP)                                -->
    <!-- Modeled after 99acres, Magicbricks, Housing.com, and IBAPI.               -->
    <!-- ========================================================================= -->
    <div id="propertyDetailViewSection" class="hidden space-y-6 animate-fadeIn pb-16">
      
      <!-- STICKY TOP ACTION & BREADCRUMB BAR -->
      <div class="light-panel sticky top-16 sm:top-20 z-20 rounded-2xl p-4 sm:p-5 flex flex-wrap items-center justify-between gap-4 border border-slate-200 dark:border-white/10 backdrop-blur-xl bg-white/95 dark:bg-slate-900/95 shadow-md">
        <div class="flex items-center gap-3 min-w-0">
          <button onclick="closePropertyDetail()" class="p-2 sm:px-3 sm:py-2 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-xs font-bold transition flex items-center gap-2 cursor-pointer shadow-sm">
            <i data-lucide="arrow-left" class="w-4 h-4"></i>
            <span class="hidden sm:inline">Back to Listings</span>
          </button>
          <div class="h-6 w-px bg-slate-200 dark:bg-white/10 hidden sm:block"></div>
          <div class="min-w-0">
            <!-- Breadcrumbs -->
            <div class="flex items-center gap-1.5 text-[11px] text-slate-500 dark:text-slate-400 truncate">
              <span class="hover:text-emerald-600 cursor-pointer" onclick="closePropertyDetail()">Auctions</span>
              <span>/</span>
              <span>Ahmedabad</span>
              <span>/</span>
              <span id="pdpBreadcrumbLocality" class="font-medium text-slate-700 dark:text-slate-300">Paldi</span>
              <span>/</span>
              <span id="pdpBreadcrumbCategory" class="text-slate-500">Residential</span>
              <span>/</span>
              <span id="pdpBreadcrumbId" class="font-mono text-emerald-600 font-bold">#891198</span>
            </div>
            <h1 id="pdpHeaderTitle" class="text-base sm:text-lg font-black text-slate-900 dark:text-white truncate max-w-xl mt-0.5">
              Property Title Loading...
            </h1>
          </div>
        </div>

        <!-- Sticky Header Action Buttons -->
        <div class="flex items-center gap-2 flex-shrink-0">
          <button id="pdpBookmarkBtn" onclick="toggleCurrentBookmark()" class="p-2 sm:px-3.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-rose-400 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer shadow-sm">
            <i id="pdpBookmarkIcon" data-lucide="heart" class="w-4 h-4 text-slate-400"></i>
            <span id="pdpBookmarkLabel" class="hidden sm:inline">Shortlist</span>
          </button>

          <button onclick="shareCurrentProperty()" class="p-2 sm:px-3.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-emerald-500 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer shadow-sm" title="Share Listing">
            <i data-lucide="share-2" class="w-4 h-4 text-emerald-600"></i>
            <span class="hidden sm:inline">Share</span>
          </button>

          <button onclick="window.print()" class="p-2 sm:px-3.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:bg-slate-100 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer shadow-sm" title="Print Property Dossier">
            <i data-lucide="printer" class="w-4 h-4 text-blue-600"></i>
            <span class="hidden sm:inline">Print</span>
          </button>

          <a id="pdpTopPortalLink" href="#" target="_blank" class="px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold flex items-center gap-1.5 transition shadow-sm cursor-pointer">
            <span>Official Portal</span>
            <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
          </a>
        </div>
      </div>

      <!-- RE-AUCTION PRICE MARKDOWN BANNER -->
      <div id="pdpReAuctionBanner" class="hidden p-4 rounded-2xl bg-gradient-to-r from-rose-50 via-amber-50 to-orange-50 dark:from-rose-950/40 dark:via-amber-950/30 dark:to-orange-950/30 border border-rose-300 dark:border-rose-800 shadow-sm flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-rose-500 text-white flex items-center justify-center font-bold text-lg shadow-sm flex-shrink-0">
            🔥
          </div>
          <div>
            <div id="pdpReAuctionTitle" class="font-bold text-rose-900 dark:text-rose-200 text-sm">2nd Re-Auction Opportunity (-15% Markdown)</div>
            <div id="pdpReAuctionDesc" class="text-xs text-slate-600 dark:text-slate-400 mt-0.5">Reserve price reduced under SARFAESI Rule 9(1) from ₹95.12L to ₹78.00L.</div>
          </div>
        </div>
        <div class="flex items-center gap-2 self-start sm:self-auto">
          <span id="pdpReAuctionBadge" class="px-3 py-1 rounded-xl bg-rose-600 text-white font-mono font-bold text-xs shadow-sm">
            SAVE 15%
          </span>
        </div>
      </div>

      <!-- MAIN 2-COLUMN ASYMMETRICAL GRID (68% Content / 32% Sticky Action Sidebar) -->
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        
        <!-- LEFT COLUMN (8 COLS ON LG) -->
        <div class="lg:col-span-8 space-y-6">

          <!-- 1. MULTI-MEDIA & DOCUMENT SHOWCASE -->
          <div class="light-panel rounded-2xl overflow-hidden shadow-sm p-4 sm:p-5 space-y-4">
            
            <!-- Category Tabs -->
            <div class="flex items-center justify-between gap-2 border-b border-slate-100 dark:border-white/10 pb-3 overflow-x-auto thumb-scroll">
              <div class="flex items-center gap-1.5 flex-nowrap" id="pdpGalleryTabs">
                <button onclick="setPdpGalleryFilter('all')" data-tab="all" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer">
                  🖼️ All Media (<span id="pdpTabCountAll">6</span>)
                </button>
                <button onclick="setPdpGalleryFilter('photos')" data-tab="photos" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  📷 Surveyor Photos (<span id="pdpTabCountPhotos">5</span>)
                </button>
                <button onclick="setPdpGalleryFilter('notice')" data-tab="notice" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  📜 Bank Notice (<span id="pdpTabCountNotice">1</span>)
                </button>
                <button onclick="setPdpGalleryFilter('map')" data-tab="map" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  🗺️ Cadastral Map (<span id="pdpTabCountMap">1</span>)
                </button>
                <button onclick="setPdpGalleryFilter('blueprint')" data-tab="blueprint" class="pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer">
                  📐 Blueprint (<span id="pdpTabCountBlueprint">1</span>)
                </button>
              </div>

              <button onclick="openPdpFullscreen()" class="px-3 py-1.5 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 flex-shrink-0 transition cursor-pointer" title="Expand Fullscreen Lightbox">
                <i data-lucide="maximize-2" class="w-3.5 h-3.5"></i>
                <span class="hidden sm:inline">Fullscreen</span>
              </button>
            </div>

            <!-- Hero Image Frame -->
            <div class="relative h-72 sm:h-[440px] w-full rounded-2xl overflow-hidden bg-slate-950 shadow-inner group select-none flex items-center justify-center">
              <img 
                id="pdpHeroImage" 
                src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" 
                alt="Property view" 
                class="w-full h-full object-contain transition-transform duration-500 cursor-pointer"
                onclick="openPdpFullscreen()"
              />
              <div class="absolute inset-0 bg-gradient-to-t from-black/80 via-transparent to-black/20 pointer-events-none"></div>

              <!-- Top Overlay Badges -->
              <div class="absolute top-3.5 left-3.5 flex items-center gap-2">
                <span id="pdpHeroBadgePossession" class="px-2.5 py-1 text-[11px] font-bold rounded-xl border backdrop-blur-md shadow-sm bg-emerald-50 text-emerald-800 border-emerald-300 flex items-center gap-1.5">
                  <i data-lucide="key" class="w-3.5 h-3.5"></i>
                  <span>Physical Possession</span>
                </span>
                <span id="pdpHeroBadgeType" class="px-2.5 py-1 text-[11px] font-bold rounded-xl border backdrop-blur-md shadow-sm bg-black/60 text-white border-white/20">
                  Verified Photo
                </span>
              </div>

              <!-- Navigation Arrows -->
              <button onclick="prevPdpPhoto()" class="absolute left-3 top-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-white/90 hover:bg-white text-slate-900 flex items-center justify-center transition backdrop-blur-sm cursor-pointer shadow-lg transform hover:scale-105" title="Previous Media">
                <i data-lucide="chevron-left" class="w-5 h-5"></i>
              </button>
              <button onclick="nextPdpPhoto()" class="absolute right-3 top-1/2 -translate-y-1/2 w-10 h-10 rounded-full bg-white/90 hover:bg-white text-slate-900 flex items-center justify-center transition backdrop-blur-sm cursor-pointer shadow-lg transform hover:scale-105" title="Next Media">
                <i data-lucide="chevron-right" class="w-5 h-5"></i>
              </button>

              <!-- Bottom Counter & Caption -->
              <div class="absolute bottom-3.5 left-3.5 right-3.5 flex items-center justify-between text-white text-xs pointer-events-none">
                <span id="pdpHeroCaption" class="font-medium text-slate-200 text-xs truncate max-w-[70%] drop-shadow">
                  Main Elevation & Road Approach
                </span>
                <span id="pdpHeroCounter" class="px-3 py-1 rounded-full bg-black/70 font-mono text-[11px] border border-white/10 shadow-sm">
                  1 of 6
                </span>
              </div>
            </div>

            <!-- Thumbnail Ribbon -->
            <div id="pdpThumbRibbon" class="flex items-center gap-2.5 overflow-x-auto pt-1 pb-1.5 thumb-scroll">
              <!-- Injected dynamically via updatePdpGallery() -->
            </div>
          </div>

          <!-- 2. EXECUTIVE PROPERTY SNAPSHOT MATRIX (6 KEY ATTRIBUTES) -->
          <div class="grid grid-cols-2 sm:grid-cols-3 gap-3.5">
            
            <div class="light-panel p-4 rounded-2xl space-y-1 border border-slate-200 dark:border-white/10 shadow-xs">
              <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Reserve Price</span>
              <div id="pdpKeyPrice" class="text-xl sm:text-2xl font-black text-emerald-700 dark:text-emerald-400 font-mono tracking-tight">₹78.00 Lakhs</div>
              <div id="pdpKeyRate" class="text-[11px] text-slate-500 dark:text-slate-400 font-mono">₹3,550 / sq.ft</div>
              <span id="pdpKeyDiscountBadge" class="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                22% Below Market
              </span>
            </div>

            <div class="light-panel p-4 rounded-2xl space-y-1 border border-slate-200 dark:border-white/10 shadow-xs">
              <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">10% EMD Required</span>
              <div id="pdpKeyEmd" class="text-lg sm:text-xl font-bold text-amber-700 dark:text-amber-400 font-mono">₹7.80 Lakhs</div>
              <div id="pdpKeyEmdDeadline" class="text-[11px] text-slate-500 dark:text-slate-400 font-mono truncate">By 30-Nov 5:00 PM</div>
              <span class="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-amber-100 text-amber-800 dark:bg-amber-950 dark:text-amber-300">
                Statutory Deposit
              </span>
            </div>

            <div class="light-panel p-4 rounded-2xl space-y-1 border border-slate-200 dark:border-white/10 shadow-xs">
              <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Area &amp; Dimensions</span>
              <div id="pdpKeyArea" class="text-base sm:text-lg font-bold text-slate-900 dark:text-white">204.11 sq.m</div>
              <div id="pdpKeyAreaSqft" class="text-[11px] text-slate-500 dark:text-slate-400 font-mono">2,197 sq.ft (Built-Up)</div>
              <span class="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-blue-100 text-blue-800 dark:bg-blue-950 dark:text-blue-300">
                Super Built-up
              </span>
            </div>

            <div class="light-panel p-4 rounded-2xl space-y-1 border border-slate-200 dark:border-white/10 shadow-xs">
              <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Asset Classification</span>
              <div id="pdpKeyCategory" class="text-base sm:text-lg font-bold text-slate-900 dark:text-white truncate">Commercial</div>
              <div id="pdpKeyPropertyType" class="text-[11px] text-slate-500 dark:text-slate-400 truncate">Office with Cellar</div>
              <span class="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-purple-100 text-purple-800 dark:bg-purple-950 dark:text-purple-300">
                Freehold Asset
              </span>
            </div>

            <div class="light-panel p-4 rounded-2xl space-y-1 border border-slate-200 dark:border-white/10 shadow-xs">
              <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Possession Nature</span>
              <div id="pdpKeyPossession" class="text-base sm:text-lg font-bold text-emerald-700 dark:text-emerald-400">Physical</div>
              <div id="pdpKeyHandover" class="text-[11px] text-slate-500 dark:text-slate-400">Bank Keys in Custody</div>
              <span class="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                0-15 Days Handover
              </span>
            </div>

            <div class="light-panel p-4 rounded-2xl space-y-1 border border-slate-200 dark:border-white/10 shadow-xs">
              <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Auction Bidding Date</span>
              <div id="pdpKeyAuctionDate" class="text-base sm:text-lg font-bold text-slate-900 dark:text-white font-mono">01-Dec-2026</div>
              <div id="pdpKeyAuctionTime" class="text-[11px] text-slate-500 dark:text-slate-400 font-mono">04:00 PM - 05:00 PM</div>
              <span class="inline-block px-2 py-0.5 rounded text-[10px] font-bold bg-slate-100 text-slate-800 dark:bg-slate-800 dark:text-slate-200">
                5-Min Extensions
              </span>
            </div>

          </div>

          <!-- 3. LIVE AUCTION TIMETABLE & URGENT COUNTDOWN BANNER -->
          <div class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm bg-gradient-to-r from-emerald-50/40 via-teal-50/20 to-white dark:from-emerald-950/20 dark:via-slate-900 dark:to-slate-900">
            <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400 flex items-center gap-1.5">
                  <i data-lucide="clock" class="w-3.5 h-3.5"></i>
                  Statutory Auction Timeline
                </span>
                <h3 class="text-base font-bold text-slate-900 dark:text-white mt-0.5">Live Bidding &amp; EMD Submission Window</h3>
              </div>
              <div id="pdpCountdownBox" class="flex items-center gap-2 bg-white dark:bg-slate-900 p-2 rounded-xl border border-slate-200 dark:border-white/10 shadow-xs">
                <span class="text-[11px] text-slate-500 font-mono">Auction In:</span>
                <span id="pdpCountdownTimer" class="font-mono font-black text-sm text-emerald-700 dark:text-emerald-400">Calculating...</span>
              </div>
            </div>

            <!-- Milestone Progress Pipeline -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs pt-1">
              <div class="p-2.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-white/5 space-y-0.5">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">1. Notice Published</span>
                <span class="font-bold text-slate-800 dark:text-slate-200">SARFAESI R-8(6)</span>
                <div class="text-[10px] text-emerald-600 font-semibold">✓ Gazette Active</div>
              </div>
              <div class="p-2.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-white/5 space-y-0.5">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">2. EMD Deadline</span>
                <span id="pdpTimelineEmd" class="font-bold text-amber-700 dark:text-amber-400 font-mono">30-Nov 5PM</span>
                <div class="text-[10px] text-amber-600 font-semibold">10% Wire Required</div>
              </div>
              <div class="p-2.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-white/5 space-y-0.5">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">3. Live E-Auction</span>
                <span id="pdpTimelineAuction" class="font-bold text-emerald-700 dark:text-emerald-400 font-mono">01-Dec 4PM</span>
                <div class="text-[10px] text-emerald-600 font-semibold">MSTC / Baanknet</div>
              </div>
              <div class="p-2.5 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-white/5 space-y-0.5">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">4. Sale Certificate</span>
                <span class="font-bold text-slate-800 dark:text-slate-200">Day 15</span>
                <div class="text-[10px] text-slate-500">Post Balance 75%</div>
              </div>
            </div>
          </div>

          <!-- IN-PAGE JUMP NAVIGATION BAR -->
          <div class="flex items-center gap-1.5 overflow-x-auto thumb-scroll p-1.5 bg-slate-100 dark:bg-slate-800/80 rounded-2xl border border-slate-200 dark:border-white/10">
            <button onclick="jumpToPdpSection('pdpSecOverview')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              Overview
            </button>
            <button onclick="jumpToPdpSection('pdpSecBoundaries')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              Boundaries
            </button>
            <button onclick="jumpToPdpSection('pdpSecDueDiligence')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              SARFAESI Audit
            </button>
            <button onclick="jumpToPdpSection('pdpSecJantri')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              Jantri &amp; Costs
            </button>
            <button onclick="jumpToPdpSection('pdpSecBiddingSim')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              Bid Simulator
            </button>
            <button onclick="jumpToPdpSection('pdpSecMap')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              GIS Location
            </button>
            <button onclick="jumpToPdpSection('pdpSecNotice')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              Statutory Notice
            </button>
            <button onclick="jumpToPdpSection('pdpSecGuide')" class="px-3 py-1.5 rounded-xl text-xs font-semibold hover:bg-white dark:hover:bg-slate-900 text-slate-700 dark:text-slate-200 transition cursor-pointer">
              Bidder Checklist
            </button>
          </div>

          <!-- 4. SECTION: DETAILED DESCRIPTION & ARCHITECTURAL SPECIFICATIONS -->
          <div id="pdpSecOverview" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                <i data-lucide="file-text" class="w-4 h-4 text-emerald-600"></i>
                Official Statutory Property Description
              </h3>
              <span class="text-[10px] font-mono text-slate-500">SARFAESI Schedule &quot;A&quot;</span>
            </div>

            <div class="prose dark:prose-invert max-w-none text-xs leading-relaxed text-slate-700 dark:text-slate-300 bg-slate-50 dark:bg-slate-950 p-4 rounded-xl border border-slate-200 dark:border-white/5 font-sans" id="pdpFullDescription">
              Loading official property schedule and description...
            </div>

            <!-- Architectural Specs Grid -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs pt-1">
              <div class="bg-slate-50 dark:bg-slate-950 p-3 rounded-xl border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">Facing / Vastu</span>
                <strong id="pdpSpecFacing" class="text-slate-800 dark:text-slate-200">East Facing</strong>
              </div>
              <div class="bg-slate-50 dark:bg-slate-950 p-3 rounded-xl border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">Floor Level</span>
                <strong id="pdpSpecFloor" class="text-slate-800 dark:text-slate-200">Ground + Cellar</strong>
              </div>
              <div class="bg-slate-50 dark:bg-slate-950 p-3 rounded-xl border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">Construction Age</span>
                <strong id="pdpSpecAge" class="text-slate-800 dark:text-slate-200">8-12 Years Est.</strong>
              </div>
              <div class="bg-slate-50 dark:bg-slate-950 p-3 rounded-xl border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">Parking &amp; Margin</span>
                <strong id="pdpSpecParking" class="text-slate-800 dark:text-slate-200">Allotted Covered</strong>
              </div>
            </div>
          </div>

          <!-- 5. SECTION: STATUTORY 4-QUADRANT BOUNDARIES & AMC AUDIT -->
          <div id="pdpSecBoundaries" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="compass" class="w-4 h-4 text-emerald-600"></i>
                  Statutory 4-Quadrant Boundaries &amp; AMC Demarcation
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Essential title clarity under Rule 8(6) of Security Interest Enforcement Rules, 2002</p>
              </div>
              <span class="text-[10px] font-mono text-emerald-700 bg-emerald-50 dark:bg-emerald-950 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800">
                Demarcated
              </span>
            </div>

            <!-- 4-Quadrant Visual Grid -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3.5">
              
              <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-2">
                <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Physical Boundaries</span>
                <div class="grid grid-cols-2 gap-2.5 text-xs">
                  <div class="p-2 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-400 text-[10px] block">⬆️ North</span>
                    <strong id="pdpBoundNorth" class="text-slate-800 dark:text-slate-200 truncate block">24m Main TP Road</strong>
                  </div>
                  <div class="p-2 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-400 text-[10px] block">⬇️ South</span>
                    <strong id="pdpBoundSouth" class="text-slate-800 dark:text-slate-200 truncate block">Adjacent Sub-Plot</strong>
                  </div>
                  <div class="p-2 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-400 text-[10px] block">➡️ East</span>
                    <strong id="pdpBoundEast" class="text-slate-800 dark:text-slate-200 truncate block">Building Margin</strong>
                  </div>
                  <div class="p-2 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-400 text-[10px] block">⬅️ West</span>
                    <strong id="pdpBoundWest" class="text-slate-800 dark:text-slate-200 truncate block">Common Staircase</strong>
                  </div>
                </div>
                <div class="text-[11px] font-mono text-slate-500 pt-1 border-t border-slate-200 dark:border-white/5 truncate" id="pdpTpsFpSurvey">
                  TPS-43 | FP-12 | Survey No. 45/A
                </div>
              </div>

              <!-- AMC & Utility Encumbrances -->
              <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-2">
                <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">AMC Municipal &amp; Utility Encumbrances</span>
                <div class="space-y-1.5 text-xs">
                  <div class="flex items-center justify-between p-1.5 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-500">AMC Tenement:</span>
                    <strong id="pdpAmcTenement" class="font-mono text-slate-800 dark:text-slate-200">01-04-12-8921-001</strong>
                  </div>
                  <div class="flex items-center justify-between p-1.5 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-500">AMC Tax Status:</span>
                    <strong id="pdpAmcTaxStatus" class="text-emerald-700 dark:text-emerald-400">🟢 Clear / No Dues</strong>
                  </div>
                  <div class="flex items-center justify-between p-1.5 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-500">Electricity (Torrent/UGVCL):</span>
                    <strong id="pdpElecStatus" class="text-emerald-700 dark:text-emerald-400">🟢 Active Power Meter</strong>
                  </div>
                  <div class="flex items-center justify-between p-1.5 rounded-lg bg-white dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-slate-500">Society NOC:</span>
                    <strong id="pdpSocNoc" class="text-slate-800 dark:text-slate-200">Required Post-Auction</strong>
                  </div>
                </div>
              </div>

            </div>
          </div>

          <!-- 6. SECTION: SARFAESI & DRT LEGAL DUE DILIGENCE BAROMETER -->
          <div id="pdpSecDueDiligence" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="shield-check" class="w-4 h-4 text-emerald-600"></i>
                  SARFAESI &amp; DRT Legal Due Diligence Barometer
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Statutory encumbrance, CERSAI registry, and Debt Recovery Tribunal audit</p>
              </div>
              <span id="pdpCersaiBadge" class="px-2.5 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800 dark:bg-emerald-950 dark:text-emerald-300">
                CERSAI Verified
              </span>
            </div>

            <!-- Scorecard Grid -->
            <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 text-xs">
              
              <!-- Possession Card -->
              <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-1.5">
                <div class="flex items-center justify-between">
                  <span class="text-[10px] font-bold uppercase text-slate-400">Possession Risk</span>
                  <span id="pdpPossBadge" class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-100 text-emerald-800">Physical</span>
                </div>
                <div class="font-bold text-slate-900 dark:text-white text-sm" id="pdpPossTitle">Direct Bank Keys</div>
                <div class="text-[11px] text-slate-500" id="pdpPossTimeline">Handover: 0-15 Days</div>
                <p class="text-[11px] text-slate-600 dark:text-slate-400 pt-1 border-t border-slate-200 dark:border-white/5" id="pdpPossDesc">
                  Keys in bank custody. Section 14 CMM possession executed. Zero tenant bottleneck.
                </p>
              </div>

              <!-- CERSAI Registry -->
              <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-1.5">
                <div class="flex items-center justify-between">
                  <span class="text-[10px] font-bold uppercase text-slate-400">CERSAI Sec 26D</span>
                  <span class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-blue-100 text-blue-800">1st Mortgage</span>
                </div>
                <div class="font-bold text-slate-900 dark:text-white text-sm font-mono" id="pdpCersaiId">CER-2024-AMD-XXXX</div>
                <div class="text-[11px] text-emerald-600 font-semibold" id="pdpCersaiPriority">Priority Charge Confirmed</div>
                <p class="text-[11px] text-slate-600 dark:text-slate-400 pt-1 border-t border-slate-200 dark:border-white/5">
                  Central registry confirms no senior encumbrance or undisclosed mortgages.
                </p>
              </div>

              <!-- DRT Court Clearance -->
              <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-1.5">
                <div class="flex items-center justify-between">
                  <span class="text-[10px] font-bold uppercase text-slate-400">DRT Tribunal</span>
                  <span class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-100 text-emerald-800">Clear</span>
                </div>
                <div class="font-bold text-slate-900 dark:text-white text-sm" id="pdpDrtStatus">Clear (No Active Stay)</div>
                <div class="text-[11px] text-slate-500 font-mono">DRT-1 / DRT-2 Ahmedabad</div>
                <p class="text-[11px] text-slate-600 dark:text-slate-400 pt-1 border-t border-slate-200 dark:border-white/5">
                  Zero stay orders or borrower injunctions restraining bank recovery sale.
                </p>
              </div>

            </div>

            <!-- Image Provenance & Sourcing Audit Trail (Rule 3) -->
            <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-2 text-xs">
              <div class="flex items-center justify-between">
                <span class="font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5 text-[11px] uppercase tracking-wider">
                  <i data-lucide="file-search" class="w-3.5 h-3.5 text-emerald-600"></i>
                  Rule 3: Official Image Provenance Audit Trail
                </span>
                <span id="pdpProvenanceBadge" class="px-2 py-0.5 rounded-full font-mono text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
                  VERIFIED_PHOTO_FOUND
                </span>
              </div>
              <div id="pdpProvenanceSource" class="text-[11px] font-mono text-slate-500 break-all"></div>
              <div id="pdpProvenanceSteps" class="space-y-1 text-[11px] text-slate-700 dark:text-slate-300 pt-1 border-t border-slate-200 dark:border-white/5"></div>
            </div>

          </div>

          <!-- 7. SECTION: AI DUE DILIGENCE SCORECARD & VERDICT -->
          <div class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm bg-gradient-to-br from-emerald-50/20 to-teal-50/10 dark:from-slate-900 dark:to-slate-900">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="sparkles" class="w-4 h-4 text-emerald-600"></i>
                  SARFAESI AI Investment Scorecard
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Offline Legal Intelligence with institutional risk scoring</p>
              </div>
              <div class="flex items-center gap-2">
                <span id="pdpAiScoreBadge" class="px-3 py-1 rounded-xl font-mono font-black text-sm bg-emerald-600 text-white shadow-sm">
                  ⭐ 8.4 / 10
                </span>
              </div>
            </div>

            <!-- Advantages & Caveats Grid -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
              
              <!-- Pros -->
              <div class="space-y-2">
                <div class="text-[11px] font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-wider flex items-center gap-1.5">
                  <i data-lucide="check-circle" class="w-4 h-4"></i> Verified Investment Advantages
                </div>
                <div id="pdpAiAdvantages" class="space-y-1.5 text-slate-700 dark:text-slate-300"></div>
              </div>

              <!-- Caveats -->
              <div class="space-y-2">
                <div class="text-[11px] font-bold text-amber-700 dark:text-amber-400 uppercase tracking-wider flex items-center gap-1.5">
                  <i data-lucide="alert-triangle" class="w-4 h-4"></i> Critical Legal Due Diligence Risks
                </div>
                <div id="pdpAiDisadvantages" class="space-y-1.5 text-slate-600 dark:text-slate-400"></div>
              </div>

            </div>

            <!-- Final Verdict -->
            <div class="p-3.5 bg-white dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-white/5 space-y-1 text-xs">
              <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">AI Legal Analyst Verdict</span>
              <p id="pdpAiVerdict" class="text-slate-800 dark:text-slate-200 leading-relaxed font-medium">
                Loading due diligence verdict...
              </p>
            </div>
          </div>

          <!-- 8. SECTION: GUJARAT JANTRI TAX & TOTAL ACQUISITION COST ESTIMATOR -->
          <div id="pdpSecJantri" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="scale" class="w-4 h-4 text-emerald-600"></i>
                  Gujarat Jantri Circle Rate &amp; Acquisition Cost Audit
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Section 56(2)(x) Income Tax liability assessment &amp; All-in investment estimate</p>
              </div>
              <span id="pdpJantriRiskBadge" class="px-2.5 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800">
                Safe Circle Corridor
              </span>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-4 text-xs">
              
              <!-- Jantri Benchmark -->
              <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-2">
                <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Prevailing Gujarat Jantri Rate</span>
                <div class="space-y-1 font-mono">
                  <div class="flex items-center justify-between">
                    <span class="text-slate-500">Benchmark Rate:</span>
                    <strong id="pdpJantriBenchmark" class="text-slate-800 dark:text-slate-200">₹45,000 / sq.m</strong>
                  </div>
                  <div class="flex items-center justify-between">
                    <span class="text-slate-500">Estimated Jantri Value:</span>
                    <strong id="pdpJantriValue" class="text-slate-800 dark:text-slate-200">₹91.80 Lakhs</strong>
                  </div>
                  <div class="flex items-center justify-between pt-1 border-t border-slate-200 dark:border-white/5">
                    <span class="text-slate-500">Auction Reserve Price:</span>
                    <strong id="pdpJantriReserve" class="text-emerald-700 dark:text-emerald-400">₹78.00 Lakhs</strong>
                  </div>
                </div>
                <p id="pdpJantriNote" class="text-[11px] text-slate-500 pt-1 leading-snug">
                  Statutory bank auction price falls within permissible circle rate corridors.
                </p>
              </div>

              <!-- Acquisition Cost Breakdown -->
              <div class="bg-slate-50 dark:bg-slate-950 p-3.5 rounded-xl border border-slate-200 dark:border-white/5 space-y-2">
                <span class="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">Estimated Total Acquisition Outlay</span>
                <div class="space-y-1 font-mono text-[11px]">
                  <div class="flex items-center justify-between">
                    <span class="text-slate-500">Reserve Price:</span>
                    <strong id="pdpCostBase" class="text-slate-800 dark:text-slate-200">₹78,00,000</strong>
                  </div>
                  <div class="flex items-center justify-between">
                    <span class="text-slate-500">Gujarat Stamp Duty (4.9%):</span>
                    <strong id="pdpCostStamp" class="text-slate-800 dark:text-slate-200">₹3,82,200</strong>
                  </div>
                  <div class="flex items-center justify-between">
                    <span class="text-slate-500">Registration Fee (1%):</span>
                    <strong id="pdpCostReg" class="text-slate-800 dark:text-slate-200">₹78,000</strong>
                  </div>
                  <div class="flex items-center justify-between">
                    <span class="text-slate-500">Society Transfer / NOC:</span>
                    <strong id="pdpCostSociety" class="text-slate-800 dark:text-slate-200">₹50,000</strong>
                  </div>
                  <div class="flex items-center justify-between pt-1 border-t border-slate-200 dark:border-white/5">
                    <span class="text-slate-900 dark:text-white font-bold">Total Estimated Outlay:</span>
                    <strong id="pdpCostTotal" class="text-emerald-700 dark:text-emerald-400 font-bold text-sm">₹83,10,200</strong>
                  </div>
                </div>
              </div>

            </div>
          </div>

          <!-- 9. SECTION: INTERACTIVE BIDDING STEP SIMULATOR & 24H CASH FLOW -->
          <div id="pdpSecBiddingSim" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm bg-gradient-to-r from-blue-50/50 to-indigo-50/40 dark:from-blue-950/20 dark:to-slate-900">
            <div class="flex items-center justify-between border-b border-slate-200/60 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-blue-950 dark:text-blue-200 uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="calculator" class="w-4 h-4 text-blue-600"></i>
                  Interactive Bidding Step &amp; 24-Hour Capital Flow Simulator
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Model winning bid scenarios and mandatory 25% Day-1 cash commitment</p>
              </div>
              <span class="text-[10px] font-mono font-bold bg-white dark:bg-slate-900 px-2 py-0.5 rounded border border-blue-200 dark:border-blue-800 text-blue-700 dark:text-blue-300">
                5-Min Auto Extension
              </span>
            </div>

            <div class="bg-white dark:bg-slate-900 p-4 rounded-xl border border-blue-100 dark:border-white/5 space-y-3">
              <div class="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Simulated Winning Bid</div>
                  <div id="pdpSimBidAmount" class="text-2xl font-black font-mono text-blue-900 dark:text-blue-300">₹78,00,000</div>
                  <div class="text-[11px] text-slate-500 font-mono">Min Statutory Step: <strong id="pdpSimStepValue">₹25,000</strong></div>
                </div>

                <div class="flex items-center gap-1.5 flex-wrap">
                  <button onclick="adjustPdpBidStep(1)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+1 Step</button>
                  <button onclick="adjustPdpBidStep(2)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+2 Steps</button>
                  <button onclick="adjustPdpBidStep(5)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+5 Steps</button>
                  <button onclick="adjustPdpBidStep(10)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+10</button>
                  <button onclick="resetPdpBidStep()" class="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-600 dark:text-slate-300 rounded-xl text-xs cursor-pointer transition">Reset</button>
                </div>

                <div class="text-right">
                  <div class="text-[10px] text-slate-400 uppercase font-mono">Mandatory Day-1 (25%) Deposit</div>
                  <div id="pdpSimDay1Due" class="text-xl font-black font-mono text-emerald-700 dark:text-emerald-400">₹19,50,000</div>
                  <div class="text-[10px] text-slate-500 font-mono">Due within 24h of winning</div>
                </div>
              </div>

              <!-- Day 15 Balance Notice -->
              <div class="flex items-center justify-between text-xs pt-2 border-t border-slate-100 dark:border-white/5 font-mono text-slate-600 dark:text-slate-400">
                <span>Remaining 75% Balance (Day 15): <strong id="pdpSimDay15Due" class="text-slate-900 dark:text-white">₹58,50,000</strong></span>
                <span class="text-[10px] text-blue-600 dark:text-blue-400">Tender Rule 9(4)</span>
              </div>
            </div>
            
            <p class="text-[11px] text-slate-500 dark:text-slate-400 italic">
              💡 SARFAESI Rule: Any competitive bid submitted in the final 5 minutes of an auction extends the bidding window automatically by 5 minutes until no counter-bids are made.
            </p>
          </div>

          <!-- 10. SECTION: INTERACTIVE LEAFLET GIS MAP & NEIGHBORHOOD CONNECTIVITY -->
          <div id="pdpSecMap" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="map-pin" class="w-4 h-4 text-emerald-600"></i>
                  Geospatial Cadastral GIS &amp; Neighborhood Connectivity
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Ahmedabad micro-market coordinates with transit infrastructure distance matrix</p>
              </div>
              <span id="pdpGpsCoordinates" class="text-[10px] font-mono text-slate-500 font-bold bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded">
                23.0225° N, 72.5714° E
              </span>
            </div>

            <!-- Dedicated Mini Map Container -->
            <div id="pdpLeafletMap" class="w-full h-72 sm:h-80 rounded-2xl overflow-hidden shadow-inner border border-slate-200 dark:border-white/10 relative z-10"></div>

            <!-- Nearby Connectivity Matrix -->
            <div class="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div class="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-slate-400 text-[10px] block flex items-center gap-1"><i data-lucide="train" class="w-3 h-3 text-emerald-600"></i> Metro Station</span>
                <strong id="pdpTransitMetro" class="text-slate-800 dark:text-slate-200">Paldi Metro (0.6 km)</strong>
              </div>
              <div class="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-slate-400 text-[10px] block flex items-center gap-1"><i data-lucide="navigation" class="w-3 h-3 text-blue-600"></i> Major Arterial Road</span>
                <strong id="pdpTransitHighway" class="text-slate-800 dark:text-slate-200">Ashram Road (0.4 km)</strong>
              </div>
              <div class="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-slate-400 text-[10px] block flex items-center gap-1"><i data-lucide="plane" class="w-3 h-3 text-indigo-600"></i> SVPI Airport</span>
                <strong class="text-slate-800 dark:text-slate-200">12.5 km (22 Mins)</strong>
              </div>
              <div class="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-slate-400 text-[10px] block flex items-center gap-1"><i data-lucide="building" class="w-3 h-3 text-teal-600"></i> Key Landmark</span>
                <strong id="pdpTransitLandmark" class="text-slate-800 dark:text-slate-200">VS Hospital (1.2 km)</strong>
              </div>
            </div>
          </div>

          <!-- 11. SECTION: OFFICIAL STATUTORY NOTICE & BID DOCUMENTS -->
          <div id="pdpSecNotice" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="file-check-2" class="w-4 h-4 text-emerald-600"></i>
                  Official Proclamation Sale Notice &amp; Tender Kit
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Authentic newspaper auction proclamation detailing terms and remittance challan</p>
              </div>
              <a id="pdpNoticeDownloadBtn" href="#" target="_blank" download class="px-3 py-1 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer">
                <i data-lucide="download" class="w-3.5 h-3.5"></i>
                <span>Download Notice</span>
              </a>
            </div>

            <!-- Proclamation Notice Preview Frame -->
            <div class="relative h-72 sm:h-96 w-full rounded-2xl overflow-hidden bg-slate-950 border border-slate-200 dark:border-white/10 group cursor-pointer" onclick="openPdpNoticeModal()">
              <img 
                id="pdpNoticeImage" 
                src="data:image/gif;base64,R0lGODlhAQABAIAAAAAAAP///yH5BAEAAAAALAAAAAABAAEAAAIBRAA7" 
                alt="Statutory Bank Notice" 
                class="w-full h-full object-contain"
              />
              <div class="absolute inset-0 bg-black/40 group-hover:bg-black/20 transition-colors flex items-center justify-center">
                <span class="px-4 py-2 rounded-xl bg-white/95 text-slate-900 font-bold text-xs shadow-xl flex items-center gap-2 transform group-hover:scale-105 transition">
                  <i data-lucide="zoom-in" class="w-4 h-4 text-emerald-600"></i>
                  <span>Click to Inspect High-Res Proclamation Notice</span>
                </span>
              </div>
            </div>

            <!-- Download Action Buttons -->
            <div class="flex flex-wrap items-center gap-3 pt-1">
              <a id="pdpTenderKitBtn" href="#" target="_blank" download class="flex-1 py-3 px-4 bg-blue-600 hover:bg-blue-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition shadow-sm cursor-pointer">
                <i data-lucide="file-down" class="w-4 h-4"></i>
                <span>Download SARFAESI Tender Kit &amp; EMD Challan (PDF)</span>
              </a>
              <a id="pdpOriginalNoticeBtn" href="#" target="_blank" class="py-3 px-4 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-slate-200 font-bold rounded-xl text-xs flex items-center gap-1.5 transition cursor-pointer border border-slate-200 dark:border-white/10">
                <i data-lucide="external-link" class="w-4 h-4"></i>
                <span>Original Gazette Source</span>
              </a>
            </div>
          </div>

          <!-- 12. SECTION: STEP-BY-STEP BANK AUCTION BIDDING CHECKLIST -->
          <div id="pdpSecGuide" class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 space-y-4 shadow-sm">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-3">
              <div>
                <h3 class="text-sm font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-2">
                  <i data-lucide="list-checks" class="w-4 h-4 text-emerald-600"></i>
                  Step-by-Step Bank Auction Participation Checklist
                </h3>
                <p class="text-[11px] text-slate-500 mt-0.5">Follow these standard SARFAESI statutory procedures to participate successfully</p>
              </div>
              <span class="text-[10px] font-mono text-emerald-700 bg-emerald-50 dark:bg-emerald-950 px-2 py-0.5 rounded border border-emerald-200 dark:border-emerald-800">
                Standard Protocol
              </span>
            </div>

            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3.5 text-xs">
              
              <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <div class="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center font-mono text-[11px]">1</span>
                  <span>Register on Mandated Bank Portal</span>
                </div>
                <p class="text-slate-500 pl-7 text-[11px]">Create bidder profile on Baanknet / MSTC / AuctionTiger with PAN and Aadhaar authentication.</p>
              </div>

              <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <div class="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center font-mono text-[11px]">2</span>
                  <span>Remit 10% EMD Before Deadline</span>
                </div>
                <p class="text-slate-500 pl-7 text-[11px]">Transfer Earnest Money Deposit via NEFT/RTGS using generated statutory remittance challan.</p>
              </div>

              <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <div class="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center font-mono text-[11px]">3</span>
                  <span>Setup Digital Signature (DSC)</span>
                </div>
                <p class="text-slate-500 pl-7 text-[11px]">Configure Class-3 DSC token on browser for cryptographic bid authorization if mandated.</p>
              </div>

              <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <div class="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center font-mono text-[11px]">4</span>
                  <span>Live Bidding on Scheduled Day</span>
                </div>
                <p class="text-slate-500 pl-7 text-[11px]">Login during specified window; place bids in increments of ₹25,000+ with 5-minute auto extensions.</p>
              </div>

              <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <div class="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center font-mono text-[11px]">5</span>
                  <span>Day-1 25% Mandatory Settlement</span>
                </div>
                <p class="text-slate-500 pl-7 text-[11px]">Upon receiving H1 confirmation, deposit 25% of winning bid (less EMD) within 24 hours.</p>
              </div>

              <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <div class="font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <span class="w-5 h-5 rounded-full bg-emerald-600 text-white flex items-center justify-center font-mono text-[11px]">6</span>
                  <span>Balance 75% &amp; Sale Certificate</span>
                </div>
                <p class="text-slate-500 pl-7 text-[11px]">Pay remaining 75% within 15 days; bank issues Sale Certificate for Sub-Registrar registration.</p>
              </div>

            </div>
          </div>

          <!-- 13. SECTION: SIMILAR AUCTION OPPORTUNITIES NEARBY -->
          <div class="space-y-4 pt-2">
            <div class="flex items-center justify-between">
              <div>
                <h3 class="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
                  <i data-lucide="layout-grid" class="w-4 h-4 text-emerald-600"></i>
                  Similar Bank Auction Properties in Ahmedabad
                </h3>
                <p class="text-xs text-slate-500 mt-0.5">Explore comparable verified distressed assets matching this ticket size and asset profile</p>
              </div>
            </div>

            <div id="pdpSimilarContainer" class="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <!-- Dynamically populated via renderPdpSimilar() -->
            </div>
          </div>

        </div>

        <!-- RIGHT STICKY ACTION COLUMN (4 COLS ON LG) -->
        <div class="lg:col-span-4 space-y-5 pdp-sticky-card">
          
          <!-- Sticky Lead & Bidding Card -->
          <div class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 shadow-lg space-y-4 bg-white/95 dark:bg-slate-900/95 backdrop-blur-xl">
            
            <!-- Price Block -->
            <div class="border-b border-slate-100 dark:border-white/10 pb-4">
              <span class="text-[10px] text-slate-400 font-bold uppercase tracking-wider block">Auction Reserve Price</span>
              <div class="flex items-baseline justify-between gap-2 mt-0.5">
                <div id="pdpSidebarPrice" class="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white font-mono tracking-tight">₹78.00 Lakhs</div>
                <span id="pdpSidebarDiscountBadge" class="px-2 py-0.5 rounded-lg text-[10px] font-bold bg-emerald-100 text-emerald-800">
                  Value Buy
                </span>
              </div>
              <div class="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 mt-1 font-mono">
                <span id="pdpSidebarRate">₹3,550 / sq.ft</span>
                <span id="pdpSidebarEmd" class="text-amber-700 dark:text-amber-400 font-bold">10% EMD: ₹7.80L</span>
              </div>
            </div>

            <!-- Seller Bank Identity -->
            <div class="flex items-center gap-3 p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5">
              <div class="w-10 h-10 rounded-xl bg-emerald-100 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 text-emerald-700 dark:text-emerald-400 flex items-center justify-center font-bold flex-shrink-0">
                <i data-lucide="landmark" class="w-5 h-5"></i>
              </div>
              <div class="min-w-0">
                <span class="text-[10px] text-slate-400 uppercase font-mono block">Seller Bank &amp; Branch</span>
                <strong id="pdpSidebarBank" class="text-xs text-slate-800 dark:text-slate-200 truncate block">DRT-II / Punjab National Bank</strong>
                <span id="pdpSidebarBranch" class="text-[11px] text-slate-500 truncate block">Paldi Branch, Ahmedabad</span>
              </div>
            </div>

            <!-- Primary CTAs -->
            <div class="space-y-2.5 pt-1">
              <a id="pdpSidebarBidBtn" href="#" target="_blank" class="w-full py-3 px-4 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition shadow-md shadow-emerald-600/20 cursor-pointer">
                <span>Place Bid on Official Bank Portal</span>
                <i data-lucide="external-link" class="w-4 h-4"></i>
              </a>

              <a id="pdpSidebarCallBtn" href="tel:" class="w-full py-2.5 px-4 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-200 font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition cursor-pointer shadow-xs">
                <i data-lucide="phone" class="w-4 h-4 text-emerald-600"></i>
                <span id="pdpSidebarCallLabel">Call Authorized Officer</span>
              </a>

              <button id="pdpSidebarWhatsAppBtn" onclick="triggerPdpWhatsApp()" class="w-full py-2.5 px-4 bg-emerald-50 hover:bg-emerald-100 dark:bg-emerald-950/50 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition cursor-pointer shadow-xs">
                <i data-lucide="message-square" class="w-4 h-4 text-emerald-600"></i>
                <span>WhatsApp Inquiry</span>
              </button>

              <a id="pdpSidebarTenderKitBtn" href="#" target="_blank" download class="w-full py-2.5 px-4 bg-blue-50 hover:bg-blue-100 dark:bg-blue-950/50 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800 font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition cursor-pointer shadow-xs">
                <i data-lucide="file-down" class="w-4 h-4 text-blue-600"></i>
                <span>Download Tender Kit (PDF)</span>
              </a>
            </div>

            <!-- Authorised Officer Contact Desk -->
            <div class="pt-3 border-t border-slate-100 dark:border-white/10 space-y-1.5 text-xs">
              <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400">Authorised Officer Desk</span>
              <div class="flex items-center justify-between">
                <span class="text-slate-500">Contact Officer:</span>
                <strong id="pdpOfficerName" class="text-slate-800 dark:text-slate-200">Mr. Anand Kumar Roy</strong>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-slate-500">Officer Phone:</span>
                <strong id="pdpOfficerPhone" class="font-mono text-emerald-700 dark:text-emerald-400 font-bold">+91 9897521016</strong>
              </div>
              <div class="flex items-center justify-between">
                <span class="text-slate-500">E-Auction Portal:</span>
                <strong id="pdpOfficerProvider" class="text-slate-800 dark:text-slate-200 truncate max-w-[55%]">Baanknet (PSB Alliance)</strong>
              </div>
            </div>

            <!-- Guarantee Badges -->
            <div class="pt-2 border-t border-slate-100 dark:border-white/10 space-y-1.5 text-[11px] text-slate-600 dark:text-slate-400">
              <div class="flex items-center gap-1.5">
                <i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-600"></i>
                <span>Enforced under SARFAESI Act, 2002</span>
              </div>
              <div class="flex items-center gap-1.5">
                <i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-600"></i>
                <span>CERSAI 1st Mortgage Priority Verified</span>
              </div>
              <div class="flex items-center gap-1.5">
                <i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-600"></i>
                <span>DRT Supervised Debt Recovery Sale</span>
              </div>
            </div>

          </div>

          <!-- INTERACTIVE AUCTION LOAN & EMI CALCULATOR -->
          <div class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 shadow-sm space-y-3.5">
            <div class="flex items-center justify-between border-b border-slate-100 dark:border-white/10 pb-2">
              <span class="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-1.5">
                <i data-lucide="coins" class="w-4 h-4 text-emerald-600"></i>
                Auction Loan &amp; EMI Estimator
              </span>
              <span class="text-[10px] font-mono text-slate-400">75% LTV</span>
            </div>

            <div class="space-y-3 text-xs">
              <div>
                <div class="flex items-center justify-between text-slate-500 mb-1">
                  <span>Loan Amount:</span>
                  <span id="pdpEmiLoanAmountLabel" class="font-mono font-bold text-slate-800 dark:text-slate-200">₹58,50,000</span>
                </div>
                <input id="pdpEmiLoanSlider" type="range" min="500000" max="20000000" step="50000" value="5850000" oninput="updatePdpEmi()" class="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-emerald-600">
              </div>

              <div>
                <div class="flex items-center justify-between text-slate-500 mb-1">
                  <span>Tenure:</span>
                  <span id="pdpEmiTenureLabel" class="font-mono font-bold text-slate-800 dark:text-slate-200">15 Years</span>
                </div>
                <input id="pdpEmiTenureSlider" type="range" min="5" max="30" step="1" value="15" oninput="updatePdpEmi()" class="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-emerald-600">
              </div>

              <div>
                <div class="flex items-center justify-between text-slate-500 mb-1">
                  <span>Interest Rate:</span>
                  <span id="pdpEmiRateLabel" class="font-mono font-bold text-slate-800 dark:text-slate-200">8.5% p.a.</span>
                </div>
                <input id="pdpEmiRateSlider" type="range" min="7.0" max="12.0" step="0.1" value="8.5" oninput="updatePdpEmi()" class="w-full h-1.5 bg-slate-200 rounded-lg appearance-none cursor-pointer accent-emerald-600">
              </div>

              <!-- Output Card -->
              <div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-100 dark:border-white/5 space-y-1">
                <span class="text-[10px] text-slate-400 uppercase font-mono">Estimated Monthly EMI</span>
                <div id="pdpEmiMonthlyResult" class="text-xl font-black font-mono text-emerald-700 dark:text-emerald-400">₹57,609 / mo</div>
                <div class="flex items-center justify-between text-[10px] text-slate-500 pt-1 border-t border-slate-200 dark:border-white/5 font-mono">
                  <span>Total Outlay: <strong id="pdpEmiTotalResult">₹1.03 Cr</strong></span>
                  <span>Interest: <strong id="pdpEmiInterestResult">₹45.19L</strong></span>
                </div>
              </div>
            </div>
          </div>

          <!-- SCHEDULE SITE VISIT BOX -->
          <div class="light-panel rounded-2xl p-5 border border-slate-200 dark:border-white/10 shadow-sm space-y-3">
            <span class="text-xs font-bold text-slate-900 dark:text-white uppercase tracking-wider flex items-center gap-1.5">
              <i data-lucide="calendar" class="w-4 h-4 text-emerald-600"></i>
              Official Site Inspection
            </span>
            <p class="text-xs text-slate-500">
              Physical inspection is conducted with the Bank Officer prior to auction. Ensure you verify society maintenance receipts and utility meters.
            </p>
            <button onclick="schedulePdpInspectionPrompt()" class="w-full py-2.5 px-3 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-slate-200 font-bold text-xs flex items-center justify-center gap-1.5 transition cursor-pointer">
              <i data-lucide="clock" class="w-3.5 h-3.5 text-emerald-600"></i>
              <span>Request Inspection Slot</span>
            </button>
          </div>

        </div>

      </div>

    </div>
    <!-- /propertyDetailViewSection -->

    <!-- MOBILE PERSISTENT BOTTOM ACTION BAR (VISIBLE ON SCREENS < LG) -->
    <div id="pdpMobileBottomBar" class="lg:hidden fixed bottom-0 left-0 right-0 z-40 bg-white/95 dark:bg-slate-900/95 backdrop-blur-xl border-t border-slate-200 dark:border-white/10 p-3 hidden items-center justify-between gap-3 shadow-2xl">
      <div>
        <span class="text-[9px] text-slate-400 font-mono block">Reserve Price</span>
        <div id="pdpMobilePrice" class="text-base font-black text-slate-900 dark:text-white font-mono">₹78.00L</div>
      </div>
      <div class="flex items-center gap-2">
        <a id="pdpMobileCallBtn" href="tel:" class="p-2.5 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 transition cursor-pointer">
          <i data-lucide="phone" class="w-4 h-4 text-emerald-600"></i>
        </a>
        <button id="pdpMobileWhatsAppBtn" onclick="triggerPdpWhatsApp()" class="p-2.5 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 transition cursor-pointer">
          <i data-lucide="message-square" class="w-4 h-4 text-emerald-600"></i>
        </button>
        <a id="pdpMobileBidBtn" href="#" target="_blank" class="py-2.5 px-4 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center gap-1.5 shadow-sm transition">
          <span>Bid on Portal</span>
          <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
        </a>
      </div>
    </div>
"""
    html = html.replace(no_results_close, replacement_close, 1)
    print("Wrapped catalog and inserted comprehensive PropertyDetailViewSection.")

# 5. Add Toast container before </body>
toast_container = """
  <!-- SYSTEM TOAST NOTIFICATIONS -->
  <div id="toastContainer" class="fixed top-5 left-1/2 -translate-x-1/2 z-50 flex flex-col items-center gap-2 pointer-events-none"></div>
"""

if 'id="toastContainer"' not in html:
    html = html.replace('</body>', toast_container + '\n</body>', 1)
    print("Added Toast container.")

with open(INDEX_FILE, 'w', encoding='utf-8') as f:
    f.write(html)

print("HTML Structure updated successfully!")
