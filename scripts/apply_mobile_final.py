import sys
import os

sys.stdout.reconfigure(encoding='utf-8')

INDEX_FILE = r"E:\Projects\Bank Auction\index.html"
FRONTEND_INDEX_FILE = r"E:\Projects\Bank Auction\frontend\public\index.html"

with open(INDEX_FILE, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Map CSS to strictly contain tiles and prevent any overflow
map_css_old = """    #pdpLeafletMap {
      min-height: 288px;
    }"""

map_css_new = """    #pdpLeafletMap {
      min-height: 240px;
      overflow: hidden !important;
      max-width: 100% !important;
      position: relative !important;
    }
    #pdpLeafletMap .leaflet-pane,
    #pdpLeafletMap .leaflet-tile-pane,
    #pdpLeafletMap .leaflet-map-pane {
      max-width: 100% !important;
    }
    #leafletMapContainer {
      overflow: hidden !important;
      max-width: 100% !important;
    }"""

if map_css_old in content:
    content = content.replace(map_css_old, map_css_new, 1)
    print("Updated map CSS containment.")

# 2. Update renderCards footer for clean mobile hierarchy:
# On mobile: View Details button is full width (44px min touch target)
# Below it: 3 balanced action buttons (Call, WhatsApp, Tender Kit)
old_card_footer = """            <!-- CARD FOOTER ACTIONS -->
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

            </div>"""

new_card_footer = """            <!-- CARD FOOTER ACTIONS (Responsive Mobile Hierarchy) -->
            <div class="p-3 sm:p-4 bg-slate-50/80 dark:bg-slate-900/80 border-t border-slate-100 dark:border-white/10 flex flex-col sm:flex-row items-stretch sm:items-center gap-2" onclick="event.stopPropagation()">
              
              <!-- Primary CTA: View Property Details -->
              <button onclick="openPropertyDetail('${p.auctionId}')" class="w-full sm:flex-1 py-2.5 px-3 bg-emerald-600 hover:bg-emerald-700 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition shadow-sm cursor-pointer min-h-[44px]">
                <i data-lucide="eye" class="w-4 h-4"></i>
                <span>View Property Details</span>
              </button>

              <!-- Secondary Action Buttons Strip -->
              <div class="flex items-center gap-1.5 flex-shrink-0">
                ${phone ? `
                  <a href="tel:${phone}" onclick="event.stopPropagation()" class="flex-1 sm:flex-none p-2 sm:p-2.5 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl transition cursor-pointer shadow-xs flex items-center justify-center min-h-[40px] sm:min-h-[44px] min-w-[40px] sm:min-w-[44px]" title="Call Authorized Officer (${phone})">
                    <i data-lucide="phone" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
                    <span class="sm:hidden text-[11px] font-semibold ml-1">Call</span>
                  </a>
                ` : ''}

                <button onclick="event.stopPropagation(); openWhatsAppModal('${phone}', '${p.title.replace(/'/g, "\\\\'")}', '${p.auctionId}', '${p.reservePrice || p.priceText}')" class="flex-1 sm:flex-none p-2 sm:p-2.5 bg-emerald-50 dark:bg-emerald-950/60 hover:bg-emerald-100 dark:hover:bg-emerald-900/60 text-emerald-800 dark:text-emerald-300 border border-emerald-300 dark:border-emerald-700 rounded-xl transition cursor-pointer shadow-xs flex items-center justify-center min-h-[40px] sm:min-h-[44px] min-w-[40px] sm:min-w-[44px]" title="WhatsApp Inquiry">
                  <i data-lucide="message-square" class="w-4 h-4 text-emerald-600 dark:text-emerald-400"></i>
                  <span class="sm:hidden text-[11px] font-semibold ml-1">WhatsApp</span>
                </button>

                <a href="/api/v1/properties/${p.auctionId}/tender-kit" onclick="event.stopPropagation()" target="_blank" download="SARFAESI_Tender_Kit_${p.auctionId}.pdf" class="flex-1 sm:flex-none p-2 sm:p-2.5 bg-blue-50 dark:bg-blue-950/60 hover:bg-blue-100 dark:hover:bg-blue-900/60 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800 rounded-xl transition cursor-pointer shadow-xs flex items-center justify-center min-h-[40px] sm:min-h-[44px] min-w-[40px] sm:min-w-[44px]" title="Download Official SARFAESI Tender Kit (PDF)">
                  <i data-lucide="file-down" class="w-4 h-4 text-blue-600 dark:text-blue-400"></i>
                  <span class="sm:hidden text-[11px] font-semibold ml-1">Tender Kit</span>
                </a>
              </div>

            </div>"""

if old_card_footer in content:
    content = content.replace(old_card_footer, new_card_footer, 1)
    print("Updated card footer with mobile-responsive button hierarchy.")

# 3. Optimize Stepper Buttons in Bidding Simulator for mobile
old_stepper = """                <div class="flex items-center gap-1.5 flex-wrap">
                  <button onclick="adjustPdpBidStep(1)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+1 Step</button>
                  <button onclick="adjustPdpBidStep(2)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+2 Steps</button>
                  <button onclick="adjustPdpBidStep(5)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+5 Steps</button>
                  <button onclick="adjustPdpBidStep(10)" class="px-3 py-1.5 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition shadow-xs">+10</button>
                  <button onclick="resetPdpBidStep()" class="px-3 py-1.5 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-600 dark:text-slate-300 rounded-xl text-xs cursor-pointer transition">Reset</button>
                </div>"""

new_stepper = """                <div class="grid grid-cols-5 sm:flex sm:items-center gap-1 sm:gap-1.5 w-full sm:w-auto">
                  <button onclick="adjustPdpBidStep(1)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+1</button>
                  <button onclick="adjustPdpBidStep(2)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+2</button>
                  <button onclick="adjustPdpBidStep(5)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+5</button>
                  <button onclick="adjustPdpBidStep(10)" class="py-2 sm:px-3 bg-blue-100 hover:bg-blue-200 dark:bg-blue-900/60 text-blue-800 dark:text-blue-200 rounded-xl font-bold text-xs cursor-pointer transition text-center shadow-xs">+10</button>
                  <button onclick="resetPdpBidStep()" class="py-2 sm:px-3 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-600 dark:text-slate-300 rounded-xl text-xs cursor-pointer transition text-center">Reset</button>
                </div>"""

if old_stepper in content:
    content = content.replace(old_stepper, new_stepper, 1)
    print("Optimized Bidding Simulator stepper buttons for mobile.")

# 4. Update Key Attributes Grid padding for mobile
old_grid = '<div class="grid grid-cols-2 sm:grid-cols-3 gap-3.5">'
new_grid = '<div class="grid grid-cols-2 sm:grid-cols-3 gap-2 sm:gap-3.5">'
content = content.replace(old_grid, new_grid, 1)

with open(INDEX_FILE, 'w', encoding='utf-8') as f:
    f.write(content)
print(f"Successfully saved {INDEX_FILE}")

with open(FRONTEND_INDEX_FILE, 'w', encoding='utf-8') as f:
    f.write(content)
print(f"Successfully synced {FRONTEND_INDEX_FILE}")
