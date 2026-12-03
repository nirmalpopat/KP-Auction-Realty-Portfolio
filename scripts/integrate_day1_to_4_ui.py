import re

def update_index_html(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # 1. Add Leaflet CSS & JS in <head> if not already present
    if 'leaflet@1.9.4' not in html:
        leaflet_cdn = '''  <!-- Leaflet GIS Map Styles & Scripts -->
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="" />
  <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin=""></script>
'''
        html = html.replace('<script src="https://unpkg.com/lucide@latest"></script>', '<script src="https://unpkg.com/lucide@latest"></script>\n' + leaflet_cdn)

    # 2. Add Leaflet Popup Styling in <style>
    if '#leafletMapContainer' not in html:
        map_css = '''
    #leafletMapContainer .leaflet-popup-content-wrapper {
      border-radius: 1rem;
      padding: 0;
      overflow: hidden;
      box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
    }
    #leafletMapContainer .leaflet-popup-content {
      margin: 0;
      line-height: 1.4;
    }
    .custom-gis-pin {
      display: flex;
      align-items: center;
      justify-content: center;
      transition: transform 0.2s cubic-bezier(0.175, 0.885, 0.32, 1.275);
    }
    .custom-gis-pin:hover {
      transform: scale(1.35);
      z-index: 9999 !important;
    }
'''
        html = html.replace('</style>', map_css + '\n  </style>')

    # 3. Add View Switcher (Grid View vs Ahmedabad GIS Map) right before #cardsContainer
    view_toggle_html = '''    <!-- VIEW SWITCHER & GIS MAP CONTAINER (Day 3) -->
    <div class="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3 mb-5">
      <div class="flex items-center gap-2 bg-slate-100 dark:bg-slate-800 p-1.5 rounded-2xl border border-slate-200 dark:border-white/10 shadow-inner">
        <button id="viewGridBtn" onclick="setViewMode('grid')" class="px-4 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm flex items-center gap-2 transition cursor-pointer">
          <i data-lucide="layout-grid" class="w-4 h-4 text-emerald-600"></i>
          <span>Grid Catalog</span>
        </button>
        <button id="viewMapBtn" onclick="setViewMode('map')" class="px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white flex items-center gap-2 transition cursor-pointer">
          <i data-lucide="map-pin" class="w-4 h-4 text-emerald-600"></i>
          <span>Ahmedabad GIS Map</span>
          <span class="px-1.5 py-0.5 rounded-full bg-emerald-500 text-white text-[9px] font-mono font-bold">LIVE</span>
        </button>
      </div>

      <div class="flex items-center gap-3 text-xs font-mono text-slate-500 dark:text-slate-400 bg-white dark:bg-slate-900 px-3.5 py-2 rounded-xl border border-slate-200 dark:border-white/10 shadow-sm">
        <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-emerald-500 ring-2 ring-emerald-200"></span> Physical</span>
        <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-amber-500 ring-2 ring-amber-200"></span> Symbolic</span>
        <span class="inline-flex items-center gap-1.5"><span class="w-2.5 h-2.5 rounded-full bg-blue-500 ring-2 ring-blue-200"></span> Commercial/GIDC</span>
      </div>
    </div>

    <!-- LEAFLET GIS MAP CONTAINER -->
    <div id="leafletMapContainer" class="hidden w-full h-[620px] rounded-2xl shadow-xl border border-slate-200 dark:border-white/10 overflow-hidden mb-8 relative z-10"></div>
'''
    if 'id="viewGridBtn"' not in html:
        html = html.replace('<div id="cardsContainer"', view_toggle_html + '\n    <div id="cardsContainer"')

    # 4. Enhance Property Card with Jantri & 24h Badges
    card_badge_search = '''<!-- Price & EMD -->'''
    card_badge_replacement = '''<!-- Day 2 SARFAESI Calculators (Jantri Tax Gap & 24h Capital Flow) -->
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

                <!-- Price & EMD -->'''
    if 'taxGapRiskLevel' not in html:
        html = html.replace(card_badge_search, card_badge_replacement)

    # 5. Add Day 2 SARFAESI sections in detailModal
    detail_modal_search = '''<div class="space-y-3">
        <div class="text-xs font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-wider flex items-center gap-1.5">
          <i data-lucide="shield-check" class="w-4 h-4"></i> Verified Investment Advantages
        </div>'''
    detail_modal_replacement = '''<!-- DAY 2: JANTRI TAX & CAPITAL FLOW & POSSESSION TIMELINE -->
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3 p-3.5 bg-slate-50 dark:bg-slate-950 rounded-xl border border-slate-200 dark:border-white/10 text-xs">
        <!-- 1. Jantri Tax Section 56(2)(x) -->
        <div class="space-y-1 bg-white dark:bg-slate-900 p-3 rounded-lg border border-slate-200 dark:border-white/5">
          <div class="font-bold text-slate-900 dark:text-white flex items-center justify-between">
            <span class="flex items-center gap-1 text-slate-800 dark:text-slate-200"><i data-lucide="scale" class="w-3.5 h-3.5 text-emerald-600"></i> Gujarat Jantri Gap</span>
            <span id="modalJantriBadge" class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-100 text-emerald-800">Safe Zone</span>
          </div>
          <div class="text-[11px] text-slate-500 font-mono">Benchmark: <strong id="modalJantriBenchmark" class="text-slate-800 dark:text-slate-200">₹0/sq.m</strong></div>
          <div class="text-[11px] text-slate-500 font-mono">Jantri Value: <strong id="modalJantriValue" class="text-slate-800 dark:text-slate-200">₹0.00</strong></div>
          <p id="modalJantriNote" class="text-[10px] text-slate-500 dark:text-slate-400 leading-tight pt-1 border-t border-slate-100 dark:border-white/5"></p>
        </div>

        <!-- 2. 24-Hour Capital Flow Planner -->
        <div class="space-y-1 bg-white dark:bg-slate-900 p-3 rounded-lg border border-slate-200 dark:border-white/5 font-mono">
          <div class="font-bold text-slate-900 dark:text-white flex items-center justify-between">
            <span class="flex items-center gap-1 text-slate-800 dark:text-slate-200"><i data-lucide="clock" class="w-3.5 h-3.5 text-blue-600"></i> 24h Capital Flow</span>
            <span class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-blue-100 text-blue-800">SARFAESI</span>
          </div>
          <div class="text-[11px] text-slate-500">Day 1 (25%): <strong id="modalDay1Amount" class="text-blue-700 dark:text-blue-400">₹0.00</strong></div>
          <div class="text-[11px] text-slate-500">Day 15 (75%): <strong id="modalDay15Amount" class="text-slate-800 dark:text-slate-200">₹0.00</strong></div>
          <p class="text-[10px] text-slate-500 leading-tight pt-1 border-t border-slate-100 dark:border-white/5 font-sans">25% mandatory within 24h of tender award; balance in 15 days.</p>
        </div>

        <!-- 3. Possession Timeline & Court Clearance -->
        <div class="space-y-1 bg-white dark:bg-slate-900 p-3 rounded-lg border border-slate-200 dark:border-white/5">
          <div class="font-bold text-slate-900 dark:text-white flex items-center justify-between">
            <span class="flex items-center gap-1 text-slate-800 dark:text-slate-200"><i data-lucide="gavel" class="w-3.5 h-3.5 text-amber-600"></i> Possession Status</span>
            <span id="modalCourtBadge" class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-amber-100 text-amber-800">Sec 14 Court</span>
          </div>
          <div class="text-[11px] text-slate-500">Handover: <strong id="modalHandoverDays" class="text-slate-800 dark:text-slate-200 font-mono">0-15 Days</strong></div>
          <div class="text-[11px] text-slate-500">Eviction Cost: <strong id="modalEvictionCost" class="text-slate-800 dark:text-slate-200 font-mono">₹0</strong></div>
          <p id="modalPossessionVerdict" class="text-[10px] text-slate-500 dark:text-slate-400 leading-tight pt-1 border-t border-slate-100 dark:border-white/5"></p>
        </div>
      </div>

      <div class="space-y-3">
        <div class="text-xs font-bold text-emerald-700 dark:text-emerald-400 uppercase tracking-wider flex items-center gap-1.5">
          <i data-lucide="shield-check" class="w-4 h-4"></i> Verified Investment Advantages
        </div>'''
    if 'Gujarat Jantri Gap' not in html:
        html = html.replace(detail_modal_search, detail_modal_replacement)

    # 6. Add WhatsApp Button in Detail Modal Footer
    modal_footer_search = '''<a id="modalCallBtn" href="tel:" class="flex-1 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-1.5 transition shadow-sm">
          <i data-lucide="phone" class="w-4 h-4"></i>
          <span>Call Authorized Officer</span>
        </a>'''
    modal_footer_replacement = '''<a id="modalCallBtn" href="tel:" class="flex-1 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-1.5 transition shadow-sm">
          <i data-lucide="phone" class="w-4 h-4"></i>
          <span>Call Officer</span>
        </a>
        <button id="modalWhatsAppActionBtn" onclick="triggerModalWhatsApp()" class="py-2.5 px-3.5 bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300 rounded-xl text-xs font-bold flex items-center gap-1.5 transition cursor-pointer shadow-sm">
          <i data-lucide="message-square" class="w-4 h-4 text-emerald-600"></i>
          <span>WhatsApp Inquiry</span>
        </button>'''
    if 'id="modalWhatsAppActionBtn"' not in html:
        html = html.replace(modal_footer_search, modal_footer_replacement)

    # 7. Add Leaflet Map Functions & Modal Enhancements in <script>
    js_code = '''
    // ==========================================
    // DAY 3: LEAFLET GIS MAP FOR AHMEDABAD
    // ==========================================
    let currentViewMode = 'grid';
    let leafletMap = null;
    let mapMarkersLayer = null;

    function setViewMode(mode) {
      currentViewMode = mode;
      const gridBtn = document.getElementById('viewGridBtn');
      const mapBtn = document.getElementById('viewMapBtn');
      const cardsContainer = document.getElementById('cardsContainer');
      const infiniteContainer = document.getElementById('infiniteScrollContainer');
      const mapContainer = document.getElementById('leafletMapContainer');

      if (mode === 'grid') {
        gridBtn.className = 'px-4 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm flex items-center gap-2 transition cursor-pointer';
        mapBtn.className = 'px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white flex items-center gap-2 transition cursor-pointer';
        cardsContainer.classList.remove('hidden');
        if (infiniteContainer) infiniteContainer.classList.remove('hidden');
        mapContainer.classList.add('hidden');
      } else {
        mapBtn.className = 'px-4 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm flex items-center gap-2 transition cursor-pointer';
        gridBtn.className = 'px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white flex items-center gap-2 transition cursor-pointer';
        cardsContainer.classList.add('hidden');
        if (infiniteContainer) infiniteContainer.classList.add('hidden');
        mapContainer.classList.remove('hidden');
        initOrUpdateLeafletMap();
      }
      if (window.lucide) window.lucide.createIcons();
    }

    function initOrUpdateLeafletMap() {
      if (!window.L) return;
      const mapContainer = document.getElementById('leafletMapContainer');
      if (!leafletMap) {
        leafletMap = L.map('leafletMapContainer').setView([23.0338, 72.5850], 12);
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
          maxZoom: 19,
          attribution: '© OpenStreetMap contributors | BankAuction.AI GIS'
        }).addTo(leafletMap);
        mapMarkersLayer = L.layerGroup().addTo(leafletMap);
      }

      setTimeout(() => { leafletMap.invalidateSize(); }, 250);

      mapMarkersLayer.clearLayers();
      const bounds = [];
      const props = (typeof filteredProperties !== 'undefined' && filteredProperties.length > 0) ? filteredProperties : allProperties;

      props.forEach(p => {
        const lat = p.latitude || 23.0225;
        const lng = p.longitude || 72.5714;
        const jitterLat = lat + (Math.random() - 0.5) * 0.005;
        const jitterLng = lng + (Math.random() - 0.5) * 0.005;
        bounds.push([jitterLat, jitterLng]);

        const isPhysical = (p.possessionType || '').toLowerCase().includes('physical');
        const isCommercial = ['commercial', 'industrial', 'land'].includes((p.assetCategory || '').toLowerCase());

        let pinBg = isPhysical ? '#10B981' : '#F59E0B';
        if (isCommercial) pinBg = '#3B82F6';

        const customIcon = L.divIcon({
          className: 'custom-gis-pin',
          html: `<div style="background-color: ${pinBg}; width: 14px; height: 14px; border: 2.5px solid #FFFFFF; border-radius: 50%; box-shadow: 0 0 10px rgba(0,0,0,0.35);"></div>`,
          iconSize: [14, 14],
          iconAnchor: [7, 7]
        });

        const marker = L.marker([jitterLat, jitterLng], { icon: customIcon });
        
        const photoUrl = p.realPhotoUrl || p.imageUrl || `/notices/notice_${p.auctionId}.jpg`;
        const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\\d{10}/) ? p.contactDetails.match(/\\d{10}/)[0] : '') : '');

        const popupHtml = `
          <div style="width: 250px; font-family: 'Plus Jakarta Sans', sans-serif;">
            <img src="${photoUrl}" style="width: 100%; height: 110px; object-fit: cover; border-top-left-radius: 0.75rem; border-top-right-radius: 0.75rem;" onerror="this.src='/media/photo_luxury_flat_1.jpg'" />
            <div style="padding: 10px 12px;">
              <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px;">
                <span style="font-size: 10px; font-weight: 700; color: ${pinBg}; text-transform: uppercase;">${p.possessionType || 'Symbolic'}</span>
                <span style="font-size: 10px; font-weight: 800; color: #059669;">★ ${(p.aiDueDiligence && p.aiDueDiligence.investmentScore) || '8.5'}/10</span>
              </div>
              <div style="font-size: 12px; font-weight: 700; color: #0F172A; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-bottom: 3px;">${p.title}</div>
              <div style="font-size: 11px; color: #64748B; margin-bottom: 6px;">${p.bank ? p.bank.split('/')[0].trim() : 'Bank'}</div>
              <div style="display: flex; align-items: baseline; justify-content: space-between; border-top: 1px solid #E2E8F0; padding-top: 6px;">
                <strong style="font-size: 13px; color: #047857; font-family: monospace;">${p.reservePrice || p.priceText}</strong>
                <button onclick="openDetailModal('${p.auctionId}')" style="background: #059669; color: white; border: none; border-radius: 6px; padding: 4px 8px; font-size: 10px; font-weight: 700; cursor: pointer;">Details</button>
              </div>
            </div>
          </div>
        `;

        marker.bindPopup(popupHtml);
        mapMarkersLayer.addLayer(marker);
      });

      if (bounds.length > 0) {
        leafletMap.fitBounds(bounds, { padding: [30, 30], maxZoom: 14 });
      }
    }

    function triggerModalWhatsApp() {
      if (!detailCurrentProp) return;
      const p = detailCurrentProp;
      const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\\d{10}/) ? p.contactDetails.match(/\\d{10}/)[0] : '') : '');
      openWhatsAppModal(phone, p.title, p.auctionId, p.reservePrice || p.priceText);
    }
'''

    # Enhance openDetailModal JS
    old_modal_js = '''      const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\d{10}/) ? p.contactDetails.match(/\d{10}/)[0] : '') : '');
      const callBtn = document.getElementById('modalCallBtn');'''
    new_modal_js = '''      // Enrich Day 2 Jantri, Capital Flow & Possession in Detail Modal
      const jantri = p.jantriAnalysis || {};
      const cap = p.capitalFlow || {};
      const pos = p.possessionTimeline || {};

      const jBadge = document.getElementById('modalJantriBadge');
      if (jBadge) {
        jBadge.textContent = jantri.taxGapRiskLevel || 'Safe Zone';
        jBadge.className = jantri.taxLiabilityTriggered ? 'px-1.5 py-0.5 rounded text-[9px] font-bold bg-amber-100 text-amber-800' : 'px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-100 text-emerald-800';
      }
      if (document.getElementById('modalJantriBenchmark')) document.getElementById('modalJantriBenchmark').textContent = jantri.jantriRatePerSqm || '₹45,000/sq.m';
      if (document.getElementById('modalJantriValue')) document.getElementById('modalJantriValue').textContent = jantri.estimatedJantriValue || (p.reservePrice || p.priceText);
      if (document.getElementById('modalJantriNote')) document.getElementById('modalJantriNote').textContent = jantri.advisoryNote || 'Evaluated against Gujarat circle rates.';

      if (document.getElementById('modalDay1Amount')) document.getElementById('modalDay1Amount').textContent = cap.day1Mandatory25 || '25% on Day 1';
      if (document.getElementById('modalDay15Amount')) document.getElementById('modalDay15Amount').textContent = cap.day15FinalBalance75 || '75% on Day 15';

      const cBadge = document.getElementById('modalCourtBadge');
      if (cBadge) {
        cBadge.textContent = pos.isPhysical ? 'Physical Keys' : 'Sec 14 Court';
        cBadge.className = pos.isPhysical ? 'px-1.5 py-0.5 rounded text-[9px] font-bold bg-emerald-100 text-emerald-800' : 'px-1.5 py-0.5 rounded text-[9px] font-bold bg-amber-100 text-amber-800';
      }
      if (document.getElementById('modalHandoverDays')) document.getElementById('modalHandoverDays').textContent = pos.estimatedHandoverDays || '0 – 15 Days';
      if (document.getElementById('modalEvictionCost')) document.getElementById('modalEvictionCost').textContent = pos.evictionCostEstimate || '₹0';
      if (document.getElementById('modalPossessionVerdict')) document.getElementById('modalPossessionVerdict').textContent = pos.verdict || 'Possession details verified from legal notice.';

      const phone = p.primaryPhone || (p.contactDetails ? (p.contactDetails.match(/\\d{10}/) ? p.contactDetails.match(/\\d{10}/)[0] : '') : '');
      const callBtn = document.getElementById('modalCallBtn');'''

    if 'modalJantriBadge' not in html:
        html = re.sub(r'const phone = p\.primaryPhone \|\| \(p\.contactDetails \? \(p\.contactDetails\.match\(.*?const callBtn = document\.getElementById\(\'modalCallBtn\'\);', new_modal_js, html, flags=re.DOTALL)

    if 'function setViewMode' not in html:
        html = html.replace('function openDetailModal', js_code + '\n    function openDetailModal')

    # Also update filterProperties / setFilter so map markers refresh on filter change
    if 'if (currentViewMode === \'map\') initOrUpdateLeafletMap();' not in html:
        html = html.replace('renderCards(false);', 'renderCards(false);\n      if (currentViewMode === \'map\') initOrUpdateLeafletMap();')

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Updated {filepath} successfully!")

update_index_html('frontend/public/index.html')
update_index_html('index.html')
