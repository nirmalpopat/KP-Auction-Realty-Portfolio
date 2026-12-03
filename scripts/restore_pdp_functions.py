with open(r"e:\Projects\Bank Auction\repo\frontend\public\index.html", "r", encoding="utf-8") as f:
    html = f.read()

start_marker = "    function openPropertyDetail(auctionId, updateHistory = true) {"
end_marker = "    function handleHashChange() {"

s = html.find(start_marker)
e = html.find(end_marker)
assert s != -1 and e != -1 and e > s, f"Markers not found: s={s}, e={e}"

replacement = """    function openPropertyDetail(auctionId, updateHistory = true) {
      const p = allProperties.find(item => String(item.auctionId) === String(auctionId));
      if (!p) {
        console.warn('Property not found for ID:', auctionId);
        return;
      }
      currentDetailProp = p;

      // Adjust AI floating button position on mobile when PDP is open to avoid covering bottom bar
      const aiBtn = document.getElementById('aiChatToggleBtn');
      if (aiBtn) {
        aiBtn.classList.remove('bottom-6');
        aiBtn.classList.add('bottom-20');
      }
      setupPdpSwipeListeners();

      // Update URL hash for deep-linking & history
      if (updateHistory) {
        window.location.hash = `#/property/${p.auctionId}`;
      }

      // Switch views: hide catalog, show PDP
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
      }

      // Scroll smoothly to top
      window.scrollTo({ top: 0, behavior: 'smooth' });

      const rawPrice = p.rawPrice || parsePrice(p.reservePrice || p.priceText) || 0;
      const isPhys = (p.possessionType || '').toLowerCase().includes('physical');

      // 1. Breadcrumbs & Sticky Top Header
      const bLoc = document.getElementById('pdpBreadcrumbLocality');
      const bId = document.getElementById('pdpBreadcrumbId');
      const hTitle = document.getElementById('pdpHeaderTitle');
      const topPortal = document.getElementById('pdpTopPortalLink');
      if (bLoc) bLoc.textContent = p.branch || 'Ahmedabad';
      if (bId) bId.textContent = `#${p.auctionId}`;
      if (hTitle) hTitle.textContent = p.title;
      if (topPortal) topPortal.href = p.officialBankUrl || p.detailUrl || '#';

      // Bookmark status
      updatePdpBookmarkButton(isPropertySaved(p.auctionId));

      // Re-Auction Banner
      const reBanner = document.getElementById('pdpReAuctionBanner');
      if (reBanner) {
        if ((p.reAuctionCount || 1) > 1) {
          reBanner.classList.remove('hidden');
          const rTitle = document.getElementById('pdpReAuctionTitle');
          const rDesc = document.getElementById('pdpReAuctionDesc');
          const rBadge = document.getElementById('pdpReAuctionBadge');
          const pct = p.markdownPercentage || 15;
          if (rTitle) rTitle.textContent = `${p.reAuctionCount === 2 ? '2nd' : '3rd'} Re-Auction Opportunity (-${pct}% Markdown)`;
          if (rDesc) rDesc.textContent = `Reserve price reduced under SARFAESI Rule 9(1) from ${p.previousReservePrice || 'Original Valuation'} to ${p.reservePrice || p.priceText}.`;
          if (rBadge) rBadge.textContent = `SAVE ${pct}%`;
        } else {
          reBanner.classList.add('hidden');
        }
      }

      // Hero Possession Badge
      const heroPoss = document.getElementById('pdpHeroBadgePossession');
      if (heroPoss) {
        heroPoss.className = isPhys
          ? 'px-2.5 py-1 text-[11px] font-bold rounded-xl border backdrop-blur-md shadow-sm bg-emerald-50 text-emerald-800 border-emerald-300 flex items-center gap-1.5'
          : 'px-2.5 py-1 text-[11px] font-bold rounded-xl border backdrop-blur-md shadow-sm bg-amber-50 text-amber-800 border-amber-300 flex items-center gap-1.5';
        heroPoss.innerHTML = `<i data-lucide="${isPhys ? 'key' : 'file-text'}" class="w-3.5 h-3.5"></i><span>${isPhys ? 'Physical Possession' : 'Symbolic Possession'}</span>`;
      }

      // Description & Architectural Specs
      const fullDesc = document.getElementById('pdpFullDescription');
      if (fullDesc) fullDesc.textContent = p.description || p.title;
      const specFloor = document.getElementById('pdpSpecFloor');
      if (specFloor) specFloor.textContent = p.assetCategory === 'Commercial' ? 'Commercial Floor' : (p.assetCategory === 'Land' ? 'Plot / Land Parcel' : 'Residential Unit');

      // Populate all modular sections
      setupPdpPhotos(p);
      populatePdpKeyAttributes(p, rawPrice);
      setupPdpTimetable(p);
      populatePdpDeepDossier(p, rawPrice);
      populatePdpBoundaries(p);
      populatePdpDueDiligence(p);
      populatePdpAiScorecard(p);
      populatePdpJantriCosts(p, rawPrice);

      // Bidding Simulator init
      const di = p.deepIntelligence || (p.aiDueDiligence && p.aiDueDiligence.deepIntelligence) || {};
      const bm = di.biddingMechanics || {};
      currentPropertyBasePrice = rawPrice;
      currentPropertyBidStep = Number(bm.incrementPrice || p.bidIncrement) || Math.max(10000, Math.round(rawPrice * 0.01));
      currentSimulatedStep = 0;
      updatePdpBiddingSim();

      // GIS Map, Documents, Sidebar, EMI, Similar Properties
      initOrUpdatePdpMap(p);
      populatePdpNoticeDocuments(p);
      populatePdpSidebar(p, rawPrice);
      initPdpEmi(rawPrice);
      renderPdpSimilar(p);

      // Mobile Persistent Bottom Bar
      const mPrice = document.getElementById('pdpMobilePrice');
      const mCall = document.getElementById('pdpMobileCallBtn');
      const mBid = document.getElementById('pdpMobileBidBtn');
      const insp = di.siteInspection || {};
      const phone = insp.coordinatorMobile || p.primaryPhone || p.bankNodalHelpline || '18001025000';
      if (mPrice) mPrice.textContent = p.reservePrice || p.priceText || 'N/A';
      if (mCall) mCall.href = `tel:${phone.replace(/[^0-9+]/g, '')}`;
      if (mBid) mBid.href = p.officialBankUrl || p.detailUrl || '#';

      if (window.lucide) lucide.createIcons();
    }

    function closePropertyDetail(updateHistory = true) {
      currentDetailProp = null;
      if (pdpCountdownInterval) {
        clearInterval(pdpCountdownInterval);
        pdpCountdownInterval = null;
      }

      if (updateHistory && window.location.hash.includes('property/')) {
        history.pushState("", document.title, window.location.pathname + window.location.search);
      }

      const catalogSec = document.getElementById('catalogViewSection');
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
      if (infiniteSec) infiniteSec.classList.remove('hidden');

      if (window.lucide) lucide.createIcons();
    }

"""

html = html[:s] + replacement + html[e:]
with open(r"e:\Projects\Bank Auction\repo\frontend\public\index.html", "w", encoding="utf-8") as f:
    f.write(html)
print("Restored openPropertyDetail and closePropertyDetail successfully!")
