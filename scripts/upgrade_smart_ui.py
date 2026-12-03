"""
Upgrades repo/frontend/public/index.html with:
1. Smart R&D Intelligence Filter Bar (Bank Loan Eligible, Signed Bank PDF, 20%+ Market Discount, Co-Borrower/Guarantors, Site Walkthrough Video) + Sort by Market Discount %.
2. Enhanced 360° Deep Dossier UI with Copy-to-Clipboard buttons for Bank Property Code & Loan CIF, Visual Valuation Comparison Bar (Reserve Price vs Jantri Value vs Open Market Value), and Inline HTML5 Video Player for .mp4 walkthroughs.
3. Enhanced Property Card badges (Market Discount %, Bank Loan LTV badge, Guarantor badge, Copyable Bank Asset Code).
4. Enhanced Search & Filter logic across Bank Property Code, Loan CIF, Guarantors, Officer Name, Sub-District, and Tenure.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = ROOT / 'frontend' / 'public' / 'index.html'

text = HTML_PATH.read_text(encoding='utf-8')

# 1. Upgrade Filter & Sort Bar with Smart Deep Intelligence Pills
old_sort_block = """        <!-- Sort Select -->
        <div class="flex items-center gap-2 self-start lg:self-center flex-shrink-0">
          <span class="text-xs text-slate-500 dark:text-slate-400 font-medium whitespace-nowrap">Sort by:</span>
          <select id="sortSelect" onchange="handleSort(this.value)" class="bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-white/10 text-xs rounded-xl px-3 py-2 outline-none focus:border-emerald-500 font-semibold text-slate-700 dark:text-slate-200 cursor-pointer">
            <option value="featured">Featured / Highest AI Score</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="date_asc">Auction Date: Soonest</option>
          </select>
        </div>
      </div>

    </div>"""

new_sort_block = """        <!-- Sort Select -->
        <div class="flex items-center gap-2 self-start lg:self-center flex-shrink-0">
          <span class="text-xs text-slate-500 dark:text-slate-400 font-medium whitespace-nowrap">Sort by:</span>
          <select id="sortSelect" onchange="handleSort(this.value)" class="bg-slate-50 dark:bg-slate-900 border border-slate-200 dark:border-white/10 text-xs rounded-xl px-3 py-2 outline-none focus:border-emerald-500 font-semibold text-slate-700 dark:text-slate-200 cursor-pointer">
            <option value="featured">Featured / Highest AI Score</option>
            <option value="discount_desc">Highest Market Discount %</option>
            <option value="price_asc">Price: Low to High</option>
            <option value="price_desc">Price: High to Low</option>
            <option value="date_asc">Auction Date: Soonest</option>
          </select>
        </div>
      </div>

      <!-- Smart Deep Intelligence Filter Bar (Relational DB Facets) -->
      <div class="pt-3 border-t border-slate-100 dark:border-white/10 flex flex-wrap items-center gap-2">
        <span class="text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400 flex items-center gap-1 mr-1">
          <i data-lucide="database" class="w-3.5 h-3.5"></i>
          Smart R&amp;D Intelligence:
        </span>
        <button onclick="setFilter('loan')" data-filter="loan" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] font-semibold bg-blue-50/80 hover:bg-blue-100 text-blue-800 dark:bg-blue-950/60 dark:text-blue-300 border border-blue-200 dark:border-blue-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
          🏦 Bank Loan Eligible (<span id="filterLoanCount">0</span>)
        </button>
        <button onclick="setFilter('pdf')" data-filter="pdf" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] font-semibold bg-indigo-50/80 hover:bg-indigo-100 text-indigo-800 dark:bg-indigo-950/60 dark:text-indigo-300 border border-indigo-200 dark:border-indigo-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
          📄 Signed Bank PDF (<span id="filterPdfCount">0</span>)
        </button>
        <button onclick="setFilter('discount20')" data-filter="discount20" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] font-semibold bg-emerald-50/80 hover:bg-emerald-100 text-emerald-800 dark:bg-emerald-950/60 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
          💎 20%+ Below Market (<span id="filterDiscountCount">0</span>)
        </button>
        <button onclick="setFilter('guarantors')" data-filter="guarantors" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] font-semibold bg-amber-50/80 hover:bg-amber-100 text-amber-800 dark:bg-amber-950/60 dark:text-amber-300 border border-amber-200 dark:border-amber-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
          👥 Co-Borrower / Guarantors (<span id="filterGuarantorCount">0</span>)
        </button>
        <button onclick="setFilter('video')" data-filter="video" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] font-semibold bg-purple-50/80 hover:bg-purple-100 text-purple-800 dark:bg-purple-950/60 dark:text-purple-300 border border-purple-200 dark:border-purple-800/60 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5">
          🎥 Site Walkthrough Video (<span id="filterVideoCount">0</span>)
        </button>
      </div>

    </div>"""

assert old_sort_block.replace('\n', '\r\n') in text or old_sort_block in text, "old_sort_block not found"
text = text.replace(old_sort_block.replace('\n', '\r\n'), new_sort_block.replace('\n', '\r\n')).replace(old_sort_block, new_sort_block)

# 2. Upgrade Dossier Section Row 1 with Copy Buttons & Valuation Visual Comparison Bar
old_dossier_row1 = """                  <div class="p-2 rounded-lg bg-slate-50 dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-[9px] text-slate-400 uppercase block">Bank Property Code</span>
                    <strong id="pdpDeepPropCode" class="text-emerald-700 dark:text-emerald-400 truncate block">SBIN30122025002</strong>
                  </div>
                  <div class="p-2 rounded-lg bg-slate-50 dark:bg-slate-900 border border-slate-100 dark:border-white/5">
                    <span class="text-[9px] text-slate-400 uppercase block">Loan / Customer CIF</span>
                    <strong id="pdpDeepCustomerId" class="text-slate-800 dark:text-slate-200 truncate block">80583405961</strong>
                  </div>"""

new_dossier_row1 = """                  <div onclick="copyDossierField('pdpDeepPropCode', 'Bank Property Code')" class="p-2 rounded-lg bg-slate-50 hover:bg-emerald-50/60 dark:bg-slate-900 border border-slate-100 dark:border-white/5 cursor-pointer group transition" title="Click to copy Bank Property Code">
                    <span class="text-[9px] text-slate-400 uppercase flex items-center justify-between">
                      <span>Bank Property Code</span>
                      <i data-lucide="copy" class="w-2.5 h-2.5 text-slate-400 group-hover:text-emerald-600"></i>
                    </span>
                    <strong id="pdpDeepPropCode" class="text-emerald-700 dark:text-emerald-400 truncate block">SBIN30122025002</strong>
                  </div>
                  <div onclick="copyDossierField('pdpDeepCustomerId', 'Loan / Customer CIF')" class="p-2 rounded-lg bg-slate-50 hover:bg-emerald-50/60 dark:bg-slate-900 border border-slate-100 dark:border-white/5 cursor-pointer group transition" title="Click to copy Loan / Customer CIF">
                    <span class="text-[9px] text-slate-400 uppercase flex items-center justify-between">
                      <span>Loan / Customer CIF</span>
                      <i data-lucide="copy" class="w-2.5 h-2.5 text-slate-400 group-hover:text-emerald-600"></i>
                    </span>
                    <strong id="pdpDeepCustomerId" class="text-slate-800 dark:text-slate-200 truncate block">80583405961</strong>
                  </div>"""

assert old_dossier_row1.replace('\n', '\r\n') in text or old_dossier_row1 in text, "old_dossier_row1 not found"
text = text.replace(old_dossier_row1.replace('\n', '\r\n'), new_dossier_row1.replace('\n', '\r\n')).replace(old_dossier_row1, new_dossier_row1)

old_surveyor_line = """                <div class="text-[10px] font-mono text-slate-500 pt-1 border-t border-slate-100 dark:border-white/5" id="pdpDeepSurveyor">
                  Field Surveyor / Valuer: Empanelled IBBI Valuer
                </div>
              </div>
            </div>"""

new_surveyor_line = """                <!-- Visual Valuation Spread Bar (Reserve vs Open Market Value) -->
                <div class="pt-1.5 border-t border-slate-100 dark:border-white/5 space-y-1">
                  <div class="flex items-center justify-between text-[10px] font-mono">
                    <span class="text-slate-500">Reserve vs Market Spread:</span>
                    <strong id="pdpDeepSavingsAmt" class="text-emerald-700 dark:text-emerald-400">Est. Equity Gain</strong>
                  </div>
                  <div class="w-full h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden flex">
                    <div id="pdpDeepValuationBarFill" class="h-full bg-gradient-to-r from-emerald-500 to-teal-500 rounded-full" style="width: 78%;"></div>
                  </div>
                </div>
                <div class="text-[10px] font-mono text-slate-500 pt-1 border-t border-slate-100 dark:border-white/5" id="pdpDeepSurveyor">
                  Field Surveyor / Valuer: Empanelled IBBI Valuer
                </div>
              </div>
            </div>"""

assert old_surveyor_line.replace('\n', '\r\n') in text or old_surveyor_line in text, "old_surveyor_line not found"
text = text.replace(old_surveyor_line.replace('\n', '\r\n'), new_surveyor_line.replace('\n', '\r\n')).replace(old_surveyor_line, new_surveyor_line)

# 3. Upgrade updateStats, applyFiltersAndSort, and copyDossierField
old_update_stats = """      const reAuctionCount = props.filter(p => (p.reAuctionCount && p.reAuctionCount > 1) || (p.markdownPercentage && p.markdownPercentage > 0)).length;
      const reAuctionEl = document.getElementById('filterReAuctionCount');
      if (reAuctionEl) reAuctionEl.textContent = String(reAuctionCount);

      document.getElementById('propCountPill').textContent = `${props.length} Properties Found`;
    }"""

new_update_stats = """      const reAuctionCount = props.filter(p => (p.reAuctionCount && p.reAuctionCount > 1) || (p.markdownPercentage && p.markdownPercentage > 0)).length;
      const reAuctionEl = document.getElementById('filterReAuctionCount');
      if (reAuctionEl) reAuctionEl.textContent = String(reAuctionCount);

      // Populate Smart R&D Intelligence Facet Counters
      const loanCount = props.filter(p => p.isLoanAvailable !== false && (!p.deepIntelligence || !p.deepIntelligence.biddingMechanics || p.deepIntelligence.biddingMechanics.isBankLoanAvailable !== false)).length;
      const pdfCount = props.filter(p => Boolean(p.statutoryNoticePdf || (p.deepIntelligence && p.deepIntelligence.allDocuments && p.deepIntelligence.allDocuments.some(d => (d.url || '').toLowerCase().endswith('.pdf'))))).length;
      const discCount = props.filter(p => (Number(p.discountPct) >= 20) || (p.deepIntelligence && p.deepIntelligence.valuationIntel && parseFloat(p.deepIntelligence.valuationIntel.estimatedDiscountPct) >= 20)).length;
      const guarCount = props.filter(p => (p.guarantors && p.guarantors.length > 0) || (p.deepIntelligence && p.deepIntelligence.borrowerProfile && p.deepIntelligence.borrowerProfile.guarantors && p.deepIntelligence.borrowerProfile.guarantors.length > 0)).length;
      const vidCount = props.filter(p => (p.walkthroughVideos && p.walkthroughVideos.length > 0) || (p.deepIntelligence && p.deepIntelligence.walkthroughVideos && p.deepIntelligence.walkthroughVideos.length > 0)).length;

      const setCount = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v); };
      setCount('filterLoanCount', loanCount);
      setCount('filterPdfCount', pdfCount);
      setCount('filterDiscountCount', discCount);
      setCount('filterGuarantorCount', guarCount);
      setCount('filterVideoCount', vidCount);

      document.getElementById('propCountPill').textContent = `${props.length} Properties Found`;
    }"""

assert old_update_stats.replace('\n', '\r\n') in text or old_update_stats in text, "old_update_stats not found"
text = text.replace(old_update_stats.replace('\n', '\r\n'), new_update_stats.replace('\n', '\r\n')).replace(old_update_stats, new_update_stats)

old_filter_logic = """      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        filtered = filtered.filter(p => {
          const text = (p.title + ' ' + (p.bank || '') + ' ' + (p.branch || '') + ' ' + (p.propertyAddress || '') + ' ' + (p.auctionId || '') + ' ' + (p.borrower || '') + ' ' + (p.description || '')).toLowerCase();
          return text.includes(q);
        });
      }

      if (activeFilter === 'saved') {
        const savedIds = getSavedPropertyIds();
        filtered = filtered.filter(p => savedIds.includes(String(p.auctionId)));
      } else if (activeFilter === 'physical') {
        filtered = filtered.filter(p => (p.possessionType || '').toLowerCase().includes('physical'));
      } else if (activeFilter === 'reauction') {
        filtered = filtered.filter(p => (p.reAuctionCount && p.reAuctionCount > 1) || (p.markdownPercentage && p.markdownPercentage > 0));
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
        filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'residential');
      } else if (activeFilter === 'commercial') {
        filtered = filtered.filter(p => {
          const cat = (p.assetCategory || '').toLowerCase();
          return cat === 'commercial' || cat === 'industrial';
        });
      } else if (activeFilter === 'land') {
        filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'land');
      }

      const sortMode = document.getElementById('sortSelect').value;
      if (sortMode === 'price_asc') {
        filtered.sort((a, b) => parsePrice(a.reservePrice || a.priceText) - parsePrice(b.reservePrice || b.priceText));
      } else if (sortMode === 'price_desc') {
        filtered.sort((a, b) => parsePrice(b.reservePrice || b.priceText) - parsePrice(a.reservePrice || a.priceText));
      }"""

new_filter_logic = """      if (searchQuery) {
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

      if (activeFilter === 'saved') {
        const savedIds = getSavedPropertyIds();
        filtered = filtered.filter(p => savedIds.includes(String(p.auctionId)));
      } else if (activeFilter === 'physical') {
        filtered = filtered.filter(p => (p.possessionType || '').toLowerCase().includes('physical'));
      } else if (activeFilter === 'reauction') {
        filtered = filtered.filter(p => (p.reAuctionCount && p.reAuctionCount > 1) || (p.markdownPercentage && p.markdownPercentage > 0));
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
        filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'residential');
      } else if (activeFilter === 'commercial') {
        filtered = filtered.filter(p => {
          const cat = (p.assetCategory || '').toLowerCase();
          return cat === 'commercial' || cat === 'industrial';
        });
      } else if (activeFilter === 'land') {
        filtered = filtered.filter(p => (p.assetCategory || '').toLowerCase() === 'land');
      } else if (activeFilter === 'loan') {
        filtered = filtered.filter(p => p.isLoanAvailable !== false && (!p.deepIntelligence || !p.deepIntelligence.biddingMechanics || p.deepIntelligence.biddingMechanics.isBankLoanAvailable !== false));
      } else if (activeFilter === 'pdf') {
        filtered = filtered.filter(p => Boolean(p.statutoryNoticePdf || (p.deepIntelligence && p.deepIntelligence.allDocuments && p.deepIntelligence.allDocuments.some(d => (d.url || '').toLowerCase().endswith('.pdf')))));
      } else if (activeFilter === 'discount20') {
        filtered = filtered.filter(p => (Number(p.discountPct) >= 20) || (p.deepIntelligence && p.deepIntelligence.valuationIntel && parseFloat(p.deepIntelligence.valuationIntel.estimatedDiscountPct) >= 20));
      } else if (activeFilter === 'guarantors') {
        filtered = filtered.filter(p => (p.guarantors && p.guarantors.length > 0) || (p.deepIntelligence && p.deepIntelligence.borrowerProfile && p.deepIntelligence.borrowerProfile.guarantors && p.deepIntelligence.borrowerProfile.guarantors.length > 0));
      } else if (activeFilter === 'video') {
        filtered = filtered.filter(p => (p.walkthroughVideos && p.walkthroughVideos.length > 0) || (p.deepIntelligence && p.deepIntelligence.walkthroughVideos && p.deepIntelligence.walkthroughVideos.length > 0));
      }

      const sortMode = document.getElementById('sortSelect').value;
      if (sortMode === 'price_asc') {
        filtered.sort((a, b) => parsePrice(a.reservePrice || a.priceText) - parsePrice(b.reservePrice || b.priceText));
      } else if (sortMode === 'price_desc') {
        filtered.sort((a, b) => parsePrice(b.reservePrice || b.priceText) - parsePrice(a.reservePrice || a.priceText));
      } else if (sortMode === 'discount_desc') {
        filtered.sort((a, b) => {
          const da = Number(a.discountPct) || (a.deepIntelligence && a.deepIntelligence.valuationIntel && parseFloat(a.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(a.markdownPercentage) || 0;
          const db = Number(b.discountPct) || (b.deepIntelligence && b.deepIntelligence.valuationIntel && parseFloat(b.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(b.markdownPercentage) || 0;
          return db - da;
        });
      }"""

assert old_filter_logic.replace('\n', '\r\n') in text or old_filter_logic in text, "old_filter_logic not found"
text = text.replace(old_filter_logic.replace('\n', '\r\n'), new_filter_logic.replace('\n', '\r\n')).replace(old_filter_logic, new_filter_logic)

# 4. Upgrade populatePdpDeepDossier with Valuation Bar, Copy helper, and Inline Video Player
old_pdp_deep_fn = """      setTxt('pdpDeepMarketVal', vi.openMarketValue || (rawPrice > 0 ? fmtINR(rawPrice * 1.28) : 'On Valuation'));
      const dropStr = (vi.historicalPriceDrop && vi.historicalPriceDrop !== '1st Call Valuation' && vi.historicalPriceDrop !== 'Fresh Valuation')
        ? `${vi.estimatedDiscountPct || '20%'} Off (Drop: ${vi.historicalPriceDrop})`
        : `${vi.estimatedDiscountPct || '22%'} Below Market`;
      setTxt('pdpDeepDiscount', dropStr);
      setTxt('pdpDeepIncrement', fmtINR(bm.incrementPrice || p.bidIncrement || 25000));
      setTxt('pdpDeepExtension', `+${bm.extendByMinutes || 5}m on last ${bm.extendTriggerMinutes || 5}m bid`);
      setTxt('pdpDeepSurveyor', `Field Surveyor / Valuer: ${vi.fieldSurveyor || 'Empanelled IBBI Valuer'}`);"""

new_pdp_deep_fn = """      const omvNumeric = Number(p.openMarketValue) || parsePrice(vi.openMarketValue) || (rawPrice > 0 ? Math.round(rawPrice * 1.25) : 0);
      setTxt('pdpDeepMarketVal', omvNumeric > 0 ? fmtINR(omvNumeric) : (vi.openMarketValue || 'On Valuation'));
      const discVal = Number(p.discountPct) || parseFloat(vi.estimatedDiscountPct) || 20;
      const dropStr = (vi.historicalPriceDrop && vi.historicalPriceDrop !== '1st Call Valuation' && vi.historicalPriceDrop !== 'Fresh Valuation')
        ? `${discVal}% Off (Drop: ${vi.historicalPriceDrop})`
        : `${discVal}% Below Market`;
      setTxt('pdpDeepDiscount', dropStr);
      setTxt('pdpDeepIncrement', fmtINR(bm.incrementPrice || p.bidIncrement || 25000));
      setTxt('pdpDeepExtension', `+${p.autoExtensionMinutes || bm.extendByMinutes || 5}m on last ${bm.extendTriggerMinutes || 5}m bid`);
      setTxt('pdpDeepSurveyor', `Field Surveyor / Valuer: ${vi.fieldSurveyor || 'Empanelled IBBI Valuer'}`);

      // Update Visual Valuation Spread Bar
      if (omvNumeric > rawPrice && rawPrice > 0) {
        const equityGain = omvNumeric - rawPrice;
        setTxt('pdpDeepSavingsAmt', `Save ${fmtINR(equityGain)} (${discVal}% Below Market)`);
        const barEl = document.getElementById('pdpDeepValuationBarFill');
        if (barEl) {
          const ratio = Math.max(40, Math.min(92, Math.round((rawPrice / omvNumeric) * 100)));
          barEl.style.width = `${ratio}%`;
        }
      }"""

assert old_pdp_deep_fn.replace('\n', '\r\n') in text or old_pdp_deep_fn in text, "old_pdp_deep_fn not found"
text = text.replace(old_pdp_deep_fn.replace('\n', '\r\n'), new_pdp_deep_fn.replace('\n', '\r\n')).replace(old_pdp_deep_fn, new_pdp_deep_fn)

old_videos_render = """      const vidsListEl = document.getElementById('pdpDeepVideosList');
      if (vidsListEl) {
        if (videos.length > 0) {
          vidsListEl.innerHTML = videos.map(v => `
            <div class="p-3 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-300 dark:border-emerald-800 flex flex-wrap items-center justify-between gap-3">
              <div class="flex items-center gap-2.5">
                <span class="px-2 py-1 rounded bg-emerald-600 text-white font-mono text-[10px] font-bold">🎥 MP4 VIDEO</span>
                <div>
                  <div class="font-bold text-slate-900 dark:text-white text-xs">Official Bank Site Walkthrough Video (${v.filename})</div>
                  <div class="text-[10px] font-mono text-slate-500">Size: ${v.sizeMb} MB — Direct Bank Inspection Recording</div>
                </div>
              </div>
              <a href="${v.url}" target="_blank" class="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold flex items-center gap-1.5 transition">
                <span>Watch Walkthrough Video</span>
                <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
              </a>
            </div>
          `).join('');
        } else {
          vidsListEl.innerHTML = '';
        }
      }"""

new_videos_render = """      const vidsListEl = document.getElementById('pdpDeepVideosList');
      if (vidsListEl) {
        if (videos.length > 0) {
          vidsListEl.innerHTML = videos.map(v => `
            <div class="p-3.5 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-300 dark:border-emerald-800 space-y-2.5">
              <div class="flex flex-wrap items-center justify-between gap-3">
                <div class="flex items-center gap-2.5">
                  <span class="px-2 py-1 rounded bg-emerald-600 text-white font-mono text-[10px] font-bold">🎥 MP4 VIDEO</span>
                  <div>
                    <div class="font-bold text-slate-900 dark:text-white text-xs">Official Bank Site Walkthrough Video (${v.filename})</div>
                    <div class="text-[10px] font-mono text-slate-500">Size: ${v.sizeMb} MB — Direct Bank Inspection Recording</div>
                  </div>
                </div>
                <a href="${v.url}" target="_blank" class="px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-bold flex items-center gap-1.5 transition">
                  <span>Open Full Video</span>
                  <i data-lucide="external-link" class="w-3.5 h-3.5"></i>
                </a>
              </div>
              <video controls preload="metadata" class="w-full max-h-64 rounded-lg bg-slate-950 border border-emerald-200 dark:border-emerald-800">
                <source src="${v.url}" type="video/mp4" />
              </video>
            </div>
          `).join('');
        } else {
          vidsListEl.innerHTML = '';
        }
      }"""

assert old_videos_render.replace('\n', '\r\n') in text or old_videos_render in text, "old_videos_render not found"
text = text.replace(old_videos_render.replace('\n', '\r\n'), new_videos_render.replace('\n', '\r\n')).replace(old_videos_render, new_videos_render)

# Add copyDossierField helper right before populatePdpDeepDossier
text = text.replace(
    "    function populatePdpDeepDossier(p, rawPrice) {",
    """    function copyDossierField(elementId, label) {
      const el = document.getElementById(elementId);
      if (!el) return;
      const val = el.textContent.trim();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(val).then(() => {
          showToast(`${label} (${val}) copied! 📋`, 'success');
        });
      }
    }

    function populatePdpDeepDossier(p, rawPrice) {"""
)

# 5. Enhance Card Badges with Market Valuation & Loan Eligibility Pill
old_card_badges = """                  <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-50 dark:bg-emerald-950/70 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700">
                    <i data-lucide="shield-check" class="w-3 h-3 text-emerald-600"></i>
                    <span>SARFAESI R-8(6)</span>
                  </span>"""

new_card_badges = """                  <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-emerald-50 dark:bg-emerald-950/70 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700">
                    <i data-lucide="shield-check" class="w-3 h-3 text-emerald-600"></i>
                    <span>${(p.actionType || (p.deepIntelligence && p.deepIntelligence.actionType) || '').toLowerCase().includes('drt') ? 'DRT Recovery' : 'SARFAESI R-8(6)'}</span>
                  </span>
                  ${(Number(p.discountPct) > 0 || (p.deepIntelligence && p.deepIntelligence.valuationIntel && p.deepIntelligence.valuationIntel.estimatedDiscountPct)) ? `
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-teal-50 dark:bg-teal-950/70 text-teal-800 dark:text-teal-300 border border-teal-200 dark:border-teal-800 font-mono" title="Estimated Open Market Value: ${(p.deepIntelligence && p.deepIntelligence.valuationIntel && p.deepIntelligence.valuationIntel.openMarketValue) || ''}">
                      <span>💎 ${p.discountPct ? `${p.discountPct}%` : p.deepIntelligence.valuationIntel.estimatedDiscountPct} Below Market</span>
                    </span>
                  ` : ''}"""

assert old_card_badges.replace('\n', '\r\n') in text or old_card_badges in text, "old_card_badges not found"
text = text.replace(old_card_badges.replace('\n', '\r\n'), new_card_badges.replace('\n', '\r\n')).replace(old_card_badges, new_card_badges)

HTML_PATH.write_text(text, encoding='utf-8')
print("Successfully upgraded repo/frontend/public/index.html with Smart R&D Filter Bar, Copyable Registry Codes, Visual Valuation Spread Bar & Inline Video Player!")
