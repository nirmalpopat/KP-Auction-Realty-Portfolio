p = r"e:\Projects\Bank Auction\repo\frontend\public\index.html"
with open(p, "r", encoding="utf-8") as f:
    h = f.read()

h = h.replace(
    'class="inline-flex text-[9px] sm:text-[11px] font-bold px-1.5 sm:px-2.5 py-0.5 bg-amber-50',
    'class="hidden sm:inline-flex text-[9px] sm:text-[11px] font-bold px-1.5 sm:px-2.5 py-0.5 bg-amber-50'
)
h = h.replace(
    'class="md:hidden p-1.5 rounded-xl border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-mono font-bold flex items-center gap-1 cursor-pointer shadow-xs" title="Quick Command Search (Ctrl+K)"',
    'class="hidden sm:flex md:hidden p-1.5 rounded-xl border border-slate-200 dark:border-white/10 bg-slate-50 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-mono font-bold items-center gap-1 cursor-pointer shadow-xs" title="Quick Command Search (Ctrl+K)"'
)
h = h.replace(
    "const posText = isPhysical ? 'Physical Possession' : 'Symbolic Possession';",
    'const posText = isPhysical ? \'<span class="sm:hidden">Physical</span><span class="hidden sm:inline">Physical Possession</span>\' : \'<span class="sm:hidden">Symbolic</span><span class="hidden sm:inline">Symbolic Possession</span>\';'
)

with open(p, "w", encoding="utf-8") as f:
    f.write(h)
print("Applied mobile header and card badge spacing polish!")
