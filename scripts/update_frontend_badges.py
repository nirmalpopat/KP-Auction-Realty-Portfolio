import os

def update_file(filepath):
    if not os.path.exists(filepath):
        print(f"File not found: {filepath}")
        return
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Update getAssetBadgeInfo definition and add isPhoto
    old_func = """    // Helper: Identify visual asset type accurately
    function getAssetBadgeInfo(src) {
      if (!src) return { label: '📷 Verified Property Asset', class: 'bg-slate-100 text-slate-800 border-slate-300' };
      if (src.includes('/notices/') || src.includes('notice_')) {
        return { label: '📜 Official Bank Sale Notice', class: 'bg-amber-50 text-amber-800 border-amber-300' };
      }
      if (src.includes('cadastral_')) {
        return { label: '🗺️ AnyRoR Cadastral Land Map', class: 'bg-sky-50 text-sky-800 border-sky-300' };
      }
      if (src.includes('blueprint_')) {
        return { label: '📐 Architectural Floor Plan', class: 'bg-indigo-50 text-indigo-800 border-indigo-300' };
      }
      return { label: '📷 Verified Property Photo', class: 'bg-emerald-50 text-emerald-800 border-emerald-300' };
    }"""

    new_func = """    // Helper: Identify visual asset type accurately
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

    if old_func in content:
        content = content.replace(old_func, new_func)
        print(f"Updated getAssetBadgeInfo in {filepath}")
    else:
        print(f"old_func not found in {filepath}")

    # 2. Update modal thumbnail ribbon
    old_modal_ribbon = "else if (ph.includes('photo_') || ph.includes('paldi') || ph.includes('murlidhar') || ph.includes('angel')) short = `Photo ${idx+1}`;"
    new_modal_ribbon = "else if (isPhoto(ph)) short = `Photo ${idx+1}`;"
    if old_modal_ribbon in content:
        content = content.replace(old_modal_ribbon, new_modal_ribbon)
        print(f"Updated modal ribbon in {filepath}")

    # 3. Save
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"Saved {filepath}")

for fp in ['frontend/public/index.html', 'public/index.html', 'index.html']:
    update_file(fp)
