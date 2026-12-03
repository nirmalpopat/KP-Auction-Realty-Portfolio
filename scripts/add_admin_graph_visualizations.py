from pathlib import Path

INDEX_PATH = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")


def main():
    content = INDEX_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")

    # 1. Insert the Live Visual Analytics & Graph Intelligence Deck right below the 4 KPI cards inside #adminScreenDashboardWorkspace
    target_tabs_header = """        <!-- ADMIN NAVIGATION TABS + SEARCH BAR -->
        <div class="light-panel rounded-2xl p-3 sm:p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-3">
          <div class="flex flex-wrap items-center gap-2">
            <button id="adminMainTab_users" onclick="switchAdminScreenTab('users')" class="px-4 py-2 rounded-xl text-xs font-black kp-navy-gold-btn flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="users" class="w-4 h-4 text-[#D4AF37]"></i>
              <span>1. Registered Users &amp; Details</span>
            </button>
            <button id="adminMainTab_table" onclick="switchAdminScreenTab('table')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="table" class="w-4 h-4 text-[#8A6017]"></i>
              <span>2. Master User Directory Table</span>
            </button>
            <button id="adminMainTab_assignments" onclick="switchAdminScreenTab('assignments')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="link" class="w-4 h-4 text-[#8A6017]"></i>
              <span>3. Property Assignments Matrix</span>
            </button>
            <button id="adminMainTab_activity" onclick="switchAdminScreenTab('activity')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="activity" class="w-4 h-4 text-emerald-600"></i>
              <span>4. Live Search &amp; View Activity Log</span>
            </button>
          </div>"""

    replacement_analytics_and_tabs = """        <!-- LIVE VISUAL ANALYTICS & GRAPH INTELLIGENCE DECK -->
        <div id="adminVisualAnalyticsDeck" class="light-panel rounded-2xl p-4 sm:p-5 border border-[#C59235]/40 shadow-sm space-y-4">
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-200/80 dark:border-white/10 pb-3">
            <div class="flex items-center gap-2.5">
              <div class="w-9 h-9 rounded-xl bg-[#0A1628] text-[#D4AF37] flex items-center justify-center shadow-xs">
                <i data-lucide="bar-chart-3" class="w-5 h-5"></i>
              </div>
              <div>
                <h2 class="text-sm sm:text-base font-black text-[#0A1628] dark:text-white flex items-center gap-2">
                  <span>Behavioral Telemetry &amp; Demand Graph Visualizations</span>
                  <span class="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-mono font-bold">Live DB Analytics</span>
                </h2>
                <p class="text-[11px] text-slate-500">Visual breakdown of user time spent, top viewed/wishlisted/compared properties, budget filters, and search keywords</p>
              </div>
            </div>
            <button onclick="document.getElementById('adminChartsGridBody').classList.toggle('hidden')" class="px-3 py-1.5 rounded-xl bg-[#FAF8F5] dark:bg-slate-800 hover:border-[#C59235] border border-slate-200 dark:border-white/10 text-[11px] font-bold text-[#0A1628] dark:text-slate-200 cursor-pointer self-start sm:self-center">
              Toggle Graphs View
            </button>
          </div>

          <!-- 4-GRAPH INTERACTIVE ANALYTICS GRID -->
          <div id="adminChartsGridBody" class="grid grid-cols-1 lg:grid-cols-2 gap-4">
            <!-- Graph 1: User Time Spent & Engagement Bar Chart -->
            <div class="p-4 rounded-2xl bg-[#FAF8F5] dark:bg-slate-900/90 border border-slate-200/80 dark:border-white/10 space-y-3">
              <div class="flex items-center justify-between">
                <div>
                  <h3 class="text-xs font-black uppercase tracking-wider text-[#0A1628] dark:text-[#F5EBD6] flex items-center gap-1.5">
                    <i data-lucide="timer" class="w-4 h-4 text-emerald-600"></i>
                    <span>1. User Time Spent &amp; Engagement Leaderboard</span>
                  </h3>
                  <p class="text-[10px] text-slate-500">Active platform duration + properties viewed &amp; wishlisted per user</p>
                </div>
                <span id="adminGraphTotalTimeBadge" class="px-2 py-0.5 rounded-lg bg-emerald-100 text-emerald-800 font-mono text-[10px] font-bold">0s Total</span>
              </div>
              <div id="adminChartUserTimeBars" class="space-y-2.5 pt-1">
                <!-- Populated dynamically -->
              </div>
            </div>

            <!-- Graph 2: Most Viewed, Wishlisted & Compared Properties Bar Chart -->
            <div class="p-4 rounded-2xl bg-[#FAF8F5] dark:bg-slate-900/90 border border-slate-200/80 dark:border-white/10 space-y-3">
              <div class="flex items-center justify-between">
                <div>
                  <h3 class="text-xs font-black uppercase tracking-wider text-[#0A1628] dark:text-[#F5EBD6] flex items-center gap-1.5">
                    <i data-lucide="trending-up" class="w-4 h-4 text-blue-600"></i>
                    <span>2. Most Viewed, Wishlisted &amp; Compared Properties</span>
                  </h3>
                  <p class="text-[10px] text-slate-500">Ranked by cumulative view duration, view count &amp; wishlist saves</p>
                </div>
                <div class="flex items-center gap-2 text-[9px] font-mono font-bold">
                  <span class="px-1.5 py-0.5 rounded bg-blue-100 text-blue-800">👁️ Views</span>
                  <span class="px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800">⏱️ Time</span>
                  <span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-800">❤️ Saved</span>
                </div>
              </div>
              <div id="adminChartTopPropertiesBars" class="space-y-2.5 pt-1">
                <!-- Populated dynamically -->
              </div>
            </div>

            <!-- Graph 3: Activity Mix SVG Donut Chart & Buyer Conversion Funnel -->
            <div class="p-4 rounded-2xl bg-[#FAF8F5] dark:bg-slate-900/90 border border-slate-200/80 dark:border-white/10 space-y-3">
              <div class="flex items-center justify-between">
                <div>
                  <h3 class="text-xs font-black uppercase tracking-wider text-[#0A1628] dark:text-[#F5EBD6] flex items-center gap-1.5">
                    <i data-lucide="pie-chart" class="w-4 h-4 text-[#C59235]"></i>
                    <span>3. Telemetry Activity Mix &amp; Investor Funnel</span>
                  </h3>
                  <p class="text-[10px] text-slate-500">Distribution of Property Views, Searches, Budget Filters, Wishlist &amp; Compare</p>
                </div>
              </div>
              <div id="adminChartActivityDonutAndFunnel" class="grid grid-cols-1 sm:grid-cols-2 gap-4 items-center pt-1">
                <!-- Populated dynamically -->
              </div>
            </div>

            <!-- Graph 4: Top Searched Keywords, Budgets & Filter Demand Graph -->
            <div class="p-4 rounded-2xl bg-[#FAF8F5] dark:bg-slate-900/90 border border-slate-200/80 dark:border-white/10 space-y-3">
              <div class="flex items-center justify-between">
                <div>
                  <h3 class="text-xs font-black uppercase tracking-wider text-[#0A1628] dark:text-[#F5EBD6] flex items-center gap-1.5">
                    <i data-lucide="sliders" class="w-4 h-4 text-rose-600"></i>
                    <span>4. Top Searches, Budget Ranges, Compare &amp; Filter Demand</span>
                  </h3>
                  <p class="text-[10px] text-slate-500">Most frequent search queries, budget brackets &amp; compare/wishlist actions</p>
                </div>
              </div>
              <div id="adminChartSearchAndBudgetBars" class="space-y-2 pt-1">
                <!-- Populated dynamically -->
              </div>
            </div>
          </div>
        </div>

        <!-- ADMIN NAVIGATION TABS + SEARCH BAR -->
        <div class="light-panel rounded-2xl p-3 sm:p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-3">
          <div class="flex flex-wrap items-center gap-2">
            <button id="adminMainTab_users" onclick="switchAdminScreenTab('users')" class="px-4 py-2 rounded-xl text-xs font-black kp-navy-gold-btn flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="users" class="w-4 h-4 text-[#D4AF37]"></i>
              <span>1. Registered Users &amp; Details</span>
            </button>
            <button id="adminMainTab_table" onclick="switchAdminScreenTab('table')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="table" class="w-4 h-4 text-[#8A6017]"></i>
              <span>2. Master User Directory Table</span>
            </button>
            <button id="adminMainTab_assignments" onclick="switchAdminScreenTab('assignments')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="link" class="w-4 h-4 text-[#8A6017]"></i>
              <span>3. Property Assignments Matrix</span>
            </button>
            <button id="adminMainTab_activity" onclick="switchAdminScreenTab('activity')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="activity" class="w-4 h-4 text-emerald-600"></i>
              <span>4. Live Search &amp; View Activity Log</span>
            </button>
          </div>"""

    assert target_tabs_header in content, "target_tabs_header not found"
    content = content.replace(target_tabs_header, replacement_analytics_and_tabs, 1)

    # 2. Add renderAdminAnalyticsGraphs() call inside renderAdminUsersList() and define the function
    old_render_call = "      if (window.lucide) window.lucide.createIcons();\n    }\n\n    async function adminSwitchToUserView(mobile)"
    new_render_call = """      renderAdminAnalyticsGraphs(users, window.adminGlobalActivityCache || []);
      if (window.lucide) window.lucide.createIcons();
    }

    function renderAdminAnalyticsGraphs(users, globalFeed) {
      // -----------------------------------------------------------------------
      // GRAPH 1: User Time Spent & Engagement Leaderboard (Horizontal Bar Chart)
      // -----------------------------------------------------------------------
      const userTimeEl = document.getElementById('adminChartUserTimeBars');
      const totalTimeBadge = document.getElementById('adminGraphTotalTimeBadge');
      if (userTimeEl) {
        const sortedByTime = [...(users || [])]
          .sort((a, b) => (Number(b.totalTimeSpentSeconds || 0) - Number(a.totalTimeSpentSeconds || 0)) || ((b.viewedPropertiesCount || 0) - (a.viewedPropertiesCount || 0)))
          .slice(0, 6);

        const totalSecAll = (users || []).reduce((acc, u) => acc + Number(u.totalTimeSpentSeconds || 0), 0);
        if (totalTimeBadge) {
          const mins = Math.floor(totalSecAll / 60);
          const secs = totalSecAll % 60;
          totalTimeBadge.textContent = mins > 0 ? `${mins}m ${secs}s Total Platform Time` : `${secs}s Total Platform Time`;
        }

        const maxUserSec = Math.max(10, ...sortedByTime.map(u => Number(u.totalTimeSpentSeconds || 0)));

        if (sortedByTime.length === 0) {
          userTimeEl.innerHTML = `<div class="text-xs text-slate-400 italic py-4 text-center">No user engagement data yet.</div>`;
        } else {
          userTimeEl.innerHTML = sortedByTime.map((u, idx) => {
            const sec = Number(u.totalTimeSpentSeconds || 0);
            const viewsCnt = Array.isArray(u.viewedProperties) ? u.viewedProperties.length : 0;
            const savedCnt = Array.isArray(u.userProperties) ? u.userProperties.length : 0;
            const searchCnt = Array.isArray(u.searchHistory) ? u.searchHistory.length : 0;
            // Give a visual baseline width if user has views/searches/saves even with small seconds
            const activityScore = sec + (viewsCnt * 5) + (savedCnt * 5) + (searchCnt * 3);
            const maxScore = Math.max(maxUserSec + 15, activityScore, 10);
            const barPct = Math.max(8, Math.min(100, Math.round((activityScore / maxScore) * 100)));

            return `
              <div class="space-y-1">
                <div class="flex items-center justify-between text-xs">
                  <div class="flex items-center gap-2 min-w-0">
                    <span class="w-5 h-5 rounded-md bg-[#0A1628] text-[#D4AF37] font-mono text-[10px] font-bold flex items-center justify-center flex-shrink-0">#${idx + 1}</span>
                    <span class="font-bold text-[#0A1628] dark:text-white truncate">${u.fullName}</span>
                    <span class="font-mono text-[10px] text-slate-400">+91 ${u.mobile}</span>
                  </div>
                  <div class="flex items-center gap-1.5 flex-shrink-0 font-mono text-[10px]">
                    <span class="px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold">⏱️ ${u.totalTimeFormatted || '0s'}</span>
                    <span class="px-1.5 py-0.5 rounded bg-blue-100 text-blue-800 font-bold">${viewsCnt} Viewed</span>
                    <span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-bold">${savedCnt} Saved</span>
                  </div>
                </div>
                <div class="w-full h-2.5 rounded-full bg-slate-200/80 dark:bg-slate-800 overflow-hidden">
                  <div class="h-full rounded-full bg-gradient-to-r from-[#0A1628] via-emerald-600 to-[#C59235] transition-all duration-500" style="width: ${barPct}%"></div>
                </div>
              </div>
            `;
          }).join('');
        }
      }

      // -----------------------------------------------------------------------
      // GRAPH 2: Most Viewed, Wishlisted & Compared Properties (Bar Chart)
      // -----------------------------------------------------------------------
      const topPropsEl = document.getElementById('adminChartTopPropertiesBars');
      if (topPropsEl) {
        const propAgg = {};
        (users || []).forEach(u => {
          (u.viewedProperties || []).forEach(vp => {
            const aid = String(vp.auctionId);
            if (!propAgg[aid]) {
              propAgg[aid] = {
                auctionId: aid,
                title: vp.title || `Property #${aid}`,
                priceText: vp.priceText || '',
                views: 0,
                durationSec: 0,
                saved: 0,
                compared: 0
              };
            }
            propAgg[aid].views += Number(vp.viewCount || 1);
            propAgg[aid].durationSec += Number(vp.totalDurationSeconds || 0);
          });

          (u.userProperties || []).forEach(up => {
            const aid = String(up.auctionId);
            if (!propAgg[aid]) {
              propAgg[aid] = {
                auctionId: aid,
                title: up.title || `Property #${aid}`,
                priceText: up.priceText || up.reservePrice || '',
                views: 0,
                durationSec: 0,
                saved: 0,
                compared: 0
              };
            }
            propAgg[aid].saved += 1;
          });

          (u.searchHistory || []).forEach(sh => {
            const sumStr = String(sh.filterSummary || '');
            if (sumStr.startsWith('Compare Added:') && sh.auctionId) {
              const aid = String(sh.auctionId);
              if (!propAgg[aid]) {
                const foundP = (Array.isArray(allProperties) ? allProperties : []).find(x => String(x.auctionId) === aid);
                propAgg[aid] = {
                  auctionId: aid,
                  title: foundP ? foundP.title : `Property #${aid}`,
                  priceText: foundP ? (foundP.priceText || foundP.reservePrice) : '',
                  views: 0,
                  durationSec: 0,
                  saved: 0,
                  compared: 0
                };
              }
              propAgg[aid].compared += 1;
            }
          });
        });

        const sortedProps = Object.values(propAgg)
          .sort((a, b) => ((b.views * 10 + b.durationSec + b.saved * 15 + b.compared * 12) - (a.views * 10 + a.durationSec + a.saved * 15 + a.compared * 12)))
          .slice(0, 6);

        if (sortedProps.length === 0) {
          topPropsEl.innerHTML = `<div class="text-xs text-slate-400 italic py-4 text-center">No property view or wishlist telemetry recorded yet.</div>`;
        } else {
          const maxPropScore = Math.max(10, ...sortedProps.map(p => p.views * 10 + p.durationSec + p.saved * 15 + p.compared * 12));
          topPropsEl.innerHTML = sortedProps.map(p => {
            const score = p.views * 10 + p.durationSec + p.saved * 15 + p.compared * 12;
            const pct = Math.max(12, Math.min(100, Math.round((score / maxPropScore) * 100)));
            const durFmt = p.durationSec >= 60 ? `${Math.floor(p.durationSec / 60)}m ${p.durationSec % 60}s` : `${p.durationSec}s`;
            return `
              <div class="space-y-1">
                <div class="flex items-center justify-between gap-2 text-xs">
                  <div class="flex items-center gap-1.5 min-w-0">
                    <button onclick="closeAdminScreen(); openPropertyDetail('${p.auctionId}');" class="px-1.5 py-0.5 rounded bg-[#0A1628] text-[#D4AF37] font-mono text-[10px] font-bold cursor-pointer hover:underline flex-shrink-0">#${p.auctionId}</button>
                    <span class="font-bold text-[#0A1628] dark:text-white truncate">${p.title}</span>
                  </div>
                  <div class="flex items-center gap-1 flex-shrink-0 font-mono text-[10px]">
                    <span class="px-1.5 py-0.5 rounded bg-blue-100 text-blue-800 font-bold">👁️ ${p.views}</span>
                    <span class="px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800 font-bold">⏱️ ${durFmt}</span>
                    <span class="px-1.5 py-0.5 rounded bg-amber-100 text-amber-800 font-bold">❤️ ${p.saved}</span>
                    ${p.compared > 0 ? `<span class="px-1.5 py-0.5 rounded bg-purple-100 text-purple-800 font-bold">⚖️ ${p.compared}</span>` : ''}
                  </div>
                </div>
                <div class="w-full h-2.5 rounded-full bg-slate-200/80 dark:bg-slate-800 overflow-hidden">
                  <div class="h-full rounded-full bg-gradient-to-r from-blue-600 via-emerald-500 to-[#C59235] transition-all duration-500" style="width: ${pct}%"></div>
                </div>
              </div>
            `;
          }).join('');
        }
      }

      // -----------------------------------------------------------------------
      // GRAPH 3: Telemetry Activity Mix (SVG Donut Chart) & Investor Funnel
      // -----------------------------------------------------------------------
      const donutFunnelEl = document.getElementById('adminChartActivityDonutAndFunnel');
      if (donutFunnelEl) {
        let countViews = 0;
        let countSearches = 0;
        let countFilters = 0;
        let countWishlistCompare = 0;

        (users || []).forEach(u => {
          countViews += (u.viewedProperties || []).reduce((acc, v) => acc + Number(v.viewCount || 1), 0);
          countWishlistCompare += (u.userProperties || []).length;
          (u.searchHistory || []).forEach(sh => {
            const fs = String(sh.filterSummary || '');
            if (sh.query) countSearches += 1;
            else if (fs.includes('Compare') || fs.includes('Wishlist')) countWishlistCompare += 1;
            else countFilters += 1;
          });
        });

        const totalEvents = Math.max(1, countViews + countSearches + countFilters + countWishlistCompare);
        const pViews = Math.round((countViews / totalEvents) * 100);
        const pSearches = Math.round((countSearches / totalEvents) * 100);
        const pFilters = Math.round((countFilters / totalEvents) * 100);
        const pWish = Math.max(0, 100 - pViews - pSearches - pFilters);

        // Conic gradient donut chart
        const stop1 = pViews;
        const stop2 = stop1 + pSearches;
        const stop3 = stop2 + pFilters;

        const totalUsersCount = (users || []).length;
        const usersWhoSearched = (users || []).filter(u => (u.searchHistory || []).length > 0).length;
        const usersWhoViewed = (users || []).filter(u => (u.viewedProperties || []).length > 0).length;
        const usersWhoSaved = (users || []).filter(u => (u.userProperties || []).length > 0).length;

        donutFunnelEl.innerHTML = `
          <div class="flex items-center gap-4">
            <div class="relative w-28 h-28 rounded-full flex items-center justify-center flex-shrink-0 shadow-inner"
                 style="background: conic-gradient(#2563eb 0% ${stop1}%, #059669 ${stop1}% ${stop2}%, #d97706 ${stop2}% ${stop3}%, #e11d48 ${stop3}% 100%);">
              <div class="w-18 h-18 rounded-full bg-[#FAF8F5] dark:bg-slate-900 flex flex-col items-center justify-center text-center shadow-xs">
                <span class="text-sm font-black font-mono text-[#0A1628] dark:text-white">${countViews + countSearches + countFilters + countWishlistCompare}</span>
                <span class="text-[9px] font-bold uppercase text-slate-400">Events</span>
              </div>
            </div>
            <div class="space-y-1.5 text-xs flex-1">
              <div class="flex items-center justify-between">
                <span class="flex items-center gap-1.5 font-semibold text-slate-700 dark:text-slate-300"><span class="w-2.5 h-2.5 rounded-sm bg-blue-600 inline-block"></span>Property Views</span>
                <span class="font-mono font-bold text-[#0A1628] dark:text-white">${countViews} (${pViews}%)</span>
              </div>
              <div class="flex items-center justify-between">
                <span class="flex items-center gap-1.5 font-semibold text-slate-700 dark:text-slate-300"><span class="w-2.5 h-2.5 rounded-sm bg-emerald-600 inline-block"></span>Search Queries</span>
                <span class="font-mono font-bold text-[#0A1628] dark:text-white">${countSearches} (${pSearches}%)</span>
              </div>
              <div class="flex items-center justify-between">
                <span class="flex items-center gap-1.5 font-semibold text-slate-700 dark:text-slate-300"><span class="w-2.5 h-2.5 rounded-sm bg-amber-600 inline-block"></span>Budget &amp; Filters</span>
                <span class="font-mono font-bold text-[#0A1628] dark:text-white">${countFilters} (${pFilters}%)</span>
              </div>
              <div class="flex items-center justify-between">
                <span class="flex items-center gap-1.5 font-semibold text-slate-700 dark:text-slate-300"><span class="w-2.5 h-2.5 rounded-sm bg-rose-600 inline-block"></span>Wishlist &amp; Compare</span>
                <span class="font-mono font-bold text-[#0A1628] dark:text-white">${countWishlistCompare} (${pWish}%)</span>
              </div>
            </div>
          </div>

          <!-- Buyer Conversion Funnel -->
          <div class="space-y-2 border-t sm:border-t-0 sm:border-l border-slate-200 dark:border-white/10 pt-3 sm:pt-0 sm:pl-4">
            <div class="text-[10px] font-black uppercase tracking-wider text-slate-400">Investor Conversion Funnel</div>
            <div class="space-y-1.5 text-[11px]">
              <div>
                <div class="flex justify-between font-bold"><span>1. Registered Users</span><span class="font-mono">${totalUsersCount} (100%)</span></div>
                <div class="w-full h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden"><div class="h-full bg-[#0A1628] dark:bg-[#D4AF37]" style="width: 100%"></div></div>
              </div>
              <div>
                <div class="flex justify-between font-bold"><span>2. Searched / Filtered</span><span class="font-mono">${usersWhoSearched} (${totalUsersCount ? Math.round((usersWhoSearched/totalUsersCount)*100) : 0}%)</span></div>
                <div class="w-full h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden"><div class="h-full bg-amber-500" style="width: ${totalUsersCount ? Math.max(8, Math.round((usersWhoSearched/totalUsersCount)*100)) : 0}%"></div></div>
              </div>
              <div>
                <div class="flex justify-between font-bold"><span>3. Viewed Property Dossiers</span><span class="font-mono">${usersWhoViewed} (${totalUsersCount ? Math.round((usersWhoViewed/totalUsersCount)*100) : 0}%)</span></div>
                <div class="w-full h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden"><div class="h-full bg-blue-600" style="width: ${totalUsersCount ? Math.max(8, Math.round((usersWhoViewed/totalUsersCount)*100)) : 0}%"></div></div>
              </div>
              <div>
                <div class="flex justify-between font-bold"><span>4. Wishlisted / Assigned</span><span class="font-mono">${usersWhoSaved} (${totalUsersCount ? Math.round((usersWhoSaved/totalUsersCount)*100) : 0}%)</span></div>
                <div class="w-full h-2 rounded-full bg-slate-200 dark:bg-slate-800 overflow-hidden"><div class="h-full bg-emerald-600" style="width: ${totalUsersCount ? Math.max(8, Math.round((usersWhoSaved/totalUsersCount)*100)) : 0}%"></div></div>
              </div>
            </div>
          </div>
        `;
      }

      // -----------------------------------------------------------------------
      // GRAPH 4: Top Searches, Budget Ranges, Compare & Filter Demand Bars
      // -----------------------------------------------------------------------
      const searchBudgetEl = document.getElementById('adminChartSearchAndBudgetBars');
      if (searchBudgetEl) {
        const termCounts = {};
        (users || []).forEach(u => {
          (u.searchHistory || []).forEach(sh => {
            const label = sh.query ? `🔍 Search: "${sh.query}"` : (sh.filterSummary ? `⚡ ${sh.filterSummary}` : '');
            if (!label) return;
            termCounts[label] = (termCounts[label] || 0) + 1;
          });
        });

        const sortedTerms = Object.entries(termCounts)
          .sort((a, b) => b[1] - a[1])
          .slice(0, 6);

        if (sortedTerms.length === 0) {
          searchBudgetEl.innerHTML = `<div class="text-xs text-slate-400 italic py-4 text-center">No search queries, budget selections, or compare actions logged yet.</div>`;
        } else {
          const maxTermCnt = Math.max(1, ...sortedTerms.map(x => x[1]));
          searchBudgetEl.innerHTML = sortedTerms.map(([term, cnt]) => {
            const pct = Math.max(14, Math.min(100, Math.round((cnt / maxTermCnt) * 100)));
            const isBudget = term.toLowerCase().includes('budget');
            const isCompare = term.toLowerCase().includes('compare');
            const isWishlist = term.toLowerCase().includes('wishlist');
            const barColor = isBudget
              ? 'from-amber-500 to-[#C59235]'
              : (isCompare ? 'from-purple-600 to-indigo-500' : (isWishlist ? 'from-rose-500 to-pink-500' : 'from-[#0A1628] to-emerald-600'));
            return `
              <div class="space-y-1">
                <div class="flex items-center justify-between text-xs">
                  <span class="font-bold text-[#0A1628] dark:text-white truncate pr-2">${term}</span>
                  <span class="px-2 py-0.5 rounded-full bg-slate-200/80 dark:bg-slate-800 text-[#0A1628] dark:text-[#D4AF37] font-mono text-[10px] font-bold flex-shrink-0">${cnt}x</span>
                </div>
                <div class="w-full h-2 rounded-full bg-slate-200/80 dark:bg-slate-800 overflow-hidden">
                  <div class="h-full rounded-full bg-gradient-to-r ${barColor} transition-all duration-500" style="width: ${pct}%"></div>
                </div>
              </div>
            `;
          }).join('');
        }
      }
    }

    async function adminSwitchToUserView(mobile)"""

    assert old_render_call in content, "old_render_call not found"
    content = content.replace(old_render_call, new_render_call, 1)

    INDEX_PATH.write_text(content, encoding="utf-8")
    print("Successfully added 4 interactive Graph Visualizations to the Admin Panel!")


if __name__ == "__main__":
    main()
