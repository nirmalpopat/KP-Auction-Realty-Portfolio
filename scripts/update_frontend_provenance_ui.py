import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent

html_path = ROOT / 'frontend' / 'public' / 'index.html'
content = html_path.read_text(encoding='utf-8')

# 1. Update isPhoto & getAssetBadgeInfo to recognize /maps/ and /media/baanknet/
old_badge_fn = """    // Helper: Identify visual asset type accurately
    function isPhoto(src) {
      if (!src) return false;
      const s = src.toLowerCase();
      return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint');
    }

    function getAssetBadgeInfo(src) {
      if (!src) return { label: '📷 Verified Bank Asset', class: 'bg-slate-100 text-slate-800 border-slate-300' };
      if (src.includes('/notices/') || src.includes('notice_')) {
        return { label: '📜 Official Bank Statutory Notice', class: 'bg-amber-50 text-amber-800 border-amber-300' };
      }
      if (src.includes('cadastral_')) {
        return { label: '🗺️ AnyRoR Cadastral Land Map', class: 'bg-sky-50 text-sky-800 border-sky-300' };
      }
      if (src.includes('blueprint_')) {
        return { label: '📐 Architectural Floor Plan', class: 'bg-indigo-50 text-indigo-800 border-indigo-300' };
      }
      return { label: '📷 Verified Bank Surveyor Photo', class: 'bg-emerald-50 text-emerald-800 border-emerald-300' };
    }"""

new_badge_fn = """    // Helper: Identify visual asset type accurately
    function isPhoto(src) {
      if (!src) return false;
      const s = src.toLowerCase();
      return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint') && !s.includes('/maps/');
    }

    function getAssetBadgeInfo(src) {
      if (!src) return { label: '📷 Verified Bank Asset', class: 'bg-slate-100 text-slate-800 border-slate-300' };
      if (src.includes('/notices/') || src.includes('notice_')) {
        return { label: '📜 Official Bank Statutory Notice', class: 'bg-amber-50 text-amber-800 border-amber-300' };
      }
      if (src.includes('cadastral_') || src.includes('/maps/')) {
        return { label: '🗺️ AnyRoR Cadastral Land Map', class: 'bg-sky-50 text-sky-800 border-sky-300' };
      }
      if (src.includes('blueprint_')) {
        return { label: '📐 Architectural Floor Plan', class: 'bg-indigo-50 text-indigo-800 border-indigo-300' };
      }
      return { label: '📷 Verified Bank Surveyor Photo', class: 'bg-emerald-50 text-emerald-800 border-emerald-300' };
    }"""

# Normalize CRLF -> LF for matching
content_lf = content.replace('\r\n', '\n')
assert old_badge_fn in content_lf, "old_badge_fn not found"
content_lf = content_lf.replace(old_badge_fn, new_badge_fn, 1)

# 2. Update featured sort so VERIFIED_PHOTO_FOUND comes first
old_sort = """      } else if (sortMode === 'featured') {
        filtered.sort((a, b) => {
          const sa = a.aiDueDiligence ? parseFloat(a.aiDueDiligence.investmentScore) || 7 : 7;
          const sb = b.aiDueDiligence ? parseFloat(b.aiDueDiligence.investmentScore) || 7 : 7;
          return sb - sa;
        });
      }"""

new_sort = """      } else if (sortMode === 'featured') {
        filtered.sort((a, b) => {
          const pa = (a.imageStatus === 'VERIFIED_PHOTO_FOUND' || (a.realPhotoUrl && a.realPhotoUrl.includes('/media/'))) ? 1 : 0;
          const pb = (b.imageStatus === 'VERIFIED_PHOTO_FOUND' || (b.realPhotoUrl && b.realPhotoUrl.includes('/media/'))) ? 1 : 0;
          if (pb !== pa) return pb - pa;
          const sa = a.aiDueDiligence ? parseFloat(a.aiDueDiligence.investmentScore) || 7 : 7;
          const sb = b.aiDueDiligence ? parseFloat(b.aiDueDiligence.investmentScore) || 7 : 7;
          return sb - sa;
        });
      }"""

assert old_sort in content_lf, "old_sort not found"
content_lf = content_lf.replace(old_sort, new_sort, 1)

# 3. Update local isPhoto inside renderCards and add Image Provenance pill on card
old_card_photo = """        const isPhoto = (src) => {
          if (!src) return false;
          const s = src.toLowerCase();
          return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint');
        };"""

new_card_photo = """        const isPhoto = (src) => {
          if (!src) return false;
          const s = src.toLowerCase();
          return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint') && !s.includes('/maps/');
        };"""

assert old_card_photo in content_lf, "old_card_photo not found"
content_lf = content_lf.replace(old_card_photo, new_card_photo, 1)

# 4. Add Rule 3 Image Sourcing & Verification Audit Trail box in #detailModal HTML
old_verdict_html = """        <div class="p-3.5 bg-blue-50 dark:bg-indigo-950/40 border border-blue-200 dark:border-indigo-500/30 rounded-xl space-y-1">
          <div class="text-xs font-bold text-blue-900 dark:text-indigo-300 flex items-center gap-1.5">
            <i data-lucide="sparkles" class="w-3.5 h-3.5"></i> Offline Legal Engine Verdict
          </div>
          <p id="modalVerdict" class="text-xs text-blue-950 dark:text-slate-300 leading-relaxed"></p>
        </div>
      </div>"""

new_verdict_html = """        <div class="p-3.5 bg-blue-50 dark:bg-indigo-950/40 border border-blue-200 dark:border-indigo-500/30 rounded-xl space-y-1">
          <div class="text-xs font-bold text-blue-900 dark:text-indigo-300 flex items-center gap-1.5">
            <i data-lucide="sparkles" class="w-3.5 h-3.5"></i> Offline Legal Engine Verdict
          </div>
          <p id="modalVerdict" class="text-xs text-blue-950 dark:text-slate-300 leading-relaxed"></p>
        </div>

        <!-- RULE 3: IMAGE SOURCING & VERIFICATION AUDIT TRAIL -->
        <div id="modalImageProvenanceBox" class="p-3.5 bg-slate-50 dark:bg-slate-900/80 border border-slate-200 dark:border-white/10 rounded-xl space-y-2">
          <div class="flex items-center justify-between gap-2">
            <div class="text-xs font-bold text-slate-900 dark:text-white flex items-center gap-1.5">
              <i data-lucide="file-search" class="w-4 h-4 text-emerald-600"></i> Image Sourcing &amp; Verification Audit Trail (Rule 3)
            </div>
            <span id="modalImageStatusBadge" class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-100 text-emerald-800 border border-emerald-300">
              VERIFIED_PHOTO_FOUND
            </span>
          </div>
          <div id="modalImageSourceInfo" class="text-[11px] text-slate-600 dark:text-slate-400 font-mono break-all"></div>
          <div id="modalImageStepsList" class="space-y-1 text-[11px] text-slate-700 dark:text-slate-300 pt-1 border-t border-slate-200/70 dark:border-white/5"></div>
        </div>
      </div>"""

assert old_verdict_html in content_lf, "old_verdict_html not found"
content_lf = content_lf.replace(old_verdict_html, new_verdict_html, 1)

# 5. Populate modalImageProvenanceBox inside openDetailModal(auctionId)
old_verdict_js = """      document.getElementById('modalVerdict').textContent = ai.verdict || 'Standard bank recovery asset under SARFAESI Act.';"""

new_verdict_js = """      document.getElementById('modalVerdict').textContent = ai.verdict || 'Standard bank recovery asset under SARFAESI Act.';

      // Populate Rule 3 Image Sourcing & Verification Audit Trail
      const prov = p.imageProvenance || (p.aiDueDiligence && p.aiDueDiligence.imageProvenance) || {};
      const imgStatus = p.imageStatus || prov.status || 'EXHAUSTED_NOTICE_ONLY';
      const statusBadgeEl = document.getElementById('modalImageStatusBadge');
      const sourceInfoEl = document.getElementById('modalImageSourceInfo');
      const stepsListEl = document.getElementById('modalImageStepsList');
      if (statusBadgeEl) {
        statusBadgeEl.textContent = imgStatus;
        if (imgStatus === 'VERIFIED_PHOTO_FOUND') {
          statusBadgeEl.className = 'px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-100 text-emerald-800 border border-emerald-300';
        } else {
          statusBadgeEl.className = 'px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-amber-100 text-amber-800 border border-amber-300';
        }
      }
      if (sourceInfoEl) {
        sourceInfoEl.textContent = `Portal: ${prov.sourcePortal || 'eAuctionsIndia + Baanknet API'} | Source: ${prov.originalSourceUrl || p.detailUrl || ''}`;
      }
      if (stepsListEl) {
        const steps = prov.stepsExecuted || [];
        stepsListEl.innerHTML = steps.map(s => `
          <div class="flex items-start gap-1.5">
            <span class="text-emerald-600 font-bold">▸</span>
            <span>${s}</span>
          </div>
        `).join('');
      }"""

assert old_verdict_js in content_lf, "old_verdict_js not found"
content_lf = content_lf.replace(old_verdict_js, new_verdict_js, 1)

# 6. Also update detailThumbStrip and modalThumbStrip to recognize /maps/
content_lf = content_lf.replace("if (ph.includes('cadastral')) shortLabel = 'Map';", "if (ph.includes('cadastral') || ph.includes('/maps/')) shortLabel = 'Map';")
content_lf = content_lf.replace("if (ph.includes('cadastral')) short = 'Map';", "if (ph.includes('cadastral') || ph.includes('/maps/')) short = 'Map';")
content_lf = content_lf.replace("else if (ph.includes('cadastral_')) label = 'Map';", "else if (ph.includes('cadastral_') || ph.includes('/maps/')) label = 'Map';")
content_lf = content_lf.replace("else if (currentSrc.includes('cadastral_')) label = 'Gujarat Revenue (AnyRoR) 7/12 Cadastral Survey Map';", "else if (currentSrc.includes('cadastral_') || currentSrc.includes('/maps/')) label = 'Gujarat Revenue (AnyRoR) 7/12 Cadastral Survey Map';")

for target in [
    ROOT / 'frontend' / 'public' / 'index.html',
    ROOT / 'public' / 'index.html',
    ROOT / 'index.html'
]:
    target.write_text(content_lf, encoding='utf-8')
    print(f"Updated {target}")
