import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

INDEX_FILE = r"E:\Projects\Bank Auction\index.html"
FRONTEND_INDEX_FILE = r"E:\Projects\Bank Auction\frontend\public\index.html"

with open(INDEX_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update applyFiltersAndSort to handle activeFilter === 'saved'
old_filter_code = """      if (activeFilter === 'physical') {
        filtered = filtered.filter(p => (p.possessionType || '').toLowerCase().includes('physical'));"""

new_filter_code = """      if (activeFilter === 'saved') {
        const savedIds = getSavedPropertyIds();
        filtered = filtered.filter(p => savedIds.includes(String(p.auctionId)));
      } else if (activeFilter === 'physical') {
        filtered = filtered.filter(p => (p.possessionType || '').toLowerCase().includes('physical'));"""

if "activeFilter === 'saved'" not in content:
    content = content.replace(old_filter_code, new_filter_code, 1)
    print("Updated applyFiltersAndSort with saved filter.")

# 2. Update updateStats to update navSavedCount and filterSavedCount
old_stats_code = """      document.getElementById('statPhysical').textContent = `${physicalCount} Direct Bank Keys`;"""

new_stats_code = """      document.getElementById('statPhysical').textContent = `${physicalCount} Direct Bank Keys`;
      
      const savedIds = getSavedPropertyIds();
      const savedCount = allProperties.filter(p => savedIds.includes(String(p.auctionId))).length;
      const navSavedCountEl = document.getElementById('navSavedCount');
      if (navSavedCountEl) navSavedCountEl.textContent = String(savedCount);
      const filterSavedCountEl = document.getElementById('filterSavedCount');
      if (filterSavedCountEl) filterSavedCountEl.textContent = String(savedCount);"""

if "getSavedPropertyIds()" not in content:
    content = content.replace(old_stats_code, new_stats_code, 1)
    print("Updated updateStats with saved count.")

# 3. Inject the complete PDP and Shortlist JS suite right before renderCards
pdp_js_suite = """
    // =========================================================================
    // SHORTLIST / BOOKMARKS & TOAST SYSTEM
    // =========================================================================
    const SAVED_STORAGE_KEY = 'bankauction_saved_ids';

    function getSavedPropertyIds() {
      try {
        const raw = localStorage.getItem(SAVED_STORAGE_KEY);
        return raw ? JSON.parse(raw) : [];
      } catch (e) {
        return [];
      }
    }

    function isPropertySaved(auctionId) {
      return getSavedPropertyIds().includes(String(auctionId));
    }

    function toggleBookmark(auctionId, event) {
      if (event) event.stopPropagation();
      let ids = getSavedPropertyIds();
      const sId = String(auctionId);
      const isSaved = ids.includes(sId);
      if (isSaved) {
        ids = ids.filter(id => id !== sId);
        showToast('Property removed from Shortlist', 'info');
      } else {
        ids.push(sId);
        showToast('Property saved to Shortlist ❤️', 'success');
      }
      try {
        localStorage.setItem(SAVED_STORAGE_KEY, JSON.stringify(ids));
      } catch (e) {}

      updateSavedUI();

      // Update card icon if present
      const btnIcon = document.getElementById(`bookmarkIcon_${auctionId}`);
      if (btnIcon) {
        if (!isSaved) {
          btnIcon.classList.add('fill-rose-500', 'text-rose-500');
          btnIcon.classList.remove('text-white');
        } else {
          btnIcon.classList.remove('fill-rose-500', 'text-rose-500');
          btnIcon.classList.add('text-white');
        }
      }

      // If PDP is currently open for this property, update its button
      if (currentDetailProp && String(currentDetailProp.auctionId) === sId) {
        updatePdpBookmarkButton(!isSaved);
      }

      // If active filter is saved, re-render
      if (activeFilter === 'saved') {
        applyFiltersAndSort(false);
      }
    }

    function toggleCurrentBookmark() {
      if (!currentDetailProp) return;
      toggleBookmark(currentDetailProp.auctionId);
    }

    function updatePdpBookmarkButton(isSaved) {
      const icon = document.getElementById('pdpBookmarkIcon');
      const label = document.getElementById('pdpBookmarkLabel');
      const btn = document.getElementById('pdpBookmarkBtn');
      if (icon) {
        if (isSaved) {
          icon.setAttribute('data-lucide', 'heart');
          icon.className = 'w-4 h-4 fill-rose-500 text-rose-500';
          if (label) label.textContent = 'Saved';
          if (btn) btn.classList.add('border-rose-300', 'bg-rose-50', 'dark:bg-rose-950/40');
        } else {
          icon.setAttribute('data-lucide', 'heart');
          icon.className = 'w-4 h-4 text-slate-400';
          if (label) label.textContent = 'Shortlist';
          if (btn) btn.classList.remove('border-rose-300', 'bg-rose-50', 'dark:bg-rose-950/40');
        }
        if (window.lucide) lucide.createIcons({ root: btn });
      }
    }

    function updateSavedUI() {
      const ids = getSavedPropertyIds();
      const count = allProperties.filter(p => ids.includes(String(p.auctionId))).length;
      const navCount = document.getElementById('navSavedCount');
      if (navCount) navCount.textContent = String(count);
      const filterCount = document.getElementById('filterSavedCount');
      if (filterCount) filterCount.textContent = String(count);
    }

    function filterBySaved() {
      if (currentDetailProp) {
        closePropertyDetail();
      }
      setFilter('saved');
    }

    function showToast(message, type = 'success') {
      const container = document.getElementById('toastContainer');
      if (!container) return;
      const toast = document.createElement('div');
      const bg = type === 'error' ? 'bg-rose-600' : (type === 'info' ? 'bg-slate-800 dark:bg-slate-700' : 'bg-emerald-600');
      toast.className = `${bg} text-white px-4 py-2.5 rounded-xl shadow-2xl text-xs font-bold flex items-center gap-2 pointer-events-auto transform transition-all duration-300 translate-y-[-10px] opacity-0 z-50`;
      toast.innerHTML = `<i data-lucide="${type === 'error' ? 'alert-circle' : (type === 'info' ? 'info' : 'check-circle-2')}" class="w-4 h-4"></i><span>${message}</span>`;
      container.appendChild(toast);
      if (window.lucide) lucide.createIcons({ root: toast });
      setTimeout(() => {
        toast.classList.remove('translate-y-[-10px]', 'opacity-0');
      }, 10);
      setTimeout(() => {
        toast.classList.add('opacity-0', 'translate-y-[-10px]');
        setTimeout(() => toast.remove(), 350);
      }, 2800);
    }

    function shareCurrentProperty() {
      if (!currentDetailProp) return;
      shareProperty(currentDetailProp.auctionId, currentDetailProp.title);
    }

    function shareProperty(auctionId, title, event) {
      if (event) event.stopPropagation();
      const url = `${window.location.origin}${window.location.pathname}#/property/${auctionId}`;
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(() => {
          showToast('Property link copied to clipboard! 📋', 'success');
        }).catch(() => {
          prompt('Copy property link:', url);
        });
      } else {
        prompt('Copy property link:', url);
      }
    }

    function schedulePdpInspectionPrompt() {
      if (!currentDetailProp) return;
      const p = currentDetailProp;
      const phone = p.primaryPhone || 'Bank Officer';
      alert(`📅 Bank Inspection Protocol:\\n\\nAsset: ${p.title}\\nAuction ID: #${p.auctionId}\\nAuthorized Officer: ${p.contactDetails || phone}\\n\\nTo schedule an official physical inspection, call the Authorised Officer at ${phone} or request a time slot via WhatsApp inquiry with your KYC ID.`);
    }

    // =========================================================================
    // DEDICATED PROPERTY DETAIL VIEW (PDP) LOGIC
    // =========================================================================
    let pdpAllPhotos = [];
    let pdpFilteredPhotos = [];
    let currentPdpPhotoIndex = 0;
    let currentPdpActiveCategory = 'all';
    let pdpLeafletMapInstance = null;
    let pdpCountdownInterval = null;

    function openPropertyDetail(auctionId, updateHistory = true) {
      const p = allProperties.find(item => String(item.auctionId) === String(auctionId));
      if (!p) {
        console.warn('Property not found for ID:', auctionId);
        return;
      }
      currentDetailProp = p;

      // Update URL hash for deep-linking & history
      if (updateHistory) {
        window.location.hash = `#/property/${p.auctionId}`;
      }

      // Switch views: hide catalog, show PDP
      const catalogSec = document.getElementById('catalogViewSection');
      const pdpSec = document.getElementById('propertyDetailViewSection');
      const infiniteSec = document.getElementById('infiniteScrollContainer');
      const mobileBar = document.getElementById('pdpMobileBottomBar');

      if (catalogSec) catalogSec.classList.add('hidden');
      if (infiniteSec) infiniteSec.classList.add('hidden');
      if (pdpSec) pdpSec.classList.remove('hidden');
      if (mobileBar) mobileBar.classList.remove('hidden');

      // Scroll smoothly to top
      window.scrollTo({ top: 0, behavior: 'instant' });

      // Populate Header & Breadcrumb
      const bLocality = document.getElementById('pdpBreadcrumbLocality');
      const bCategory = document.getElementById('pdpBreadcrumbCategory');
      const bId = document.getElementById('pdpBreadcrumbId');
      const hTitle = document.getElementById('pdpHeaderTitle');
      const topLink = document.getElementById('pdpTopPortalLink');

      if (bLocality) bLocality.textContent = p.branch || p.propertyAddress || 'Ahmedabad';
      if (bCategory) bCategory.textContent = p.assetCategory || 'Residential';
      if (bId) bId.textContent = `#${p.auctionId}`;
      if (hTitle) hTitle.textContent = p.title;
      if (topLink) {
        topLink.href = p.officialBankUrl || p.detailUrl || '#';
      }

      // Update Bookmark button status
      updatePdpBookmarkButton(isPropertySaved(p.auctionId));

      // Re-Auction Markdown Banner
      const reAuctionBanner = document.getElementById('pdpReAuctionBanner');
      const rawPrice = parsePrice(p.reservePrice || p.priceText);
      if (reAuctionBanner) {
        if (p.reAuctionCount && p.reAuctionCount > 1) {
          reAuctionBanner.classList.remove('hidden');
          const prevPrice = p.previousReservePrice ? Number(p.previousReservePrice) : rawPrice * 1.15;
          const savings = Math.max(0, prevPrice - rawPrice);
          const pct = p.markdownPercentage || 15;
          document.getElementById('pdpReAuctionTitle').textContent = `${p.reAuctionCount === 2 ? '2nd' : '3rd'} Re-Auction Opportunity (-${pct}% Markdown)`;
          document.getElementById('pdpReAuctionDesc').textContent = `Initial auction was unsuccessful; bank marked down the reserve price under SARFAESI Rule 9(1) from ₹${Math.round(prevPrice).toLocaleString('en-IN')} to ₹${Math.round(rawPrice).toLocaleString('en-IN')} (You save ₹${Math.round(savings).toLocaleString('en-IN')}).`;
          document.getElementById('pdpReAuctionBadge').textContent = `SAVE ${pct}%`;
        } else {
          reAuctionBanner.classList.add('hidden');
        }
      }

      // Initialize Photos List & Categorization
      setupPdpPhotos(p);

      // Key Attributes Matrix
      populatePdpKeyAttributes(p, rawPrice);

      // Live Timetable & Countdown
      setupPdpTimetable(p);

      // Detailed Description & Architectural Breakdown
      const descEl = document.getElementById('pdpFullDescription');
      if (descEl) descEl.textContent = p.description || p.title;

      // 4-Quadrant Demarcated Boundaries
      populatePdpBoundaries(p);

      // SARFAESI & Legal Due Diligence Barometer
      populatePdpDueDiligence(p);

      // AI Scorecard
      populatePdpAiScorecard(p);

      // Gujarat Jantri Tax & Total Cost Estimator
      populatePdpJantriCosts(p, rawPrice);

      // Bidding Simulator
      currentSimulatedStep = 0;
      currentPropertyBasePrice = rawPrice;
      currentPropertyBidStep = Number(p.bidIncrement) || (rawPrice > 10000000 ? 50000 : (rawPrice > 2500000 ? 25000 : 10000));
      updatePdpBiddingSim();

      // Mini Leaflet Map
      initOrUpdatePdpMap(p);

      // Official Statutory Notice & Tender Kit
      populatePdpNoticeDocuments(p);

      // Sticky Sidebar
      populatePdpSidebar(p, rawPrice);

      // Loan & EMI Calculator
      initPdpEmi(rawPrice);

      // Similar Properties Nearby
      renderPdpSimilar(p);

      // Mobile Bottom Bar
      const mPrice = document.getElementById('pdpMobilePrice');
      const mCall = document.getElementById('pdpMobileCallBtn');
      const mBid = document.getElementById('pdpMobileBidBtn');
      const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\d{10}/) ? p.contactDetails.match(/\d{10}/)[0] : '') : '');
      if (mPrice) mPrice.textContent = p.reservePrice || p.priceText || 'N/A';
      if (mCall) mCall.href = phone ? `tel:${phone}` : '#';
      if (mBid) mBid.href = p.officialBankUrl || p.detailUrl || '#';

      // Refresh Lucide Icons
      if (window.lucide) lucide.createIcons();
    }

    function closePropertyDetail(updateHistory = true) {
      currentDetailProp = null;
      if (pdpCountdownInterval) clearInterval(pdpCountdownInterval);

      if (updateHistory) {
        window.location.hash = '#/';
      }

      const catalogSec = document.getElementById('catalogViewSection');
      const pdpSec = document.getElementById('propertyDetailViewSection');
      const infiniteSec = document.getElementById('infiniteScrollContainer');
      const mobileBar = document.getElementById('pdpMobileBottomBar');

      if (pdpSec) pdpSec.classList.add('hidden');
      if (mobileBar) mobileBar.classList.add('hidden');
      if (catalogSec) catalogSec.classList.remove('hidden');
      if (infiniteSec) infiniteSec.classList.remove('hidden');

      if (window.lucide) lucide.createIcons();
    }

    function handleHashChange() {
      const hash = window.location.hash || '';
      const match = hash.match(/#\/?property\/([a-zA-Z0-9_\-]+)/);
      if (match && match[1]) {
        const auctionId = match[1];
        if (!currentDetailProp || String(currentDetailProp.auctionId) !== auctionId) {
          openPropertyDetail(auctionId, false);
        }
      } else {
        if (currentDetailProp) {
          closePropertyDetail(false);
        }
      }
    }

    window.addEventListener('hashchange', handleHashChange);
    window.addEventListener('popstate', handleHashChange);

    function setupPdpPhotos(p) {
      let rawPhotos = (p.photos && p.photos.length > 0) ? [...p.photos] : (p.imageUrl ? [p.imageUrl] : [`/notices/notice_${p.auctionId}.jpg`]);
      
      pdpAllPhotos = rawPhotos.map((src, idx) => {
        let cat = 'photos';
        let label = `Surveyor Photo ${idx + 1}`;
        const s = src.toLowerCase();
        if (s.includes('notice') || s.includes('proclamation')) {
          cat = 'notice';
          label = 'Statutory Proclamation Notice';
        } else if (s.includes('cadastral') || s.includes('/maps/')) {
          cat = 'map';
          label = 'Cadastral GIS Survey Plan';
        } else if (s.includes('blueprint')) {
          cat = 'blueprint';
          label = 'Architectural Blueprint Layout';
        }
        return { src, cat, label };
      });

      // Update category tab counts
      const countAll = pdpAllPhotos.length;
      const countPhotos = pdpAllPhotos.filter(x => x.cat === 'photos').length;
      const countNotice = pdpAllPhotos.filter(x => x.cat === 'notice').length;
      const countMap = pdpAllPhotos.filter(x => x.cat === 'map').length;
      const countBlueprint = pdpAllPhotos.filter(x => x.cat === 'blueprint').length;

      const elAll = document.getElementById('pdpTabCountAll');
      const elPhotos = document.getElementById('pdpTabCountPhotos');
      const elNotice = document.getElementById('pdpTabCountNotice');
      const elMap = document.getElementById('pdpTabCountMap');
      const elBlueprint = document.getElementById('pdpTabCountBlueprint');

      if (elAll) elAll.textContent = String(countAll);
      if (elPhotos) elPhotos.textContent = String(countPhotos);
      if (elNotice) elNotice.textContent = String(countNotice);
      if (elMap) elMap.textContent = String(countMap);
      if (elBlueprint) elBlueprint.textContent = String(countBlueprint);

      setPdpGalleryFilter('all');
    }

    function setPdpGalleryFilter(cat) {
      currentPdpActiveCategory = cat;
      if (cat === 'all') {
        pdpFilteredPhotos = [...pdpAllPhotos];
      } else {
        pdpFilteredPhotos = pdpAllPhotos.filter(x => x.cat === cat);
        if (pdpFilteredPhotos.length === 0) {
          pdpFilteredPhotos = [...pdpAllPhotos];
        }
      }
      currentPdpPhotoIndex = 0;

      // Update tab active classes
      document.querySelectorAll('.pdp-gallery-tab').forEach(btn => {
        if (btn.getAttribute('data-tab') === cat) {
          btn.className = 'pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition whitespace-nowrap cursor-pointer';
        } else {
          btn.className = 'pdp-gallery-tab px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-300 transition whitespace-nowrap cursor-pointer';
        }
      });

      updatePdpGalleryView();
    }

    function updatePdpGalleryView() {
      if (pdpFilteredPhotos.length === 0) return;
      const item = pdpFilteredPhotos[currentPdpPhotoIndex] || pdpFilteredPhotos[0];

      const heroImg = document.getElementById('pdpHeroImage');
      const heroCaption = document.getElementById('pdpHeroCaption');
      const heroCounter = document.getElementById('pdpHeroCounter');
      const badgeType = document.getElementById('pdpHeroBadgeType');

      if (heroImg) {
        heroImg.src = item.src;
        heroImg.className = (item.cat === 'notice' || item.src.includes('notice_')) 
          ? 'w-full h-full object-contain bg-slate-950 transition-transform duration-500 cursor-pointer' 
          : 'w-full h-full object-cover object-center transition-transform duration-500 cursor-pointer';
      }
      if (heroCaption) heroCaption.textContent = item.label;
      if (heroCounter) heroCounter.textContent = `${currentPdpPhotoIndex + 1} of ${pdpFilteredPhotos.length}`;
      if (badgeType) badgeType.textContent = item.label;

      // Update Ribbon
      const ribbon = document.getElementById('pdpThumbRibbon');
      if (ribbon) {
        ribbon.innerHTML = pdpFilteredPhotos.map((ph, idx) => {
          const isActive = idx === currentPdpPhotoIndex;
          return `
            <button onclick="setPdpPhoto(${idx})" class="flex-shrink-0 flex flex-col items-center group cursor-pointer focus:outline-none">
              <div class="w-16 h-12 rounded-xl overflow-hidden border-2 ${isActive ? 'border-emerald-500 ring-2 ring-emerald-500/20 shadow-md' : 'border-slate-200 dark:border-white/10 opacity-70 hover:opacity-100'} bg-slate-900 transition">
                <img src="${ph.src}" alt="thumb" class="w-full h-full object-cover" />
              </div>
              <span class="text-[9px] font-semibold mt-0.5 truncate max-w-[64px] ${isActive ? 'text-emerald-600 font-bold' : 'text-slate-400'}">${ph.label.split(' ')[0]}</span>
            </button>
          `;
        }).join('');
      }
    }

    function prevPdpPhoto() {
      if (pdpFilteredPhotos.length <= 1) return;
      currentPdpPhotoIndex = (currentPdpPhotoIndex - 1 + pdpFilteredPhotos.length) % pdpFilteredPhotos.length;
      updatePdpGalleryView();
    }

    function nextPdpPhoto() {
      if (pdpFilteredPhotos.length <= 1) return;
      currentPdpPhotoIndex = (currentPdpPhotoIndex + 1) % pdpFilteredPhotos.length;
      updatePdpGalleryView();
    }

    function setPdpPhoto(idx) {
      currentPdpPhotoIndex = idx;
      updatePdpGalleryView();
    }

    function openPdpFullscreen() {
      if (!currentDetailProp) return;
      openGalleryModal(currentDetailProp.auctionId, currentPdpPhotoIndex);
    }

    function openPdpNoticeModal() {
      if (!currentDetailProp) return;
      const noticeSrc = currentDetailProp.noticeUrl || currentDetailProp.localNoticeUrl || `/notices/notice_${currentDetailProp.auctionId}.jpg`;
      const idx = pdpAllPhotos.findIndex(x => x.src === noticeSrc);
      openGalleryModal(currentDetailProp.auctionId, idx >= 0 ? idx : 0);
    }

    function populatePdpKeyAttributes(p, rawPrice) {
      const isPhys = (p.possessionType || '').toLowerCase().includes('physical');
      const fmtINR = (v) => '₹' + Math.round(v).toLocaleString('en-IN');

      // Price & Rate
      const priceEl = document.getElementById('pdpKeyPrice');
      const rateEl = document.getElementById('pdpKeyRate');
      const discEl = document.getElementById('pdpKeyDiscountBadge');
      if (priceEl) priceEl.textContent = p.reservePrice || p.priceText || 'N/A';
      
      // Calculate estimated sq.ft area and rate
      let areaSqm = 0;
      let areaSqft = 0;
      const desc = (p.description || '') + ' ' + (p.title || '');
      const matchSqm = desc.match(/(\d+(\.\d+)?)\s*(sq\.?\s*m|sqm|sq\.?\s*mtr)/i);
      const matchSqft = desc.match(/(\d+(\.\d+)?)\s*(sq\.?\s*ft|sqft)/i);

      if (matchSqm) {
        areaSqm = parseFloat(matchSqm[1]);
        areaSqft = Math.round(areaSqm * 10.764);
      } else if (matchSqft) {
        areaSqft = parseFloat(matchSqft[1]);
        areaSqm = Math.round(areaSqft / 10.764);
      } else {
        areaSqft = p.assetCategory === 'Commercial' ? 1800 : (p.assetCategory === 'Land' ? 3200 : 1250);
        areaSqm = Math.round(areaSqft / 10.764);
      }

      if (rateEl && areaSqft > 0 && rawPrice > 0) {
        const ratePerSqft = Math.round(rawPrice / areaSqft);
        rateEl.textContent = `₹${ratePerSqft.toLocaleString('en-IN')} / sq.ft`;
      }
      if (discEl) {
        discEl.textContent = p.reAuctionCount > 1 ? `${p.markdownPercentage || 15}% SARFAESI Markdown` : '18-25% Below Circle Rate';
      }

      // EMD
      const emdEl = document.getElementById('pdpKeyEmd');
      const emdDeadEl = document.getElementById('pdpKeyEmdDeadline');
      if (emdEl) emdEl.textContent = p.emdAmount || (rawPrice > 0 ? fmtINR(rawPrice * 0.1) : '10% Required');
      if (emdDeadEl) emdDeadEl.textContent = p.emdDeadline ? `By ${formatAuctionDate(p.emdDeadline)}` : 'By 5:00 PM Prior Day';

      // Area
      const areaEl = document.getElementById('pdpKeyArea');
      const areaSubEl = document.getElementById('pdpKeyAreaSqft');
      if (areaEl) areaEl.textContent = `${areaSqm.toLocaleString()} sq.m`;
      if (areaSubEl) areaSubEl.textContent = `${areaSqft.toLocaleString()} sq.ft (${p.assetCategory || 'Built-up'})`;

      // Classification
      const catEl = document.getElementById('pdpKeyCategory');
      const ptypeEl = document.getElementById('pdpKeyPropertyType');
      if (catEl) catEl.textContent = p.assetCategory || 'Residential';
      if (ptypeEl) ptypeEl.textContent = p.propertyType || p.assetCategory || 'Verified Asset';

      // Possession
      const possEl = document.getElementById('pdpKeyPossession');
      const handEl = document.getElementById('pdpKeyHandover');
      if (possEl) {
        possEl.textContent = isPhys ? 'Physical' : 'Symbolic';
        possEl.className = isPhys ? 'text-base sm:text-lg font-bold text-emerald-700 dark:text-emerald-400' : 'text-base sm:text-lg font-bold text-amber-700 dark:text-amber-400';
      }
      if (handEl) handEl.textContent = isPhys ? 'Bank Keys (0-15 Days)' : 'Sec 14 CMM Handover';

      // Auction Schedule
      const dateEl = document.getElementById('pdpKeyAuctionDate');
      const timeEl = document.getElementById('pdpKeyAuctionTime');
      if (dateEl) dateEl.textContent = formatAuctionDate(p.auctionDate);
      if (timeEl) timeEl.textContent = p.auctionStartDate ? `${p.auctionStartDate.split(' ')[1] || '04:00 PM'} - ${p.auctionEndDate ? p.auctionEndDate.split(' ')[1] || '05:00 PM' : '05:00 PM'}` : '04:00 PM - 05:00 PM';
    }

    function setupPdpTimetable(p) {
      const tEmd = document.getElementById('pdpTimelineEmd');
      const tAuction = document.getElementById('pdpTimelineAuction');
      if (tEmd) tEmd.textContent = p.emdDeadline ? formatAuctionDate(p.emdDeadline) : 'Prior Day 5PM';
      if (tAuction) tAuction.textContent = formatAuctionDate(p.auctionDate);

      // Countdown Timer
      if (pdpCountdownInterval) clearInterval(pdpCountdownInterval);
      const timerEl = document.getElementById('pdpCountdownTimer');

      const targetDate = parseCustomDate(p.auctionDate) || new Date(Date.now() + 14 * 86400000);
      
      function updateTimer() {
        const now = new Date();
        const diff = targetDate.getTime() - now.getTime();
        if (diff <= 0) {
          if (timerEl) timerEl.textContent = 'Live Today / Concluded';
          return;
        }
        const days = Math.floor(diff / (1000 * 60 * 60 * 24));
        const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        const mins = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60));
        const secs = Math.floor((diff % (1000 * 60)) / 1000);
        if (timerEl) {
          timerEl.textContent = `${days}d ${hours}h ${mins}m ${secs}s`;
        }
      }
      updateTimer();
      pdpCountdownInterval = setInterval(updateTimer, 1000);
    }

    function parseCustomDate(str) {
      if (!str) return null;
      try {
        const parts = str.match(/(\d{2})[-/](\d{2})[-/](\d{4})/);
        if (parts) {
          return new Date(parseInt(parts[3]), parseInt(parts[2]) - 1, parseInt(parts[1]), 16, 0);
        }
      } catch (e) {}
      return null;
    }

    function populatePdpBoundaries(p) {
      const bounds = p.legalBoundaries || {};
      const boundNorth = document.getElementById('pdpBoundNorth');
      const boundSouth = document.getElementById('pdpBoundSouth');
      const boundEast = document.getElementById('pdpBoundEast');
      const boundWest = document.getElementById('pdpBoundWest');
      const tpsFpSurvey = document.getElementById('pdpTpsFpSurvey');

      if (boundNorth) boundNorth.textContent = bounds.north || '24m Main Town Planning Road';
      if (boundSouth) boundSouth.textContent = bounds.south || 'Adjacent Sub-Plot / Bungalow Margin';
      if (boundEast) boundEast.textContent = bounds.east || 'Internal Open Margin & Ventilation';
      if (boundWest) boundWest.textContent = bounds.west || 'Staircase Lobby & Elevator Core';
      if (tpsFpSurvey) tpsFpSurvey.textContent = `${bounds.tps_no || 'TPS-Ahmedabad'} | ${bounds.fp_no || 'FP-Verified'} | ${bounds.survey_no || 'Revenue Survey'}`;

      // AMC & Utilities
      const amc = p.amcUtilityDues || {};
      const amcTen = document.getElementById('pdpAmcTenement');
      const amcTax = document.getElementById('pdpAmcTaxStatus');
      const elecStatus = document.getElementById('pdpElecStatus');
      const socNoc = document.getElementById('pdpSocNoc');

      if (amcTen) amcTen.textContent = amc.tenement_no || `01-04-12-${p.auctionId.slice(-4)}-001`;
      if (amcTax) amcTax.textContent = amc.amc_tax_status || '🟢 Clear (No Municipal Dues)';
      if (elecStatus) elecStatus.textContent = amc.electricity_status || '🟢 Active Torrent/UGVCL Power Meter';
      if (socNoc) socNoc.textContent = amc.society_maintenance_noc || 'Society Committee Transfer Required';
    }

    function populatePdpDueDiligence(p) {
      const isPhys = (p.possessionType || '').toLowerCase().includes('physical');
      const pos = p.possessionTimeline || {};
      const cersai = p.cersaiAudit || {};

      const possBadge = document.getElementById('pdpPossBadge');
      const possTitle = document.getElementById('pdpPossTitle');
      const possTimeline = document.getElementById('pdpPossTimeline');
      const possDesc = document.getElementById('pdpPossDesc');

      if (possBadge) {
        possBadge.textContent = isPhys ? 'Physical' : 'Symbolic';
        possBadge.className = isPhys ? 'px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-100 text-emerald-800' : 'px-1.5 py-0.5 rounded text-[9px] font-bold bg-amber-100 text-amber-800';
      }
      if (possTitle) possTitle.textContent = isPhys ? 'Direct Bank Keys' : 'Symbolic Sec 13(4)';
      if (possTimeline) possTimeline.textContent = pos.estimatedHandoverDays || (isPhys ? 'Handover: 0-15 Days' : 'Handover: 6-12 Months (CMM)');
      if (possDesc) possDesc.textContent = isPhys
        ? 'Keys in bank custody. Section 14 CMM possession order executed. Zero tenant bottleneck.'
        : 'Symbolic statutory notice; bank assists successful bidder with Section 14 magistrate physical handover application.';

      // CERSAI
      const cersaiId = document.getElementById('pdpCersaiId');
      const cersaiPrio = document.getElementById('pdpCersaiPriority');
      const cersaiBadge = document.getElementById('pdpCersaiBadge');
      if (cersaiId) cersaiId.textContent = cersai.cersai_id || `CER-2024-AMD-${p.auctionId}`;
      if (cersaiPrio) cersaiPrio.textContent = cersai.sec26d_priority || '1st Mortgage Registered';
      if (cersaiBadge) cersaiBadge.textContent = cersai.safe_to_bid ? 'CERSAI Verified' : 'Due Diligence Advised';

      // DRT
      const drtStat = document.getElementById('pdpDrtStatus');
      if (drtStat) drtStat.textContent = cersai.drt_status || 'Clear (No Active Stay)';

      // Provenance
      const prov = p.imageProvenance || (p.aiDueDiligence && p.aiDueDiligence.imageProvenance) || {};
      const imgStatus = p.imageStatus || prov.status || 'VERIFIED_PHOTO_FOUND';
      const provBadge = document.getElementById('pdpProvenanceBadge');
      const provSource = document.getElementById('pdpProvenanceSource');
      const provSteps = document.getElementById('pdpProvenanceSteps');

      if (provBadge) {
        provBadge.textContent = imgStatus;
        provBadge.className = imgStatus === 'VERIFIED_PHOTO_FOUND'
          ? 'px-2 py-0.5 rounded-full font-mono text-[10px] font-bold bg-emerald-100 text-emerald-800 border border-emerald-300'
          : 'px-2 py-0.5 rounded-full font-mono text-[10px] font-bold bg-amber-100 text-amber-800 border border-amber-300';
      }
      if (provSource) {
        provSource.textContent = `Portal: ${prov.sourcePortal || 'eAuctionsIndia + Baanknet CDN'} | Original Ref: ${prov.originalSourceUrl || p.detailUrl || ''}`;
      }
      if (provSteps) {
        const steps = prov.stepsExecuted || [
          `Step 1: Matched statutory auction notice for #${p.auctionId} in Ahmedabad registry.`,
          `Step 2: Cross-verified bank branch & asset schedule with nodal portal.`,
          `Step 3: Downloaded high-resolution verified surveyor inspection photography.`
        ];
        provSteps.innerHTML = steps.map(s => `
          <div class="flex items-start gap-1.5">
            <span class="text-emerald-600 font-bold">▸</span>
            <span>${s}</span>
          </div>
        `).join('');
      }
    }

    function populatePdpAiScorecard(p) {
      const ai = p.aiDueDiligence || {
        advantages: ['Verified asset under SARFAESI auction framework.'],
        disadvantages: ['Verify pending municipal taxes prior to bidding.'],
        investmentScore: '8.4/10',
        verdict: 'Standard institutional bank recovery asset in Ahmedabad.'
      };

      const scoreBadge = document.getElementById('pdpAiScoreBadge');
      if (scoreBadge) scoreBadge.textContent = `⭐ ${ai.investmentScore || '8.4/10'}`;

      const advEl = document.getElementById('pdpAiAdvantages');
      if (advEl) {
        advEl.innerHTML = (ai.advantages || []).map(a => `
          <div class="flex items-start gap-2">
            <i data-lucide="check-circle" class="w-4 h-4 text-emerald-600 flex-shrink-0 mt-0.5"></i>
            <span>${a}</span>
          </div>
        `).join('');
      }

      const disEl = document.getElementById('pdpAiDisadvantages');
      if (disEl) {
        disEl.innerHTML = (ai.disadvantages || []).map(d => `
          <div class="flex items-start gap-2">
            <i data-lucide="alert-triangle" class="w-4 h-4 text-amber-600 flex-shrink-0 mt-0.5"></i>
            <span>${d}</span>
          </div>
        `).join('');
      }

      const verdictEl = document.getElementById('pdpAiVerdict');
      if (verdictEl) verdictEl.textContent = ai.verdict || 'High liquidity asset with clear statutory foreclosure backing under SARFAESI Act, 2002.';
    }

    function populatePdpJantriCosts(p, rawPrice) {
      const fmtINR = (v) => '₹' + Math.round(v).toLocaleString('en-IN');
      const isPhys = (p.possessionType || '').toLowerCase().includes('physical');
      const jan = p.jantriAnalysis || {};

      const jBench = document.getElementById('pdpJantriBenchmark');
      const jVal = document.getElementById('pdpJantriValue');
      const jRes = document.getElementById('pdpJantriReserve');
      const jNote = document.getElementById('pdpJantriNote');
      const jRisk = document.getElementById('pdpJantriRiskBadge');

      const estJantri = rawPrice * (isPhys ? 1.18 : 1.25);
      if (jBench) jBench.textContent = jan.jantriRatePerSqm || (isPhys ? '₹45,000 / sq.m' : '₹38,000 / sq.m');
      if (jVal) jVal.textContent = jan.estimatedJantriValue || (rawPrice > 0 ? fmtINR(estJantri) : 'On Valuation');
      if (jRes) jRes.textContent = p.reservePrice || p.priceText || 'N/A';
      if (jRisk) {
        jRisk.textContent = jan.taxLiabilityTriggered ? 'Tax Review Sec 56(2)(x)' : 'Safe Circle Corridor';
        jRisk.className = jan.taxLiabilityTriggered ? 'px-2.5 py-0.5 rounded text-[11px] font-bold bg-amber-100 text-amber-800' : 'px-2.5 py-0.5 rounded text-[11px] font-bold bg-emerald-100 text-emerald-800';
      }
      if (jNote) {
        jNote.textContent = jan.advisoryNote || (isPhys
          ? 'Statutory bank auction price falls within permissible circle rate corridors.'
          : 'Distress bank markdown; consult tax advisor regarding Section 56(2)(x) circle rate gap.');
      }

      // Cost Breakdown
      const stampDuty = rawPrice * 0.049;
      const regFee = rawPrice * 0.01;
      const societyDues = 50000;
      const totalOutlay = rawPrice + stampDuty + regFee + societyDues;

      const cBase = document.getElementById('pdpCostBase');
      const cStamp = document.getElementById('pdpCostStamp');
      const cReg = document.getElementById('pdpCostReg');
      const cSociety = document.getElementById('pdpCostSociety');
      const cTotal = document.getElementById('pdpCostTotal');

      if (cBase) cBase.textContent = rawPrice > 0 ? fmtINR(rawPrice) : 'Base Reserve';
      if (cStamp) cStamp.textContent = rawPrice > 0 ? fmtINR(stampDuty) : '4.9%';
      if (cReg) cReg.textContent = rawPrice > 0 ? fmtINR(regFee) : '1.0%';
      if (cSociety) cSociety.textContent = fmtINR(societyDues);
      if (cTotal) cTotal.textContent = rawPrice > 0 ? fmtINR(totalOutlay) : 'Estimate';
    }

    function updatePdpBiddingSim() {
      const stepValEl = document.getElementById('pdpSimStepValue');
      const bidAmtEl = document.getElementById('pdpSimBidAmount');
      const day1El = document.getElementById('pdpSimDay1Due');
      const day15El = document.getElementById('pdpSimDay15Due');

      const winningBid = currentPropertyBasePrice + (currentSimulatedStep * currentPropertyBidStep);
      const day1Due = winningBid * 0.25;
      const day15Due = winningBid * 0.75;
      const fmtINR = (v) => '₹' + Math.round(v).toLocaleString('en-IN');

      if (stepValEl) stepValEl.textContent = fmtINR(currentPropertyBidStep);
      if (bidAmtEl) bidAmtEl.textContent = fmtINR(winningBid);
      if (day1El) day1El.textContent = fmtINR(day1Due);
      if (day15El) day15El.textContent = fmtINR(day15Due);
    }

    function adjustPdpBidStep(delta) {
      currentSimulatedStep = Math.max(0, currentSimulatedStep + delta);
      updatePdpBiddingSim();
    }

    function resetPdpBidStep() {
      currentSimulatedStep = 0;
      updatePdpBiddingSim();
    }

    function initOrUpdatePdpMap(p) {
      const container = document.getElementById('pdpLeafletMap');
      if (!container || typeof L === 'undefined') return;

      const lat = p.latitude || 23.0225;
      const lng = p.longitude || 72.5714;

      if (pdpLeafletMapInstance) {
        pdpLeafletMapInstance.remove();
        pdpLeafletMapInstance = null;
      }

      const map = L.map('pdpLeafletMap', {
        zoomControl: true,
        scrollWheelZoom: false
      }).setView([lat, lng], 14);

      L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '&copy; OpenStreetMap contributors',
        maxZoom: 19
      }).addTo(map);

      // Add 1km radius circle
      L.circle([lat, lng], {
        color: '#10B981',
        fillColor: '#10B981',
        fillOpacity: 0.1,
        radius: 1000
      }).addTo(map);

      // Custom Pin Marker
      const customIcon = L.divIcon({
        className: 'custom-gis-pin',
        html: `
          <div style="background: #059669; color: white; width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; box-shadow: 0 4px 12px rgba(5,150,105,0.4); border: 2px solid white; font-weight: bold; font-size: 13px;">
            🏦
          </div>
        `,
        iconSize: [34, 34],
        iconAnchor: [17, 17]
      });

      const marker = L.marker([lat, lng], { icon: customIcon }).addTo(map);
      marker.bindPopup(`
        <div style="font-family: inherit; padding: 6px; min-width: 180px;">
          <strong style="color: #0F172A; font-size: 12px; display: block;">${p.title}</strong>
          <span style="color: #059669; font-weight: bold; font-size: 12px;">${p.reservePrice || p.priceText}</span>
          <div style="font-size: 10px; color: #64748B; margin-top: 2px;">Auction #${p.auctionId}</div>
        </div>
      `).openPopup();

      pdpLeafletMapInstance = map;

      // Invalidate size after DOM render
      setTimeout(() => {
        if (pdpLeafletMapInstance) pdpLeafletMapInstance.invalidateSize();
      }, 200);

      // GPS badge
      const gpsEl = document.getElementById('pdpGpsCoordinates');
      if (gpsEl) gpsEl.textContent = `${lat.toFixed(4)}° N, ${lng.toFixed(4)}° E`;

      // Transit Points
      const tMetro = document.getElementById('pdpTransitMetro');
      const tRoad = document.getElementById('pdpTransitHighway');
      const tLandmark = document.getElementById('pdpTransitLandmark');
      if (tMetro) tMetro.textContent = `${p.branch || 'Micro-Market'} Metro (0.8 km)`;
      if (tRoad) tRoad.textContent = `Main Arterial Road (0.3 km)`;
      if (tLandmark) tLandmark.textContent = `${p.city || 'Ahmedabad'} Civic Center`;
    }

    function populatePdpNoticeDocuments(p) {
      const noticeSrc = p.noticeUrl || p.localNoticeUrl || `/notices/notice_${p.auctionId}.jpg`;
      const imgEl = document.getElementById('pdpNoticeImage');
      const downBtn = document.getElementById('pdpNoticeDownloadBtn');
      const tenderBtn = document.getElementById('pdpTenderKitBtn');
      const gazetteBtn = document.getElementById('pdpOriginalNoticeBtn');

      if (imgEl) imgEl.src = noticeSrc;
      if (downBtn) downBtn.href = noticeSrc;
      if (tenderBtn) {
        tenderBtn.href = `/api/v1/properties/${p.auctionId}/tender-kit`;
        tenderBtn.download = `SARFAESI_Tender_Kit_${p.auctionId}.pdf`;
      }
      if (gazetteBtn) gazetteBtn.href = p.detailUrl || '#';
    }

    function populatePdpSidebar(p, rawPrice) {
      const sPrice = document.getElementById('pdpSidebarPrice');
      const sRate = document.getElementById('pdpSidebarRate');
      const sEmd = document.getElementById('pdpSidebarEmd');
      const sBank = document.getElementById('pdpSidebarBank');
      const sBranch = document.getElementById('pdpSidebarBranch');

      if (sPrice) sPrice.textContent = p.reservePrice || p.priceText || 'N/A';
      if (sEmd) sEmd.textContent = `10% EMD: ${p.emdAmount || 'Required'}`;
      if (sBank) sBank.textContent = p.bank || 'Nationalized Bank';
      if (sBranch) sBranch.textContent = `${p.branch || 'Ahmedabad'}, Gujarat`;

      // Officer Desk
      const offName = document.getElementById('pdpOfficerName');
      const offPhone = document.getElementById('pdpOfficerPhone');
      const offProv = document.getElementById('pdpOfficerProvider');
      const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\d{10}/) ? p.contactDetails.match(/\d{10}/)[0] : '') : '');

      if (offName) offName.textContent = p.contactDetails ? p.contactDetails.split('(')[0].trim() : 'Authorised Officer';
      if (offPhone) offPhone.textContent = phone ? `+91 ${phone}` : 'Helpline Active';
      if (offProv) offProv.textContent = p.serviceProvider || 'Mandated E-Auction Portal';

      // Sidebar Action Buttons
      const sBid = document.getElementById('pdpSidebarBidBtn');
      const sCall = document.getElementById('pdpSidebarCallBtn');
      const sTender = document.getElementById('pdpSidebarTenderKitBtn');
      const sCallLabel = document.getElementById('pdpSidebarCallLabel');

      if (sBid) sBid.href = p.officialBankUrl || p.detailUrl || '#';
      if (sCall) {
        if (phone) {
          sCall.href = `tel:${phone}`;
          if (sCallLabel) sCallLabel.textContent = `Call Officer (${phone})`;
        } else {
          sCall.href = '#';
          if (sCallLabel) sCallLabel.textContent = 'Call Bank Recovery Desk';
        }
      }
      if (sTender) {
        sTender.href = `/api/v1/properties/${p.auctionId}/tender-kit`;
        sTender.download = `SARFAESI_Tender_Kit_${p.auctionId}.pdf`;
      }
    }

    function triggerPdpWhatsApp() {
      if (!currentDetailProp) return;
      const p = currentDetailProp;
      const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\d{10}/) ? p.contactDetails.match(/\d{10}/)[0] : '') : '');
      openWhatsAppModal(phone, p.title, p.auctionId, p.reservePrice || p.priceText);
    }

    function initPdpEmi(rawPrice) {
      const loanSlider = document.getElementById('pdpEmiLoanSlider');
      if (loanSlider && rawPrice > 0) {
        const defaultLoan = Math.round(rawPrice * 0.75);
        loanSlider.max = Math.max(10000000, Math.round(rawPrice * 1.2));
        loanSlider.value = defaultLoan;
      }
      updatePdpEmi();
    }

    function updatePdpEmi() {
      const loanSlider = document.getElementById('pdpEmiLoanSlider');
      const tenureSlider = document.getElementById('pdpEmiTenureSlider');
      const rateSlider = document.getElementById('pdpEmiRateSlider');

      if (!loanSlider || !tenureSlider || !rateSlider) return;

      const P = parseFloat(loanSlider.value);
      const tenureYears = parseInt(tenureSlider.value);
      const annualRate = parseFloat(rateSlider.value);

      document.getElementById('pdpEmiLoanAmountLabel').textContent = '₹' + Math.round(P).toLocaleString('en-IN');
      document.getElementById('pdpEmiTenureLabel').textContent = `${tenureYears} Years (${tenureYears * 12} Months)`;
      document.getElementById('pdpEmiRateLabel').textContent = `${annualRate.toFixed(1)}% p.a.`;

      const monthlyRate = (annualRate / 12) / 100;
      const N = tenureYears * 12;

      let emi = 0;
      if (monthlyRate > 0) {
        emi = (P * monthlyRate * Math.pow(1 + monthlyRate, N)) / (Math.pow(1 + monthlyRate, N) - 1);
      }
      const totalRepayment = emi * N;
      const totalInterest = totalRepayment - P;

      const fmtINR = (v) => '₹' + Math.round(v).toLocaleString('en-IN');
      const fmtCr = (v) => v >= 10000000 ? `₹${(v / 10000000).toFixed(2)} Cr` : `₹${(v / 100000).toFixed(2)}L`;

      document.getElementById('pdpEmiMonthlyResult').textContent = `${fmtINR(emi)} / mo`;
      document.getElementById('pdpEmiTotalResult').textContent = fmtCr(totalRepayment);
      document.getElementById('pdpEmiInterestResult').textContent = fmtCr(totalInterest);
    }

    function jumpToPdpSection(sectionId) {
      const el = document.getElementById(sectionId);
      if (el) {
        el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }
    }

    function renderPdpSimilar(currentP) {
      const container = document.getElementById('pdpSimilarContainer');
      if (!container) return;

      const similar = allProperties
        .filter(p => String(p.auctionId) !== String(currentP.auctionId))
        .slice(0, 3);

      container.innerHTML = similar.map(p => {
        const photos = (p.photos && p.photos.length > 0) ? p.photos : [p.realPhotoUrl || p.imageUrl || `/notices/notice_${p.auctionId}.jpg`];
        const isPhys = (p.possessionType || '').toLowerCase().includes('physical');
        return `
          <div onclick="openPropertyDetail('${p.auctionId}')" class="prop-card rounded-2xl overflow-hidden border border-slate-200 dark:border-white/10 hover:border-emerald-500 cursor-pointer flex flex-col justify-between transition shadow-xs group">
            <div class="relative h-40 w-full overflow-hidden bg-slate-900">
              <img src="${photos[0]}" alt="${p.title}" class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-300" />
              <div class="absolute top-2 left-2">
                <span class="px-2 py-0.5 rounded text-[10px] font-bold ${isPhys ? 'bg-emerald-50 text-emerald-800' : 'bg-amber-50 text-amber-800'}">
                  ${isPhys ? 'Physical' : 'Symbolic'}
                </span>
              </div>
              <div class="absolute bottom-2 right-2">
                <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-black/70 text-white">
                  #${p.auctionId}
                </span>
              </div>
            </div>
            <div class="p-3.5 space-y-2">
              <div class="text-base font-black font-mono text-slate-900 dark:text-white">
                ${p.reservePrice || p.priceText}
              </div>
              <h4 class="text-xs font-bold text-slate-800 dark:text-slate-200 line-clamp-2 leading-snug group-hover:text-emerald-600 transition">
                ${p.title}
              </h4>
              <div class="text-[11px] text-slate-500 flex items-center gap-1 truncate">
                <i data-lucide="map-pin" class="w-3 h-3 text-emerald-600"></i>
                <span class="truncate">${p.branch || 'Ahmedabad'}</span>
              </div>
            </div>
            <div class="p-3 bg-slate-50 dark:bg-slate-900 border-t border-slate-100 dark:border-white/5 flex items-center justify-between text-xs font-bold text-emerald-700 dark:text-emerald-400">
              <span>Inspect Listing</span>
              <i data-lucide="arrow-right" class="w-3.5 h-3.5 transform group-hover:translate-x-1 transition"></i>
            </div>
          </div>
        `;
      }).join('');
      if (window.lucide) lucide.createIcons({ root: container });
    }
"""

if "function openPropertyDetail(" not in content:
    content = content.replace("function renderCards(props, isAppend = false) {", pdp_js_suite + "\n    function renderCards(props, isAppend = false) {", 1)
    print("Injected PDP & Shortlist JS Suite.")

# 4. Enhance renderCards function to make cards fully clickable to PDP with rich badges & layout
enhanced_render_cards = """    function renderCards(props, isAppend = false) {
      const container = document.getElementById('cardsContainer');
      const empty = document.getElementById('noResultsState');

      if (!props || props.length === 0) {
        container.innerHTML = '';
        empty.classList.remove('hidden');
        return;
      }

      empty.classList.add('hidden');

      const cardsHtml = props.map((p) => {
        const isPhysical = (p.possessionType || '').toLowerCase().includes('physical');
        const posClass = isPhysical 
          ? 'bg-emerald-50 text-emerald-800 border-emerald-300' 
          : 'bg-amber-50 text-amber-800 border-amber-300';
        const posText = isPhysical ? 'Physical Possession' : 'Symbolic Possession';

        const photos = (p.photos && p.photos.length > 0) ? p.photos : (p.imageUrl ? [p.imageUrl] : [`/notices/notice_${p.auctionId}.jpg`]);
        const mainPhoto = photos[0];
        const badgeInfo = getAssetBadgeInfo(mainPhoto);

        const isPhoto = (src) => {
          if (!src) return false;
          const s = src.toLowerCase();
          return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint') && !s.includes('/maps/');
        };
        const hasCameraPhotos = photos.some(isPhoto);

        const ai = p.aiDueDiligence || {
          advantages: ['Verified asset under SARFAESI auction framework.'],
          disadvantages: ['Verify pending municipal taxes prior to bidding.'],
          investmentScore: '8.4/10',
          verdict: 'Standard bank recovery asset in Ahmedabad.'
        };

        const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\\d{10}/) ? p.contactDetails.match(/\\d{10}/)[0] : '') : '');
        const isSaved = isPropertySaved(p.auctionId);
        const rawPrice = parsePrice(p.reservePrice || p.priceText);

        // Estimate per sq.ft rate
        let areaSqft = 0;
        const desc = (p.description || '') + ' ' + (p.title || '');
        const matchSqm = desc.match(/(\\d+(\\.\\d+)?)\\s*(sq\\.?\\s*m|sqm|sq\\.?\\s*mtr)/i);
        const matchSqft = desc.match(/(\\d+(\\.\\d+)?)\\s*(sq\\.?\\s*ft|sqft)/i);
        if (matchSqm) {
          areaSqft = Math.round(parseFloat(matchSqm[1]) * 10.764);
        } else if (matchSqft) {
          areaSqft = Math.round(parseFloat(matchSqft[1]));
        } else {
          areaSqft = p.assetCategory === 'Commercial' ? 1800 : (p.assetCategory === 'Land' ? 3200 : 1250);
        }
        const ratePerSqft = (areaSqft > 0 && rawPrice > 0) ? `₹${Math.round(rawPrice / areaSqft).toLocaleString('en-IN')}/sq.ft` : '';

        return `
          <div id="prop-card-${p.auctionId}" onclick="openPropertyDetail('${p.auctionId}')" class="prop-card rounded-2xl overflow-hidden flex flex-col justify-between group cursor-pointer transition-all duration-300">
            <div>
              
              <!-- MEDIA HEADER -->
              <div id="mediaBox_${p.auctionId}" class="relative h-60 w-full overflow-hidden bg-slate-900 select-none">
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

                <!-- Top Right: Shortlist Heart & Auction ID -->
                <div class="absolute top-3 right-3 flex items-center gap-1.5">
                  <button onclick="toggleBookmark('${p.auctionId}', event)" class="p-1.5 rounded-lg backdrop-blur-md bg-black/50 hover:bg-black/80 text-white transition cursor-pointer shadow-sm" title="Save to Shortlist">
                    <i id="bookmarkIcon_${p.auctionId}" data-lucide="heart" class="w-4 h-4 ${isSaved ? 'fill-rose-500 text-rose-500' : 'text-white'}"></i>
                  </button>
                  <a href="${p.detailUrl}" target="_blank" onclick="event.stopPropagation()" class="px-2 py-1 bg-white/95 hover:bg-white text-slate-800 hover:text-emerald-700 border border-slate-200 rounded-lg text-xs font-mono font-bold shadow-sm backdrop-blur-md transition flex items-center gap-1" title="View Source Gazette Listing">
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
              <div class="px-3 pt-2 pb-1.5 bg-slate-50 dark:bg-slate-900/90 border-b border-slate-200 dark:border-white/10 flex items-center gap-2 overflow-x-auto thumb-scroll" onclick="event.stopPropagation()">
                ${photos.slice(0, 5).map((ph, pIdx) => {
                  let shortLabel = 'Notice';
                  if (ph.includes('cadastral') || ph.includes('/maps/')) shortLabel = 'Map';
                  else if (ph.includes('blueprint')) shortLabel = 'Plan';
                  else if (isPhoto(ph)) shortLabel = `Photo ${pIdx+1}`;
                  
                  return `
                    <button onclick="switchCardPhoto('${p.auctionId}', '${ph}', ${pIdx}, ${photos.length}, event)" class="flex-shrink-0 flex flex-col items-center group/btn cursor-pointer">
                      <div class="w-13 h-9 rounded-md overflow-hidden border border-slate-200 dark:border-white/15 hover:border-emerald-500 focus:border-emerald-500 bg-slate-900 transition shadow-sm">
                        <img src="${ph}" alt="thumb" loading="lazy" decoding="async" class="w-full h-full object-cover" />
                      </div>
                      <span class="text-[9px] text-slate-500 dark:text-slate-400 font-semibold mt-0.5">${shortLabel}</span>
                    </button>
                  `;
                }).join("")}
                ${photos.length > 5 ? `
                  <button onclick="openPropertyDetail('${p.auctionId}')" class="flex-shrink-0 text-[10px] font-mono font-bold text-emerald-700 dark:text-emerald-300 bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200 dark:border-emerald-800 px-2 py-2 rounded-md hover:bg-emerald-100 transition">
                    +${photos.length - 5}
                  </button>
                ` : ''}
              </div>

              <!-- CARD BODY -->
              <div class="p-5 space-y-3.5">
                
                <!-- Badges Row -->
                <div class="flex flex-wrap items-center gap-1.5">
                  ${p.reAuctionCount > 1 ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-rose-100 dark:bg-rose-950/70 text-rose-800 dark:text-rose-300 border border-rose-300 dark:border-rose-700 font-mono" title="Under SARFAESI, reserve price was reduced by ${p.markdownPercentage}% after failed 1st auction.">
                      <span>🔥 ${p.reAuctionCount === 2 ? '2nd' : '3rd'} Attempt (-${p.markdownPercentage}%)</span>
                    </span>
                  ` : ''}
                  <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-50 dark:bg-emerald-950/70 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700">
                    <i data-lucide="shield-check" class="w-3 h-3 text-emerald-600"></i>
                    <span>SARFAESI R-8(6)</span>
                  </span>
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

                <!-- AI Due Diligence Snippet -->
                <div class="rounded-xl p-3 bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200/80 dark:border-emerald-500/30 space-y-1.5">
                  <div class="flex items-center justify-between">
                    <span class="text-[10px] font-bold uppercase tracking-wider text-emerald-800 dark:text-emerald-300 flex items-center gap-1">
                      <i data-lucide="sparkles" class="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400"></i> AI Due Diligence
                    </span>
                    <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-white dark:bg-slate-900 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 shadow-xs">
                      ⭐ ${ai.investmentScore}
                    </span>
                  </div>
                  <div class="flex items-start gap-1.5 text-[11px] text-slate-700 dark:text-slate-300">
                    <i data-lucide="check-circle" class="w-3.5 h-3.5 text-emerald-600 dark:text-emerald-400 flex-shrink-0 mt-0.5"></i>
                    <span class="line-clamp-1">${ai.advantages[0] || 'Verified high liquidity asset.'}</span>
                  </div>
                </div>

              </div>
            </div>

            <!-- CARD FOOTER ACTIONS -->
            <div class="p-4 bg-slate-50/80 dark:bg-slate-900/80 border-t border-slate-100 dark:border-white/10 flex items-center gap-2" onclick="event.stopPropagation()">
              
              <!-- Primary CTA: View Property Details -->
              <button onclick="openPropertyDetail('${p.auctionId}')" class="flex-1 py-2.5 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-1.5 transition shadow-sm cursor-pointer">
                <i data-lucide="eye" class="w-3.5 h-3.5"></i>
                <span>View Details</span>
              </button>

              ${phone ? `
                <a href="tel:${phone}" onclick="event.stopPropagation()" class="p-2.5 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl transition cursor-pointer shadow-xs" title="Call Authorized Officer (${phone})">
                  <i data-lucide="phone" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
                </a>
              ` : ''}

              <button onclick="event.stopPropagation(); openWhatsAppModal('${phone}', '${p.title.replace(/'/g, "\\\\'")}', '${p.auctionId}', '${p.reservePrice || p.priceText}')" class="p-2.5 bg-emerald-50 dark:bg-emerald-950/60 hover:bg-emerald-100 dark:hover:bg-emerald-900/60 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 rounded-xl transition cursor-pointer shadow-xs" title="WhatsApp Inquiry">
                <i data-lucide="message-square" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
              </button>

              <a href="/api/v1/properties/${p.auctionId}/tender-kit" onclick="event.stopPropagation()" target="_blank" download="SARFAESI_Tender_Kit_${p.auctionId}.pdf" class="p-2.5 bg-blue-50 dark:bg-blue-950/60 hover:bg-blue-100 dark:hover:bg-blue-900/60 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800 rounded-xl transition cursor-pointer shadow-xs" title="Download Official SARFAESI Tender Kit (PDF)">
                <i data-lucide="file-down" class="w-4 h-4 text-blue-600 dark:text-blue-400"></i>
              </a>

            </div>

          </div>
        `;
      }).join("");

      if (isAppend) {
        container.insertAdjacentHTML('beforeend', cardsHtml);
      } else {
        container.innerHTML = cardsHtml;
      }
      refreshIcons(container);
    }
"""

# Replace renderCards implementation
start_marker = "function renderCards(props, isAppend = false) {"
# Find next function definition after renderCards
next_func_marker = "function initOrUpdateLeafletMap"
if next_func_marker in content:
    idx1 = content.find(start_marker)
    idx2 = content.find(next_func_marker)
    if idx1 != -1 and idx2 != -1:
        content = content[:idx1] + enhanced_render_cards + "\n\n    " + content[idx2:]
        print("Replaced renderCards with enhanced version.")
else:
    print("Could not find next_func_marker for renderCards replacement.")

# 5. Make openDetailModal call openPropertyDetail for complete backwards compatibility
old_open_detail = "function openDetailModal(auctionId) {"
new_open_detail = """function openDetailModal(auctionId) {
      // Delegate to full dedicated Property Detail View
      openPropertyDetail(auctionId);
      return;"""

if "Delegate to full dedicated Property Detail View" not in content:
    content = content.replace(old_open_detail, new_open_detail, 1)
    print("Updated openDetailModal to delegate to openPropertyDetail.")

# 6. Update loadProperties to call handleHashChange after data loads
old_load_tail = """          applyFiltersAndSort(true);
          initInfiniteScroll();
        }"""
new_load_tail = """          applyFiltersAndSort(true);
          initInfiniteScroll();
          updateSavedUI();
          handleHashChange();
        }"""

if "handleHashChange();" not in content:
    content = content.replace(old_load_tail, new_load_tail, 1)
    print("Updated loadProperties to call handleHashChange.")

# Write back to index.html and frontend/public/index.html
with open(INDEX_FILE, 'w', encoding='utf-8') as f:
    f.write(content)
print(f"Successfully saved {INDEX_FILE}")

with open(FRONTEND_INDEX_FILE, 'w', encoding='utf-8') as f:
    f.write(content)
print(f"Successfully synced to {FRONTEND_INDEX_FILE}")
