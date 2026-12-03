INDEX_PATH = r"e:\Projects\Bank Auction\repo\frontend\public\index.html"

with open(INDEX_PATH, "r", encoding="utf-8") as f:
    html = f.read()

old_block = """        <!-- Center Search & Command Palette Trigger (Wide, Prominent & Protected by min-width) -->
        <div class="hidden md:flex flex-1 min-w-[260px] lg:min-w-[340px] xl:min-w-[420px] max-w-xl mx-2 lg:mx-4">
          <div class="relative w-full flex items-center">
            <i data-lucide="search" class="w-4 h-4 text-[#8A6017] absolute left-3.5 pointer-events-none"></i>
            <input 
              id="searchInput" 
              type="text" 
              oninput="handleSearch(this.value)"
              placeholder="Search Locality (Paldi, Vatva), Bank, or #Auction ID..." 
              class="w-full bg-slate-50/95 hover:bg-white dark:bg-slate-950 border border-slate-300/90 dark:border-white/15 focus:bg-white focus:border-[#C59235] focus:ring-4 focus:ring-[#C59235]/15 rounded-xl pl-10 pr-14 py-2.5 text-xs sm:text-[13px] placeholder-slate-400 outline-none transition font-medium text-[#0A1628] dark:text-slate-200 shadow-inner"
            />
            <button onclick="openCommandPalette()" class="absolute right-2 px-2 py-0.5 rounded-md bg-[#0A1628] text-[#F5EBD6] text-[10px] font-mono font-bold border border-[#C59235]/50 transition cursor-pointer shadow-xs" title="Open Instant Command Palette (Ctrl+K)">
              ⌘K
            </button>
          </div>
        </div>

        <!-- Right Controls (Cohesive Navy, Gold & Slate Hierarchy) -->
        <div class="flex items-center gap-1.5 flex-shrink-0">

          <!-- Experience Mode Switcher (Basic vs Advance) -->
          <div class="flex items-center bg-slate-100/90 dark:bg-slate-900 p-0.5 rounded-xl border border-slate-200/90 dark:border-white/10 shadow-xs" title="Switch Catalog Experience">
            <button id="navModeBasicBtn" onclick="setExperienceMode('basic')" class="flex items-center gap-1 px-2 sm:px-2.5 py-1 sm:py-1.5 rounded-lg text-[10px] sm:text-xs font-bold transition cursor-pointer" title="Basic Mode: Essential property details for retail buyers">
              <i data-lucide="home" class="w-3 h-3"></i>
              <span>Basic</span>
            </button>
            <button id="navModeAdvanceBtn" onclick="setExperienceMode('advance')" class="flex items-center gap-1 px-2 sm:px-2.5 py-1 sm:py-1.5 rounded-lg text-[10px] sm:text-xs font-bold transition cursor-pointer" title="Advance Mode: Full institutional SARFAESI, Jantri Tax and Legal Dossier">
              <i data-lucide="layers" class="w-3 h-3"></i>
              <span>Advance</span>
            </button>
          </div>
          
          <!-- Compare Button -->
          <button onclick="openCompareModal()" id="navCompareBtn" class="px-2 sm:px-2.5 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="Compare Selected Properties Side-by-Side">
            <i data-lucide="scale" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span class="hidden xl:inline">Compare</span>
            <span id="navCompareCount" class="px-1.5 py-0.5 rounded-full bg-[#0A1628] text-[#F5EBD6] text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>

          <!-- Shortlist / Saved Button -->
          <button onclick="filterBySaved()" id="navSavedBtn" class="px-2 sm:px-2.5 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="View Saved / Shortlisted Properties">
            <i data-lucide="bookmark" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span class="hidden xl:inline">Shortlist</span>
            <span id="navSavedCount" class="px-1.5 py-0.5 rounded-full bg-[#C59235] text-white text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>"""

new_block = """        <!-- Center Search & Command Palette Trigger (Wide, Prominent & Balanced) -->
        <div class="hidden md:flex flex-1 min-w-[220px] lg:min-w-[320px] xl:min-w-[380px] max-w-lg mx-2 lg:mx-3">
          <div class="relative w-full flex items-center">
            <i data-lucide="search" class="w-4 h-4 text-[#8A6017] absolute left-3.5 pointer-events-none"></i>
            <input 
              id="searchInput" 
              type="text" 
              oninput="handleSearch(this.value)"
              placeholder="Search Locality (Paldi, Vatva), Bank, or #Auction ID..." 
              class="w-full bg-slate-50/95 hover:bg-white dark:bg-slate-950 border border-slate-300/90 dark:border-white/15 focus:bg-white focus:border-[#C59235] focus:ring-4 focus:ring-[#C59235]/15 rounded-xl pl-10 pr-14 py-2.5 text-xs placeholder-slate-400 outline-none transition font-medium text-[#0A1628] dark:text-slate-200 shadow-inner"
            />
            <button onclick="openCommandPalette()" class="absolute right-2 px-2 py-0.5 rounded-md bg-[#0A1628] text-[#F5EBD6] text-[10px] font-mono font-bold border border-[#C59235]/50 transition cursor-pointer shadow-xs" title="Open Instant Command Palette (Ctrl+K)">
              ⌘K
            </button>
          </div>
        </div>

        <!-- Right Controls (Cohesive Navy, Gold & Slate Hierarchy) -->
        <div class="flex items-center gap-1.5 flex-shrink-0">

          <!-- Experience Mode Switcher (Basic vs Advance) -->
          <div class="flex items-center bg-slate-100/90 dark:bg-slate-900 p-0.5 rounded-xl border border-slate-200/90 dark:border-white/10 shadow-xs" title="Switch Catalog Experience">
            <button id="navModeBasicBtn" onclick="setExperienceMode('basic')" class="flex items-center gap-1 px-2 py-1 sm:py-1.5 rounded-lg text-[10px] sm:text-[11px] font-bold transition cursor-pointer" title="Basic Mode: Essential property details for retail buyers">
              <i data-lucide="home" class="w-3 h-3"></i>
              <span>Basic</span>
            </button>
            <button id="navModeAdvanceBtn" onclick="setExperienceMode('advance')" class="flex items-center gap-1 px-2 py-1 sm:py-1.5 rounded-lg text-[10px] sm:text-[11px] font-bold transition cursor-pointer" title="Advance Mode: Full institutional SARFAESI, Jantri Tax and Legal Dossier">
              <i data-lucide="layers" class="w-3 h-3"></i>
              <span>Advance</span>
            </button>
          </div>
          
          <!-- Compare Button -->
          <button onclick="openCompareModal()" id="navCompareBtn" class="px-2 sm:px-2.5 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="Compare Selected Properties Side-by-Side">
            <i data-lucide="scale" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span class="hidden 2xl:inline">Compare</span>
            <span id="navCompareCount" class="px-1.5 py-0.5 rounded-full bg-[#0A1628] text-[#F5EBD6] text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>

          <!-- Shortlist / Saved Button -->
          <button onclick="filterBySaved()" id="navSavedBtn" class="px-2 sm:px-2.5 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="View Saved / Shortlisted Properties">
            <i data-lucide="bookmark" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span class="hidden 2xl:inline">Shortlist</span>
            <span id="navSavedCount" class="px-1.5 py-0.5 rounded-full bg-[#C59235] text-white text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>"""

normalized = html.replace("\r\n", "\n")
assert old_block in normalized, "old_block not found!"
normalized = normalized.replace(old_block, new_block, 1)

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(normalized)

print("Balanced navbar search width and right controls!")
