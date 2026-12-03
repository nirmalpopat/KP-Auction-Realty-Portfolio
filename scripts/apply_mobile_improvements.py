import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

INDEX_FILE = r"E:\Projects\Bank Auction\index.html"
FRONTEND_INDEX_FILE = r"E:\Projects\Bank Auction\frontend\public\index.html"

with open(INDEX_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add mobile CSS utilities in <style>
mobile_css = """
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
"""

if '.safe-bottom' not in content:
    content = content.replace('.animate-fadeIn {', mobile_css + '\n    .animate-fadeIn {', 1)
    print("Added mobile CSS utilities.")

# 2. Add Mobile Search Input below Header
mobile_search_bar = """
    <!-- MOBILE SEARCH BAR (Prominent on small screens) -->
    <div class="md:hidden px-3 py-2 border-t border-slate-100 dark:border-white/5 bg-slate-50/95 dark:bg-slate-900/95 backdrop-blur-md">
      <div class="relative w-full">
        <i data-lucide="search" class="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2"></i>
        <input 
          id="mobileSearchInput" 
          type="text" 
          oninput="handleSearch(this.value)"
          placeholder="Search Locality, Bank, or #Auction ID..." 
          class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 focus:border-emerald-500 rounded-xl pl-9 pr-8 py-2 text-xs placeholder-slate-400 outline-none transition font-medium text-slate-800 dark:text-slate-200 shadow-xs"
        />
        <button id="mobileSearchClearBtn" onclick="clearMobileSearch()" class="hidden absolute right-2.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600 dark:hover:text-white p-1">
          <i data-lucide="x" class="w-3.5 h-3.5"></i>
        </button>
      </div>
    </div>
"""

if 'id="mobileSearchInput"' not in content:
    content = content.replace('</header>', mobile_search_bar + '\n  </header>', 1)
    print("Added mobile search bar to header.")

# 3. Optimize PDP Top Sticky Header for Mobile (Single-row compact header on mobile)
old_pdp_top_bar = """      <!-- STICKY TOP ACTION & BREADCRUMB BAR -->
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
      </div>"""

new_pdp_top_bar = """      <!-- STICKY TOP ACTION & BREADCRUMB BAR (Responsive & Compact on Mobile) -->
      <div class="light-panel sticky top-16 sm:top-20 z-20 rounded-2xl px-3 py-2 sm:p-4 flex items-center justify-between gap-2 border border-slate-200 dark:border-white/10 backdrop-blur-xl bg-white/95 dark:bg-slate-900/95 shadow-md">
        
        <!-- Left: Back button + Title -->
        <div class="flex items-center gap-2 sm:gap-3 min-w-0 flex-1">
          <button onclick="closePropertyDetail()" class="p-2 sm:px-3 sm:py-2 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 text-xs font-bold transition flex items-center gap-1.5 cursor-pointer shadow-xs flex-shrink-0" title="Back to Listings">
            <i data-lucide="arrow-left" class="w-4 h-4"></i>
            <span class="hidden sm:inline">Back</span>
          </button>
          
          <div class="min-w-0 flex-1">
            <!-- Desktop Breadcrumbs -->
            <div class="hidden sm:flex items-center gap-1 text-[11px] text-slate-500 dark:text-slate-400 truncate">
              <span class="hover:text-emerald-600 cursor-pointer" onclick="closePropertyDetail()">Auctions</span>
              <span>/</span>
              <span>Ahmedabad</span>
              <span>/</span>
              <span id="pdpBreadcrumbLocality" class="font-medium text-slate-700 dark:text-slate-300">Paldi</span>
              <span>/</span>
              <span id="pdpBreadcrumbId" class="font-mono text-emerald-600 font-bold">#891198</span>
            </div>
            
            <!-- Compact Title -->
            <h1 id="pdpHeaderTitle" class="text-xs sm:text-base font-bold text-slate-900 dark:text-white truncate">
              Property Title Loading...
            </h1>
          </div>
        </div>

        <!-- Right: Actions -->
        <div class="flex items-center gap-1.5 flex-shrink-0">
          <button id="pdpBookmarkBtn" onclick="toggleCurrentBookmark()" class="p-2 sm:px-3 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-rose-400 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer shadow-xs" title="Shortlist Property">
            <i id="pdpBookmarkIcon" data-lucide="heart" class="w-4 h-4 text-slate-400"></i>
            <span id="pdpBookmarkLabel" class="hidden sm:inline">Shortlist</span>
          </button>

          <button onclick="shareCurrentProperty()" class="p-2 sm:px-3 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-emerald-500 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition cursor-pointer shadow-xs" title="Share Listing">
            <i data-lucide="share-2" class="w-4 h-4 text-emerald-600"></i>
            <span class="hidden sm:inline">Share</span>
          </button>

          <button onclick="window.print()" class="hidden sm:flex p-2 sm:px-3 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:bg-slate-100 bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-semibold items-center gap-1.5 transition cursor-pointer shadow-xs" title="Print Property Dossier">
            <i data-lucide="printer" class="w-4 h-4 text-blue-600"></i>
            <span class="hidden sm:inline">Print</span>
          </button>

          <a id="pdpTopPortalLink" href="#" target="_blank" class="hidden sm:flex px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold items-center gap-1.5 transition shadow-xs cursor-pointer">
            <span>Bank Portal</span>
            <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
          </a>
        </div>
      </div>"""

if old_pdp_top_bar in content:
    content = content.replace(old_pdp_top_bar, new_pdp_top_bar, 1)
    print("Optimized PDP top sticky header for mobile.")

# 4. Make PDP container have pb-28 on mobile so bottom content is never covered by bottom bar
content = content.replace(
    '<div id="propertyDetailViewSection" class="hidden space-y-6 animate-fadeIn pb-16">',
    '<div id="propertyDetailViewSection" class="hidden space-y-5 sm:space-y-6 animate-fadeIn pb-28 lg:pb-16">'
)

# 5. Optimize Mobile Bottom Bar with safe-bottom and clean touch buttons
old_bottom_bar = """    <!-- MOBILE PERSISTENT BOTTOM ACTION BAR (VISIBLE ON SCREENS < LG) -->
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
    </div>"""

new_bottom_bar = """    <!-- MOBILE PERSISTENT BOTTOM ACTION BAR (Touch-Optimized with iOS Safe Area) -->
    <div id="pdpMobileBottomBar" class="lg:hidden fixed bottom-0 left-0 right-0 z-30 bg-white/95 dark:bg-slate-900/95 backdrop-blur-xl border-t border-slate-200 dark:border-white/10 px-3 pt-2.5 pb-2.5 safe-bottom hidden items-center justify-between gap-2 shadow-2xl">
      <div class="min-w-0 pr-1">
        <span class="text-[9px] text-slate-400 font-mono block leading-none">Reserve Price</span>
        <div id="pdpMobilePrice" class="text-sm font-black text-slate-900 dark:text-white font-mono truncate mt-0.5">₹78.00L</div>
      </div>
      <div class="flex items-center gap-1.5 flex-shrink-0">
        <a id="pdpMobileCallBtn" href="tel:" class="w-10 h-10 rounded-xl bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-200 flex items-center justify-center transition cursor-pointer shadow-xs" title="Call Officer">
          <i data-lucide="phone" class="w-4 h-4 text-emerald-600"></i>
        </a>
        <button id="pdpMobileWhatsAppBtn" onclick="triggerPdpWhatsApp()" class="w-10 h-10 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 flex items-center justify-center transition cursor-pointer shadow-xs" title="WhatsApp Inquiry">
          <i data-lucide="message-square" class="w-4 h-4 text-emerald-600"></i>
        </button>
        <a id="pdpMobileBidBtn" href="#" target="_blank" class="py-2.5 px-3.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center gap-1 shadow-sm transition whitespace-nowrap">
          <span>Bid on Portal</span>
          <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
        </a>
      </div>
    </div>"""

if old_bottom_bar in content:
    content = content.replace(old_bottom_bar, new_bottom_bar, 1)
    print("Updated mobile bottom bar with safe area padding.")

# 6. Optimize Floating AI Button on Mobile (Transform to compact circular FAB on mobile so it doesn't block screen)
old_ai_btn = """  <!-- FLOATING AI PROPERTY ADVISOR BUTTON -->
  <button id="aiChatToggleBtn" onclick="toggleAiChat()" class="fixed bottom-6 right-6 z-40 px-5 py-3.5 bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-600 hover:from-emerald-500 hover:to-teal-500 text-white font-extrabold rounded-2xl shadow-xl flex items-center gap-3 transition-all duration-300 transform hover:scale-105 border border-white/30 cursor-pointer">
    <div class="relative">
      <i data-lucide="sparkles" class="w-5 h-5 text-white"></i>
      <span class="absolute -top-1 -right-1 w-2.5 h-2.5 bg-white rounded-full animate-ping"></span>
      <span class="absolute -top-1 -right-1 w-2.5 h-2.5 bg-white rounded-full"></span>
    </div>
    <span class="text-xs uppercase tracking-wider font-extrabold">Ask AI Property Advisor</span>
  </button>"""

new_ai_btn = """  <!-- FLOATING AI PROPERTY ADVISOR BUTTON (Responsive FAB) -->
  <button id="aiChatToggleBtn" onclick="toggleAiChat()" class="fixed bottom-6 right-4 sm:right-6 z-40 w-12 h-12 rounded-full sm:w-auto sm:h-auto sm:rounded-2xl p-0 sm:px-5 sm:py-3.5 bg-gradient-to-r from-emerald-600 via-teal-600 to-emerald-600 hover:from-emerald-500 hover:to-teal-500 text-white font-extrabold shadow-xl flex items-center justify-center sm:gap-3 transition-all duration-300 transform hover:scale-105 border border-white/30 cursor-pointer" title="Ask AI Property Advisor">
    <div class="relative flex items-center justify-center">
      <i data-lucide="sparkles" class="w-5 h-5 text-white"></i>
      <span class="absolute -top-1 -right-1 w-2.5 h-2.5 bg-white rounded-full animate-ping"></span>
      <span class="absolute -top-1 -right-1 w-2.5 h-2.5 bg-white rounded-full"></span>
    </div>
    <span class="hidden sm:inline text-xs uppercase tracking-wider font-extrabold">Ask AI Property Advisor</span>
  </button>"""

if old_ai_btn in content:
    content = content.replace(old_ai_btn, new_ai_btn, 1)
    print("Transformed AI Chat button to sleek mobile FAB.")

# 7. Optimize AI Chat Window on Mobile (Bottom-sheet style drawer)
old_chat_win = '<div id="aiChatWindow" class="fixed bottom-24 right-6 w-[430px] max-w-[calc(100vw-2rem)] h-[620px] max-h-[85vh]'
new_chat_win = '<div id="aiChatWindow" class="fixed bottom-4 sm:bottom-24 inset-x-2 sm:inset-x-auto sm:right-6 sm:w-[430px] h-[80vh] sm:h-[620px] max-h-[90vh]'

if old_chat_win in content:
    content = content.replace(old_chat_win, new_chat_win, 1)
    print("Optimized AI Chat window for mobile viewports.")

# 8. Add mobile search handler and touch swipe for PDP hero gallery in JS
mobile_js_helpers = """
    // Mobile Search Handlers
    function clearMobileSearch() {
      handleSearch('');
    }

    // Touch Swipe Support for PDP Media Gallery
    let pdpTouchStartX = 0;
    let pdpTouchEndX = 0;
    function setupPdpSwipeListeners() {
      const hero = document.getElementById('pdpHeroImage');
      if (!hero || hero._swipeBound) return;
      hero._swipeBound = true;
      hero.addEventListener('touchstart', (e) => {
        pdpTouchStartX = e.changedTouches[0].screenX;
      }, { passive: true });
      hero.addEventListener('touchend', (e) => {
        pdpTouchEndX = e.changedTouches[0].screenX;
        handlePdpSwipeGesture();
      }, { passive: true });
    }
    function handlePdpSwipeGesture() {
      const diff = pdpTouchEndX - pdpTouchStartX;
      if (Math.abs(diff) > 40) {
        if (diff < 0) {
          nextPdpPhoto();
        } else {
          prevPdpPhoto();
        }
      }
    }
"""

if 'function setupPdpSwipeListeners()' not in content:
    content = content.replace('function openPropertyDetail(auctionId, updateHistory = true) {', mobile_js_helpers + '\n    function openPropertyDetail(auctionId, updateHistory = true) {', 1)
    print("Injected mobile search and touch swipe listeners.")

# 9. In openPropertyDetail, dock the floating AI button safely above bottom bar on mobile
pdp_ai_position_fix = """      // Adjust AI floating button position on mobile when PDP is open to avoid covering bottom bar
      const aiBtn = document.getElementById('aiChatToggleBtn');
      if (aiBtn) {
        aiBtn.classList.remove('bottom-6');
        aiBtn.classList.add('bottom-20');
      }
      setupPdpSwipeListeners();"""

if 'aiBtn.classList.add(\'bottom-20\');' not in content:
    content = content.replace("currentDetailProp = p;", "currentDetailProp = p;\n" + pdp_ai_position_fix, 1)
    print("Added PDP AI button repositioning.")

# In closePropertyDetail, restore AI button position
close_ai_position_restore = """      const aiBtn = document.getElementById('aiChatToggleBtn');
      if (aiBtn) {
        aiBtn.classList.remove('bottom-20');
        aiBtn.classList.add('bottom-6');
      }"""

if 'aiBtn.classList.add(\'bottom-6\');' not in content:
    content = content.replace("currentDetailProp = null;", "currentDetailProp = null;\n" + close_ai_position_restore, 1)
    print("Added closePropertyDetail AI button restore.")

# 10. Update handleSearch to sync both desktop and mobile inputs
old_handle_search = """    function handleSearch(val) {
      searchQuery = val;
      applyFiltersAndSort(true);
    }"""

new_handle_search = """    function handleSearch(val) {
      searchQuery = val;
      const dSearch = document.getElementById('searchInput');
      const mSearch = document.getElementById('mobileSearchInput');
      const mClear = document.getElementById('mobileSearchClearBtn');
      if (dSearch && dSearch.value !== val) dSearch.value = val;
      if (mSearch && mSearch.value !== val) mSearch.value = val;
      if (mClear) mClear.classList.toggle('hidden', !val);
      applyFiltersAndSort(true);
    }"""

if old_handle_search in content:
    content = content.replace(old_handle_search, new_handle_search, 1)
    print("Synchronized desktop and mobile search inputs.")

# 11. In Leaflet initOrUpdatePdpMap, ensure map touch doesn't trap page scrolling on mobile
old_map_init = """      const map = L.map('pdpLeafletMap', {
        zoomControl: true,
        scrollWheelZoom: false
      }).setView([lat, lng], 14);"""

new_map_init = """      const isMobile = window.innerWidth < 640;
      const map = L.map('pdpLeafletMap', {
        zoomControl: !isMobile,
        scrollWheelZoom: false,
        dragging: !isMobile,
        touchZoom: false
      }).setView([lat, lng], 14);"""

if old_map_init in content:
    content = content.replace(old_map_init, new_map_init, 1)
    print("Updated Leaflet mini map mobile touch configuration.")

with open(INDEX_FILE, 'w', encoding='utf-8') as f:
    f.write(content)
print(f"Successfully saved {INDEX_FILE}")

with open(FRONTEND_INDEX_FILE, 'w', encoding='utf-8') as f:
    f.write(content)
print(f"Successfully synced {FRONTEND_INDEX_FILE}")
