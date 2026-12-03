import re
from pathlib import Path

html_file = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")
text = html_file.read_text(encoding="utf-8")

# 1. Add filter chips
chips_target = """<button onclick="setFilter('all')" data-filter="all" class="filter-chip px-3.5 py-1.5 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex-shrink-0">
            All Properties (<span id="filterAllCount">10</span>)
          </button>"""

urgency_chips = """<button onclick="setFilter('all')" data-filter="all" class="filter-chip px-3.5 py-1.5 rounded-xl text-[11px] sm:text-xs font-bold kp-navy-gold-btn transition whitespace-nowrap cursor-pointer flex-shrink-0">
            All Properties (<span id="filterAllCount">10</span>)
          </button>
          <button onclick="setFilter('days2')" data-filter="days2" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FFF5F5] hover:bg-white text-rose-800 dark:bg-rose-950/40 dark:text-rose-300 border border-rose-200 dark:border-rose-900/60 hover:border-rose-500 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0" title="Auctions scheduled within the next 48 hours">
            <span class="w-2 h-2 rounded-full bg-rose-500 animate-pulse"></span>
            <span>⚡ Auction in 2 Days (<span id="filterDays2Count">0</span>)</span>
          </button>
          <button onclick="setFilter('days5')" data-filter="days5" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#FFFDF5] hover:bg-white text-amber-800 dark:bg-amber-950/40 dark:text-amber-300 border border-[#E8D9B5] dark:border-amber-900/60 hover:border-[#C59235] transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0" title="Auctions scheduled within the next 5 days">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span>
            <span>⏱️ In Next 5 Days (<span id="filterDays5Count">0</span>)</span>
          </button>
          <button onclick="setFilter('days7')" data-filter="days7" class="filter-chip px-3 py-1.5 rounded-xl text-[11px] sm:text-xs font-semibold bg-[#F5F8FF] hover:bg-white text-blue-800 dark:bg-blue-950/40 dark:text-blue-300 border border-blue-200 dark:border-blue-900/60 hover:border-blue-500 transition whitespace-nowrap cursor-pointer flex items-center gap-1.5 flex-shrink-0" title="Auctions scheduled within the next 7 days">
            <span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span>
            <span>📅 In Next 7 Days (<span id="filterDays7Count">0</span>)</span>
          </button>"""

if chips_target in text:
    text = text.replace(chips_target, urgency_chips, 1)
    print("Added urgency filter chips!")
else:
    print("WARNING: chips_target not found!")

# 2. Update loadProperties filter to include verified scheme photos
old_load_filter = """            .filter(p =>
              p.photos.length > 0 &&
              p.imageStatus === 'VERIFIED_PHOTO_FOUND' &&
              !(p.bank || '').toLowerCase().includes('scheduled commercial bank')
            );"""

new_load_filter = """            .filter(p =>
              p.photos.length > 0 &&
              (p.imageStatus === 'VERIFIED_PHOTO_FOUND' || p.imageStatus === 'VERIFIED_SCHEME_PHOTO' || p.imageMatchType === 'BANK_SURVEYOR_PHOTO' || p.imageMatchType === 'VERIFIED_SCHEME_PHOTO' || (p.imageAccuracyScore && p.imageAccuracyScore >= 85)) &&
              !(p.bank || '').toLowerCase().includes('scheduled commercial bank')
            );"""

if old_load_filter in text:
    text = text.replace(old_load_filter, new_load_filter, 1)
    print("Updated loadProperties filter!")
else:
    print("WARNING: old_load_filter not found!")

# 3. Enhance formatAuctionDate & add parseCustomDate & getDaysUntilAuction
old_date_fn = """    function formatAuctionDate(d) {
      if (!d) return 'Scheduled';
      const s = String(d).trim();
      if (/^\\d{4}-\\d{2}-\\d{2}T/.test(s)) {
        const parts = s.slice(0, 10).split('-');
        return `${parts[2]}-${parts[1]}-${parts[0]}`;
      }
      return s;
    }"""

new_date_fn = """    function parseCustomDate(str) {
      if (!str) return null;
      try {
        const s = String(str).trim();
        const m = s.match(/^(\\d{1,2})[-/](\\d{1,2})[-/](\\d{4})(?:\\s+(\\d{1,2}):(\\d{2})(?:\\s*([APap][Mm]))?)?/);
        if (m) {
          const day = parseInt(m[1], 10);
          const month = parseInt(m[2], 10) - 1;
          const year = parseInt(m[3], 10);
          let hour = m[4] ? parseInt(m[4], 10) : 16;
          const min = m[5] ? parseInt(m[5], 10) : 0;
          const ampm = m[6] ? m[6].toUpperCase() : null;
          if (ampm === 'PM' && hour < 12) hour += 12;
          if (ampm === 'AM' && hour === 12) hour = 0;
          return new Date(year, month, day, hour, min);
        }
        const mIso = s.match(/^(\\d{4})[-/](\\d{1,2})[-/](\\d{1,2})/);
        if (mIso) {
          return new Date(parseInt(mIso[1], 10), parseInt(mIso[2], 10) - 1, parseInt(mIso[3], 10), 16, 0);
        }
        const d = new Date(s);
        if (!isNaN(d.getTime())) return d;
      } catch (e) {
        console.error('Error parsing auction date:', str, e);
      }
      return null;
    }

    function getDaysUntilAuction(dateStr) {
      if (!dateStr) return null;
      const d = parseCustomDate(dateStr);
      if (!d) return null;
      const now = new Date();
      const startOfToday = new Date(now.getFullYear(), now.getMonth(), now.getDate());
      const targetDay = new Date(d.getFullYear(), d.getMonth(), d.getDate());
      return Math.round((targetDay.getTime() - startOfToday.getTime()) / (1000 * 60 * 60 * 24));
    }

    function formatAuctionDate(d) {
      if (!d) return 'Scheduled';
      const s = String(d).trim();
      if (/^\\d{4}-\\d{2}-\\d{2}T/.test(s)) {
        const parts = s.slice(0, 10).split('-');
        return `${parts[2]}-${parts[1]}-${parts[0]}`;
      }
      return s;
    }"""

if old_date_fn in text:
    text = text.replace(old_date_fn, new_date_fn, 1)
    print("Enhanced formatAuctionDate & added getDaysUntilAuction!")
else:
    print("WARNING: old_date_fn not found!")

# 4. Update updateStats to populate urgency counts
old_stats_target = """      const discCount = props.filter(p => (Number(p.discountPct) >= 20) || (p.deepIntelligence && p.deepIntelligence.valuationIntel && parseFloat(p.deepIntelligence.valuationIntel.estimatedDiscountPct) >= 20)).length;
      const guarCount = props.filter(p => (p.guarantors && p.guarantors.length > 0) || (p.deepIntelligence && p.deepIntelligence.borrowerProfile && p.deepIntelligence.borrowerProfile.guarantors && p.deepIntelligence.borrowerProfile.guarantors.length > 0)).length;
      const vidCount = props.filter(p => (p.walkthroughVideos && p.walkthroughVideos.length > 0) || (p.deepIntelligence && p.deepIntelligence.walkthroughVideos && p.deepIntelligence.walkthroughVideos.length > 0)).length;

      const setCount = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v); };
      setCount('filterLoanCount', loanCount);
      setCount('filterPdfCount', pdfCount);
      setCount('filterDiscountCount', discCount);
      setCount('filterGuarantorCount', guarCount);
      setCount('filterVideoCount', vidCount);"""

new_stats_target = """      const discCount = props.filter(p => (Number(p.discountPct) >= 20) || (p.deepIntelligence && p.deepIntelligence.valuationIntel && parseFloat(p.deepIntelligence.valuationIntel.estimatedDiscountPct) >= 20)).length;
      const guarCount = props.filter(p => (p.guarantors && p.guarantors.length > 0) || (p.deepIntelligence && p.deepIntelligence.borrowerProfile && p.deepIntelligence.borrowerProfile.guarantors && p.deepIntelligence.borrowerProfile.guarantors.length > 0)).length;
      const vidCount = props.filter(p => (p.walkthroughVideos && p.walkthroughVideos.length > 0) || (p.deepIntelligence && p.deepIntelligence.walkthroughVideos && p.deepIntelligence.walkthroughVideos.length > 0)).length;

      // Auction Urgency Counters (Next 2 Days, 5 Days, 7 Days)
      const in2DaysCount = props.filter(p => {
        const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
        return d !== null && d >= 0 && d <= 2;
      }).length;
      const in5DaysCount = props.filter(p => {
        const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
        return d !== null && d >= 0 && d <= 5;
      }).length;
      const in7DaysCount = props.filter(p => {
        const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
        return d !== null && d >= 0 && d <= 7;
      }).length;

      const setCount = (id, v) => { const el = document.getElementById(id); if (el) el.textContent = String(v); };
      setCount('filterDays2Count', in2DaysCount);
      setCount('filterDays5Count', in5DaysCount);
      setCount('filterDays7Count', in7DaysCount);
      setCount('filterLoanCount', loanCount);
      setCount('filterPdfCount', pdfCount);
      setCount('filterDiscountCount', discCount);
      setCount('filterGuarantorCount', guarCount);
      setCount('filterVideoCount', vidCount);"""

if old_stats_target in text:
    text = text.replace(old_stats_target, new_stats_target, 1)
    print("Updated updateStats with urgency counters!")
else:
    print("WARNING: old_stats_target not found!")

# 5. Update applyFiltersAndSort
old_filters_target = """      if (activeFilter === 'saved') {
        const savedIds = getSavedPropertyIds();
        filtered = filtered.filter(p => savedIds.includes(String(p.auctionId)));
      } else if (activeFilter === 'physical') {"""

new_filters_target = """      if (activeFilter === 'days2') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 2;
        });
      } else if (activeFilter === 'days5') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 5;
        });
      } else if (activeFilter === 'days7') {
        filtered = filtered.filter(p => {
          const d = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
          return d !== null && d >= 0 && d <= 7;
        });
      } else if (activeFilter === 'saved') {
        const savedIds = getSavedPropertyIds();
        filtered = filtered.filter(p => savedIds.includes(String(p.auctionId)));
      } else if (activeFilter === 'physical') {"""

if old_filters_target in text:
    text = text.replace(old_filters_target, new_filters_target, 1)
    print("Updated applyFiltersAndSort with days2, days5, days7 filters!")
else:
    print("WARNING: old_filters_target not found!")

# 6. Update Sort in applyFiltersAndSort for date_asc
old_sort_target = """      } else if (sortMode === 'discount_desc') {
        filtered.sort((a, b) => {
          const da = Number(a.discountPct) || (a.deepIntelligence && a.deepIntelligence.valuationIntel && parseFloat(a.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(a.markdownPercentage) || 0;
          const db = Number(b.discountPct) || (b.deepIntelligence && b.deepIntelligence.valuationIntel && parseFloat(b.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(b.markdownPercentage) || 0;
          return db - da;
        });
      } else if (sortMode === 'featured') {"""

new_sort_target = """      } else if (sortMode === 'discount_desc') {
        filtered.sort((a, b) => {
          const da = Number(a.discountPct) || (a.deepIntelligence && a.deepIntelligence.valuationIntel && parseFloat(a.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(a.markdownPercentage) || 0;
          const db = Number(b.discountPct) || (b.deepIntelligence && b.deepIntelligence.valuationIntel && parseFloat(b.deepIntelligence.valuationIntel.estimatedDiscountPct)) || Number(b.markdownPercentage) || 0;
          return db - da;
        });
      } else if (sortMode === 'date_asc') {
        filtered.sort((a, b) => {
          const da = getDaysUntilAuction(a.auctionDate || a.auctionStartDate) ?? 999;
          const db = getDaysUntilAuction(b.auctionDate || b.auctionStartDate) ?? 999;
          return da - db;
        });
      } else if (sortMode === 'featured') {"""

if old_sort_target in text:
    text = text.replace(old_sort_target, new_sort_target, 1)
    print("Updated date_asc sort!")
else:
    print("WARNING: old_sort_target not found!")

# 7. Add urgency badges to Property Cards in renderCards
old_card_badges = """                <!-- Executive Badges Row (Cohesive Navy, Gold & Slate) -->
                <div class="flex flex-wrap items-center gap-1.5">
                  ${p.reAuctionCount > 1 ? `"""

new_card_badges = """                <!-- Executive Badges Row (Cohesive Navy, Gold & Slate) -->
                <div class="flex flex-wrap items-center gap-1.5">
                  ${(() => {
                    const dLeft = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
                    if (dLeft === null) return '';
                    if (dLeft <= 0) {
                      return `<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-rose-600 text-white animate-pulse font-mono shadow-xs"><i data-lucide="flame" class="w-3 h-3"></i><span>AUCTION TODAY</span></span>`;
                    } else if (dLeft <= 2) {
                      return `<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-rose-50 dark:bg-rose-950/70 text-rose-700 dark:text-rose-300 border border-rose-300 dark:border-rose-800 animate-pulse font-mono"><i data-lucide="zap" class="w-3 h-3 text-rose-600"></i><span>⚡ Auction in ${dLeft} ${dLeft === 1 ? 'Day' : 'Days'}</span></span>`;
                    } else if (dLeft <= 5) {
                      return `<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-amber-50 dark:bg-amber-950/70 text-amber-800 dark:text-amber-300 border border-amber-300 dark:border-amber-800 font-mono"><i data-lucide="clock" class="w-3 h-3 text-amber-600"></i><span>⏱️ In ${dLeft} Days</span></span>`;
                    } else if (dLeft <= 7) {
                      return `<span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-blue-50 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300 border border-blue-200 dark:border-blue-800 font-mono"><i data-lucide="calendar" class="w-3 h-3 text-blue-600"></i><span>📅 In ${dLeft} Days</span></span>`;
                    }
                    return '';
                  })()}
                  ${p.reAuctionCount > 1 ? `"""

if old_card_badges in text:
    text = text.replace(old_card_badges, new_card_badges, 1)
    print("Added urgency badge to Property Cards!")
else:
    print("WARNING: old_card_badges not found!")

# 8. Add days countdown text next to Auction Date in card body
old_date_display = """                  <div>
                    <span class="text-slate-400 block text-[10px]">Auction Date</span>
                    <strong class="text-amber-700 dark:text-amber-400 font-mono font-semibold block truncate">${formatAuctionDate(p.auctionDate)}</strong>
                  </div>"""

new_date_display = """                  <div>
                    <span class="text-slate-400 block text-[10px]">Auction Date</span>
                    <strong class="text-[#0A1628] dark:text-[#F5EBD6] font-mono font-bold block truncate">
                      ${formatAuctionDate(p.auctionDate)}
                      ${(() => {
                        const dl = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);
                        if (dl === null || dl < 0) return '';
                        const colorCls = dl <= 2 ? 'text-rose-600 dark:text-rose-400 font-black' : (dl <= 5 ? 'text-amber-600 dark:text-amber-400 font-bold' : 'text-slate-500 font-normal');
                        return `<span class="text-[10px] ml-1 ${colorCls}">(${dl === 0 ? 'Today' : `${dl}d left`})</span>`;
                      })()}
                    </strong>
                  </div>"""

if old_date_display in text:
    text = text.replace(old_date_display, new_date_display, 1)
    print("Added days countdown indicator next to Auction Date in card!")
else:
    print("WARNING: old_date_display not found!")

html_file.write_text(text, encoding="utf-8")
print(f"Successfully updated {html_file}")
