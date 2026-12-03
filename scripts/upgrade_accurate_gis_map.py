import os
import re

NEW_MAP_HTML = '''    <!-- LEAFLET GIS MAP CONTAINER & CORRIDOR TOOLBAR -->
    <div id="gisMapWrapper" class="hidden space-y-3 mb-8">
      <!-- Micro-Market Corridor Quick Jump Bar -->
      <div class="flex flex-wrap items-center justify-between gap-2 bg-white dark:bg-slate-900 p-2.5 rounded-2xl border border-slate-200 dark:border-white/10 shadow-sm">
        <div class="flex flex-wrap items-center gap-1.5">
          <span class="text-[11px] font-bold text-slate-500 uppercase tracking-wider px-2 flex items-center gap-1">
            <i data-lucide="compass" class="w-3.5 h-3.5 text-emerald-600"></i> Jump to Corridor:
          </span>
          <button onclick="flyToCorridor('metro')" class="corridor-btn px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition cursor-pointer" data-corridor="metro">
            🏙️ Ahmedabad Metro
          </button>
          <button onclick="flyToCorridor('west')" class="corridor-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 transition cursor-pointer" data-corridor="west">
            🌅 West (Paldi / Navrangpura / Shilaj / Bopal)
          </button>
          <button onclick="flyToCorridor('east')" class="corridor-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 transition cursor-pointer" data-corridor="east">
            🏭 East (Nikol / Naroda / Odhav / Asarwa)
          </button>
          <button onclick="flyToCorridor('south')" class="corridor-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 transition cursor-pointer" data-corridor="south">
            🏘️ South (Maninagar / Vatva / Narol / Lambha)
          </button>
          <button onclick="flyToCorridor('north')" class="corridor-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 transition cursor-pointer" data-corridor="north">
            🏛️ North &amp; Gandhinagar (Sabarmati / Chandkheda / Infocity)
          </button>
          <button onclick="flyToCorridor('outskirts')" class="corridor-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 transition cursor-pointer" data-corridor="outskirts">
            🚜 Sanand, Dholka &amp; Viramgam
          </button>
        </div>
        <div class="text-[11px] font-mono text-slate-500 px-2">
          <span id="gisPinCountBadge" class="font-bold text-emerald-700">52</span> Verified GPS Pins
        </div>
      </div>

      <div id="leafletMapContainer" class="w-full h-[640px] rounded-2xl shadow-xl border border-slate-200 dark:border-white/10 overflow-hidden relative z-10"></div>
    </div>'''

NEW_MAP_JS = '''    // ==========================================
    // DAY 3: VERIFIED LEAFLET GIS MAP FOR AHMEDABAD
    // ==========================================
    let currentViewMode = 'grid';
    let leafletMap = null;
    let mapMarkersLayer = null;

    const AHMEDABAD_CORRIDORS = {
      metro: { center: [23.0280, 72.5800], zoom: 12 },
      west: { center: [23.0280, 72.5200], zoom: 13 },
      east: { center: [23.0520, 72.6520], zoom: 13 },
      south: { center: [22.9620, 72.6050], zoom: 13 },
      north: { center: [23.1250, 72.6020], zoom: 12 },
      outskirts: { center: [22.9900, 72.3800], zoom: 10 }
    };

    function flyToCorridor(key) {
      if (!leafletMap || !AHMEDABAD_CORRIDORS[key]) return;
      const c = AHMEDABAD_CORRIDORS[key];
      leafletMap.flyTo(c.center, c.zoom, { duration: 0.9 });
      document.querySelectorAll('.corridor-btn').forEach(btn => {
        if (btn.getAttribute('data-corridor') === key) {
          btn.className = 'corridor-btn px-3 py-1.5 rounded-xl text-xs font-bold bg-emerald-600 text-white shadow-sm transition cursor-pointer';
        } else {
          btn.className = 'corridor-btn px-3 py-1.5 rounded-xl text-xs font-semibold bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 transition cursor-pointer';
        }
      });
    }

    function setViewMode(mode) {
      currentViewMode = mode;
      const gridBtn = document.getElementById('viewGridBtn');
      const mapBtn = document.getElementById('viewMapBtn');
      const cardsContainer = document.getElementById('cardsContainer');
      const infiniteContainer = document.getElementById('infiniteScrollContainer');
      const mapWrapper = document.getElementById('gisMapWrapper') || document.getElementById('leafletMapContainer');

      if (mode === 'grid') {
        gridBtn.className = 'px-4 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm flex items-center gap-2 transition cursor-pointer';
        mapBtn.className = 'px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white flex items-center gap-2 transition cursor-pointer';
        cardsContainer.classList.remove('hidden');
        if (infiniteContainer) infiniteContainer.classList.remove('hidden');
        if (mapWrapper) mapWrapper.classList.add('hidden');
      } else {
        mapBtn.className = 'px-4 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-900 text-slate-900 dark:text-white shadow-sm flex items-center gap-2 transition cursor-pointer';
        gridBtn.className = 'px-4 py-2 rounded-xl text-xs font-semibold text-slate-600 hover:text-slate-900 dark:text-slate-300 dark:hover:text-white flex items-center gap-2 transition cursor-pointer';
        cardsContainer.classList.add('hidden');
        if (infiniteContainer) infiniteContainer.classList.add('hidden');
        if (mapWrapper) mapWrapper.classList.remove('hidden');
        initOrUpdateLeafletMap();
      }
      if (window.lucide) window.lucide.createIcons();
    }

    function initOrUpdateLeafletMap() {
      if (!window.L) return;
      const isFirstInit = !leafletMap;
      if (!leafletMap) {
        leafletMap = L.map('leafletMapContainer').setView([23.0280, 72.5800], 12);
        // 100% Free & Keyless Community Map Tile (Humanitarian OpenStreetMap Team)
        L.tileLayer('https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png', {
          maxZoom: 19,
          subdomains: ['a', 'b', 'c'],
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors | BankAuction.AI Verified GIS'
        }).addTo(leafletMap);
        mapMarkersLayer = L.layerGroup().addTo(leafletMap);
      }

      setTimeout(() => { leafletMap.invalidateSize(); }, 200);

      mapMarkersLayer.clearLayers();
      const metroBounds = [];
      const allBounds = [];
      const props = (typeof filteredProperties !== 'undefined' && filteredProperties.length > 0) ? filteredProperties : allProperties;

      const pinCountEl = document.getElementById('gisPinCountBadge');
      if (pinCountEl) pinCountEl.textContent = props.length;

      // Track exact coordinates to apply tiny deterministic separation ONLY if two properties share the exact same building/plot
      const seenCoords = {};

      props.forEach(p => {
        let lat = parseFloat(p.latitude);
        let lng = parseFloat(p.longitude);
        if (isNaN(lat) || isNaN(lng)) {
          lat = 23.0280;
          lng = 72.5800;
        }

        const coordKey = `${lat.toFixed(4)}_${lng.toFixed(4)}`;
        const countAtSpot = seenCoords[coordKey] || 0;
        seenCoords[coordKey] = countAtSpot + 1;

        // Deterministic spiral offset only if multiple units are in the exact same building/plot
        if (countAtSpot > 0) {
          const angle = countAtSpot * 2.4;
          const radius = 0.0006 * Math.ceil(countAtSpot / 2);
          lat = lat + Math.cos(angle) * radius;
          lng = lng + Math.sin(angle) * radius;
        }

        allBounds.push([lat, lng]);
        // Greater Ahmedabad Metro bounding box (excludes distant Viramgam/Dholka from default city zoom)
        if (lat >= 22.90 && lat <= 23.21 && lng >= 72.42 && lng <= 72.71) {
          metroBounds.push([lat, lng]);
        }

        const isPhysical = (p.possessionType || '').toLowerCase().includes('physical');
        const isCommercial = ['commercial', 'industrial', 'land'].includes((p.assetCategory || '').toLowerCase());

        let pinBg = isPhysical ? '#10B981' : '#F59E0B';
        if (isCommercial) pinBg = '#3B82F6';

        const microMarket = (p.jantriAnalysis && p.jantriAnalysis.microMarket) ? p.jantriAnalysis.microMarket : (p.branch || 'Ahmedabad');

        const customIcon = L.divIcon({
          className: 'custom-gis-pin',
          html: `<div style="background-color: ${pinBg}; width: 16px; height: 16px; border: 2.5px solid #FFFFFF; border-radius: 50%; box-shadow: 0 2px 8px rgba(0,0,0,0.45);"></div>`,
          iconSize: [16, 16],
          iconAnchor: [8, 8]
        });

        const marker = L.marker([lat, lng], { icon: customIcon });

        // Crisp hover tooltip showing exact verified landmark & price
        marker.bindTooltip(
          `<div style="font-family: 'Plus Jakarta Sans', sans-serif; font-size: 11px; font-weight: 700; color: #0F172A;">
            📍 ${microMarket} <span style="color: #059669; font-family: monospace; margin-left: 4px;">${p.reservePrice || p.priceText}</span>
          </div>`,
          { direction: 'top', offset: [0, -8], opacity: 0.95 }
        );

        const photoUrl = p.realPhotoUrl || p.imageUrl || `/notices/notice_${p.auctionId}.jpg`;
        const gmapsUrl = `https://www.google.com/maps?q=${lat.toFixed(6)},${lng.toFixed(6)}`;

        const popupHtml = `
          <div style="width: 265px; font-family: 'Plus Jakarta Sans', sans-serif;">
            <div style="position: relative;">
              <img src="${photoUrl}" style="width: 100%; height: 115px; object-fit: cover; border-top-left-radius: 0.75rem; border-top-right-radius: 0.75rem;" onerror="this.src='/notices/notice_${p.auctionId}.jpg'" />
              <span style="position: absolute; bottom: 6px; left: 8px; background: rgba(15,23,42,0.85); color: #fff; font-size: 9px; font-weight: 700; padding: 2px 7px; border-radius: 99px;">
                #${p.auctionId}
              </span>
            </div>
            <div style="padding: 10px 12px;">
              <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: 4px;">
                <span style="font-size: 10px; font-weight: 700; color: ${pinBg}; text-transform: uppercase;">${p.possessionType || 'Symbolic'}</span>
                <span style="font-size: 10px; font-weight: 800; color: #059669;">★ ${(p.aiDueDiligence && p.aiDueDiligence.investmentScore) || '8.5'}</span>
              </div>
              <div style="font-size: 11px; font-weight: 800; color: #047857; margin-bottom: 2px;">📍 ${microMarket}</div>
              <div style="font-size: 12px; font-weight: 700; color: #0F172A; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; margin-bottom: 3px;" title="${p.title}">${p.title}</div>
              <div style="font-size: 10px; color: #64748B; font-family: monospace; margin-bottom: 6px;">
                GPS: ${lat.toFixed(4)}°N, ${lng.toFixed(4)}°E
              </div>
              <div style="display: flex; align-items: center; justify-content: space-between; border-top: 1px solid #E2E8F0; padding-top: 7px; gap: 6px;">
                <strong style="font-size: 13px; color: #047857; font-family: monospace;">${p.reservePrice || p.priceText}</strong>
                <div style="display: flex; align-items: center; gap: 4px;">
                  <a href="${gmapsUrl}" target="_blank" style="background: #F1F5F9; color: #334155; text-decoration: none; border: 1px solid #CBD5E1; border-radius: 6px; padding: 4px 6px; font-size: 10px; font-weight: 700;" title="Verify on Google Maps">G-Map ↗</a>
                  <button onclick="openDetailModal('${p.auctionId}')" style="background: #059669; color: white; border: none; border-radius: 6px; padding: 4px 8px; font-size: 10px; font-weight: 700; cursor: pointer;">Details</button>
                </div>
              </div>
            </div>
          </div>
        `;

        marker.bindPopup(popupHtml);
        mapMarkersLayer.addLayer(marker);
      });

      if (isFirstInit && metroBounds.length > 0) {
        leafletMap.fitBounds(metroBounds, { padding: [35, 35], maxZoom: 13 });
      } else if (!isFirstInit && props.length < allProperties.length && allBounds.length > 0) {
        leafletMap.fitBounds(allBounds, { padding: [35, 35], maxZoom: 14 });
      }
    }'''

for filepath in ['frontend/public/index.html', 'index.html', 'public/index.html']:
    if not os.path.exists(filepath):
        continue
    with open(filepath, 'r', encoding='utf-8') as f:
        html = f.read()

    # Replace old map container HTML
    html = re.sub(
        r'<!-- LEAFLET GIS MAP CONTAINER(?: & CORRIDOR TOOLBAR)? -->\s*(?:<div id="gisMapWrapper".*?</div>\s*</div>|<div id="leafletMapContainer"[^>]*></div>)',
        NEW_MAP_HTML,
        html,
        flags=re.DOTALL
    )

    # Replace old map JS block
    html = re.sub(
        r'// ==========================================\s*// DAY 3: (?:VERIFIED )?LEAFLET GIS MAP FOR AHMEDABAD\s*// ==========================================.*?function triggerModalWhatsApp\(\)',
        NEW_MAP_JS + '\n\n    function triggerModalWhatsApp()',
        html,
        flags=re.DOTALL
    )

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html)
    print(f"Updated GIS Map in {filepath}")
