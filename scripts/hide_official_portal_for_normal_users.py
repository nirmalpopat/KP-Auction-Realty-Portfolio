"""
Hide Official Bank Portal / Provider Portal / Gazette links for Normal Users.
Only Admin (isAdminUser() === true) can see Official Bank Portal links.
"""

path = r"e:\Projects\Bank Auction\repo\frontend\public\index.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

replacements = [
    # 1. Static HTML defaults: make official portal links hidden by default for normal users
    (
        '<a id="pdpTopPortalLink" href="#" target="_blank" class="hidden sm:flex px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold items-center gap-1.5 transition shadow-xs cursor-pointer">',
        '<a id="pdpTopPortalLink" href="#" target="_blank" class="hidden px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-700 text-white text-xs font-bold items-center gap-1.5 transition shadow-xs cursor-pointer">',
    ),
    (
        '<a id="pdpDeepOfficialBankBtn" href="#" target="_blank" class="px-3.5 py-2 bg-emerald-700 hover:bg-emerald-800 text-white rounded-xl text-xs font-bold flex items-center gap-1.5 transition shadow-xs">',
        '<a id="pdpDeepOfficialBankBtn" href="#" target="_blank" class="hidden px-3.5 py-2 bg-emerald-700 hover:bg-emerald-800 text-white rounded-xl text-xs font-bold items-center gap-1.5 transition shadow-xs">',
    ),
    (
        '<a id="pdpDeepProviderBtn" href="#" target="_blank" class="px-3.5 py-2 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-white rounded-xl text-xs font-semibold flex items-center gap-1.5 transition border border-slate-200 dark:border-white/10">',
        '<a id="pdpDeepProviderBtn" href="#" target="_blank" class="hidden px-3.5 py-2 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-white rounded-xl text-xs font-semibold items-center gap-1.5 transition border border-slate-200 dark:border-white/10">',
    ),
    (
        '<a id="pdpOriginalNoticeBtn" href="#" target="_blank" class="py-3 px-4 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-slate-200 font-bold rounded-xl text-xs flex items-center gap-1.5 transition cursor-pointer border border-slate-200 dark:border-white/10">',
        '<a id="pdpOriginalNoticeBtn" href="#" target="_blank" class="hidden py-3 px-4 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-slate-200 font-bold rounded-xl text-xs items-center gap-1.5 transition cursor-pointer border border-slate-200 dark:border-white/10">',
    ),
    (
        '<a id="pdpSidebarBidBtn" href="#" target="_blank" class="w-full py-3 px-4 kp-navy-gold-btn font-bold rounded-xl text-xs flex items-center justify-center gap-2 transition cursor-pointer">',
        '<a id="pdpSidebarBidBtn" href="#" target="_blank" class="hidden w-full py-3 px-4 kp-navy-gold-btn font-bold rounded-xl text-xs items-center justify-center gap-2 transition cursor-pointer">',
    ),
    (
        '<a id="pdpMobileBidBtn" href="#" target="_blank" class="py-2.5 px-3.5 kp-navy-gold-btn font-bold rounded-xl text-xs flex items-center gap-1 transition whitespace-nowrap">',
        '<a id="pdpMobileBidBtn" href="#" target="_blank" class="hidden py-2.5 px-3.5 kp-navy-gold-btn font-bold rounded-xl text-xs items-center gap-1 transition whitespace-nowrap">',
    ),
    (
        '<a id="modalOfficialBankLink" href="#" target="_blank" class="px-3 py-1.5 bg-emerald-700 hover:bg-emerald-800 text-white rounded-lg text-[11px] font-bold flex items-center gap-1.5 transition shadow-sm">',
        '<a id="modalOfficialBankLink" href="#" target="_blank" class="hidden px-3 py-1.5 bg-emerald-700 hover:bg-emerald-800 text-white rounded-lg text-[11px] font-bold items-center gap-1.5 transition shadow-sm">',
    ),
    (
        '<a id="modalProviderSearchLink" href="#" target="_blank" class="px-3 py-1.5 bg-white dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-800 dark:text-white rounded-lg text-[11px] font-semibold flex items-center gap-1.5 transition border border-slate-200 dark:border-white/10">',
        '<a id="modalProviderSearchLink" href="#" target="_blank" class="hidden px-3 py-1.5 bg-white dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-800 dark:text-white rounded-lg text-[11px] font-semibold items-center gap-1.5 transition border border-slate-200 dark:border-white/10">',
    ),
    (
        '<a id="modalNoticeBtn" href="#" target="_blank" class="px-4 py-2.5 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-white rounded-xl text-xs font-semibold flex items-center gap-1.5 transition border border-slate-200">',
        '<a id="modalNoticeBtn" href="#" target="_blank" class="hidden px-4 py-2.5 bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 text-slate-800 dark:text-white rounded-xl text-xs font-semibold items-center gap-1.5 transition border border-slate-200">',
    ),
    # 2. JS in openPropertyDetail (topPortal & mBid)
    (
        "if (topPortal) topPortal.href = p.officialBankUrl || p.detailUrl || '#';",
        """if (topPortal) {
        if (isAdminUser()) {
          topPortal.href = p.officialBankUrl || p.detailUrl || '#';
          topPortal.classList.remove('hidden');
          topPortal.classList.add('sm:flex');
        } else {
          topPortal.removeAttribute('href');
          topPortal.classList.add('hidden');
          topPortal.classList.remove('sm:flex', 'flex');
        }
      }""",
    ),
    (
        "if (mBid) mBid.href = p.officialBankUrl || p.detailUrl || '#';",
        """if (mBid) {
        if (isAdminUser()) {
          mBid.href = p.officialBankUrl || p.detailUrl || '#';
          mBid.classList.remove('hidden');
          mBid.classList.add('flex');
        } else {
          mBid.removeAttribute('href');
          mBid.classList.add('hidden');
          mBid.classList.remove('flex');
        }
      }""",
    ),
    # 3. JS in populatePdpNoticeDocuments (gazetteBtn)
    (
        "if (gazetteBtn) gazetteBtn.href = p.detailUrl || '#';",
        """if (gazetteBtn) {
        if (isAdminUser()) {
          gazetteBtn.href = p.detailUrl || '#';
          gazetteBtn.classList.remove('hidden');
          gazetteBtn.classList.add('flex');
        } else {
          gazetteBtn.removeAttribute('href');
          gazetteBtn.classList.add('hidden');
          gazetteBtn.classList.remove('flex');
        }
      }""",
    ),
    # 4. JS in populatePdpDeepDossier (pdpDeepOfficialBankBtn & pdpDeepProviderBtn)
    (
        """      if (bankBtn) bankBtn.href = p.officialBankUrl || 'https://ibapi.in';
      if (bankLbl) bankLbl.textContent = p.officialBankPortalLabel || 'Visit Official Bank Portal';
      if (provBtn) provBtn.href = p.serviceProviderSearchUrl || 'https://baanknet.com/auction-list';
      if (provLbl) provLbl.textContent = `View on ${(p.serviceProvider || 'Mandated Portal').split('/')[0].trim()}`;""",
        """      if (isAdminUser()) {
        if (bankBtn) {
          bankBtn.href = p.officialBankUrl || 'https://ibapi.in';
          bankBtn.classList.remove('hidden');
          bankBtn.classList.add('flex');
        }
        if (bankLbl) bankLbl.textContent = p.officialBankPortalLabel || 'Visit Official Bank Portal';
        if (provBtn) {
          provBtn.href = p.serviceProviderSearchUrl || 'https://baanknet.com/auction-list';
          provBtn.classList.remove('hidden');
          provBtn.classList.add('flex');
        }
        if (provLbl) provLbl.textContent = `View on ${(p.serviceProvider || 'Mandated Portal').split('/')[0].trim()}`;
      } else {
        if (bankBtn) {
          bankBtn.removeAttribute('href');
          bankBtn.classList.add('hidden');
          bankBtn.classList.remove('flex');
        }
        if (provBtn) {
          provBtn.removeAttribute('href');
          provBtn.classList.add('hidden');
          provBtn.classList.remove('flex');
        }
      }""",
    ),
    # 5. JS in populatePdpSidebar (pdpSidebarBidBtn - Place Bid on Official Bank Portal)
    (
        "if (sBid) sBid.href = p.officialBankUrl || p.detailUrl || '#';",
        """if (sBid) {
        if (isAdminUser()) {
          sBid.href = p.officialBankUrl || p.detailUrl || '#';
          sBid.classList.remove('hidden');
          sBid.classList.add('flex');
        } else {
          sBid.removeAttribute('href');
          sBid.classList.add('hidden');
          sBid.classList.remove('flex');
        }
      }""",
    ),
    # 6. JS in renderCards (Official Bank Portal link on card)
    (
        """                  <a href="${p.officialBankUrl || '#'}" target="_blank" onclick="event.stopPropagation()" class="text-emerald-700 dark:text-emerald-400 hover:underline flex items-center gap-1 font-bold truncate max-w-[56%]" title="Visit Official Bank Recovery Portal">
                    <i data-lucide="landmark" class="w-3 h-3 flex-shrink-0"></i>
                    <span class="truncate">${p.officialBankPortalLabel || 'Official Bank Desk'}</span>
                  </a>""",
        """                  ${isAdminUser() ? `
                    <a href="${p.officialBankUrl || '#'}" target="_blank" onclick="event.stopPropagation()" class="text-emerald-700 dark:text-emerald-400 hover:underline flex items-center gap-1 font-bold truncate max-w-[56%]" title="Visit Official Bank Recovery Portal">
                      <i data-lucide="landmark" class="w-3 h-3 flex-shrink-0"></i>
                      <span class="truncate">${p.officialBankPortalLabel || 'Official Bank Desk'}</span>
                    </a>
                  ` : `
                    <span class="text-emerald-700 dark:text-emerald-400 flex items-center gap-1 font-bold truncate max-w-[56%]" title="Verified KP Auction Desk">
                      <i data-lucide="shield-check" class="w-3 h-3 flex-shrink-0"></i>
                      <span class="truncate">${COMPANY_CONTACT_NAME} (${COMPANY_PHONE_DISPLAY})</span>
                    </span>
                  `}""",
    ),
    # 7. JS in openDetailModal (modalOfficialBankLink, modalProviderSearchLink, modalNoticeBtn, modalImageSourceInfo)
    (
        """      if (sourceInfoEl) {
        sourceInfoEl.textContent = `Portal: ${prov.sourcePortal || 'eAuctionsIndia + Baanknet API'} | Source: ${prov.originalSourceUrl || p.detailUrl || ''}`;
      }""",
        """      if (sourceInfoEl) {
        sourceInfoEl.textContent = isAdminUser()
          ? `Portal: ${prov.sourcePortal || 'eAuctionsIndia + Baanknet API'} | Source: ${prov.originalSourceUrl || p.detailUrl || ''}`
          : `Verified by ${COMPANY_CONTACT_NAME} (${COMPANY_PHONE_DISPLAY})`;
      }""",
    ),
    (
        """      if (bankLinkEl) bankLinkEl.href = p.officialBankUrl || 'https://ibapi.in';
      if (bankLinkTextEl) bankLinkTextEl.textContent = p.officialBankPortalLabel || 'Open Bank Portal';
      if (provSearchEl) provSearchEl.href = p.serviceProviderSearchUrl || 'https://baanknet.com/auction-list';""",
        """      if (isAdminUser()) {
        if (bankLinkEl) {
          bankLinkEl.href = p.officialBankUrl || 'https://ibapi.in';
          bankLinkEl.classList.remove('hidden');
          bankLinkEl.classList.add('flex');
        }
        if (bankLinkTextEl) bankLinkTextEl.textContent = p.officialBankPortalLabel || 'Open Bank Portal';
        if (provSearchEl) {
          provSearchEl.href = p.serviceProviderSearchUrl || 'https://baanknet.com/auction-list';
          provSearchEl.classList.remove('hidden');
          provSearchEl.classList.add('flex');
        }
      } else {
        if (bankLinkEl) {
          bankLinkEl.removeAttribute('href');
          bankLinkEl.classList.add('hidden');
          bankLinkEl.classList.remove('flex');
        }
        if (provSearchEl) {
          provSearchEl.removeAttribute('href');
          provSearchEl.classList.add('hidden');
          provSearchEl.classList.remove('flex');
        }
      }""",
    ),
    (
        """      document.getElementById('modalNoticeBtn').href = p.detailUrl;""",
        """      const modalNoticeBtnEl = document.getElementById('modalNoticeBtn');
      if (modalNoticeBtnEl) {
        if (isAdminUser()) {
          modalNoticeBtnEl.href = p.detailUrl || '#';
          modalNoticeBtnEl.classList.remove('hidden');
          modalNoticeBtnEl.classList.add('flex');
        } else {
          modalNoticeBtnEl.removeAttribute('href');
          modalNoticeBtnEl.classList.add('hidden');
          modalNoticeBtnEl.classList.remove('flex');
        }
      }""",
    ),
]

for idx, (old, new) in enumerate(replacements, 1):
    old_crlf = old.replace("\n", "\r\n")
    new_crlf = new.replace("\n", "\r\n")
    if old_crlf in text:
        text = text.replace(old_crlf, new_crlf, 1)
        print(f"Replaced #{idx} (CRLF)")
    elif old in text:
        text = text.replace(old, new, 1)
        print(f"Replaced #{idx} (LF)")
    else:
        raise RuntimeError(f"Failed to find pattern #{idx}: {old[:80]}")

with open(path, "w", encoding="utf-8") as f:
    f.write(text)
print("All 18 official portal visibility replacements completed!")
