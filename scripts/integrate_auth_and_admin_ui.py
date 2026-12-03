import os
from pathlib import Path

INDEX_PATH = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")


def main():
    content = INDEX_PATH.read_text(encoding="utf-8")

    # 1. Inject Navbar Controls (My Properties, Admin Console, Login/Sign Up, User Profile Chip)
    target_nav = """          <!-- Shortlist / Saved Button -->
          <button onclick="filterBySaved()" id="navSavedBtn" class="px-2 sm:px-2.5 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="View Saved / Shortlisted Properties">
            <i data-lucide="bookmark" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span class="hidden 2xl:inline">Shortlist</span>
            <span id="navSavedCount" class="px-1.5 py-0.5 rounded-full bg-[#C59235] text-white text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>"""

    replacement_nav = """          <!-- Shortlist / My Properties Button -->
          <button onclick="filterBySaved()" id="navSavedBtn" class="px-2 sm:px-2.5 py-1.5 sm:py-2 rounded-xl border border-slate-200 dark:border-white/10 hover:border-[#C59235] bg-white hover:bg-slate-50 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 text-xs font-semibold transition items-center gap-1.5 cursor-pointer flex shadow-xs" title="View My Properties / Shortlisted Assets">
            <i data-lucide="bookmark" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span id="navSavedBtnLabel" class="hidden xl:inline">My Properties</span>
            <span id="navSavedCount" class="px-1.5 py-0.5 rounded-full bg-[#C59235] text-white text-[9px] sm:text-[10px] font-mono font-bold leading-none">0</span>
          </button>

          <!-- Admin Portal Button (Visible when logged in as Admin) -->
          <button onclick="openAdminDashboardModal()" id="navAdminPortalBtn" class="hidden px-2.5 py-1.5 sm:py-2 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] border border-[#0A1628]/20 text-xs font-black transition items-center gap-1.5 cursor-pointer shadow-sm whitespace-nowrap" title="Open Admin User & Property Management Console">
            <i data-lucide="shield" class="w-3.5 h-3.5 text-[#0A1628]"></i>
            <span class="hidden lg:inline">Admin Console</span>
          </button>

          <!-- Login / Sign Up Button (Visible when logged out) -->
          <button onclick="openAuthModal('login')" id="navAuthLoginBtn" class="px-2.5 sm:px-3 py-1.5 sm:py-2 rounded-xl border border-[#C59235]/80 hover:border-[#D4AF37] bg-[#FAF8F5] hover:bg-white dark:bg-slate-800 text-[#0A1628] dark:text-[#F5EBD6] text-xs font-bold transition flex items-center gap-1.5 cursor-pointer shadow-xs whitespace-nowrap" title="Investor Login / Sign Up or Admin Login">
            <i data-lucide="user-check" class="w-3.5 h-3.5 text-[#8A6017] dark:text-[#D4AF37]"></i>
            <span>Login / Sign Up</span>
          </button>

          <!-- Logged-In User Chip (Visible when logged in) -->
          <button onclick="openUserProfileModal()" id="navUserMenuBtn" class="hidden px-2.5 py-1.5 sm:py-2 rounded-xl border border-[#C59235] bg-[#0A1628] text-[#F5EBD6] text-xs font-bold transition items-center gap-1.5 cursor-pointer shadow-sm whitespace-nowrap" title="View My Account & Properties">
            <span id="navUserInitials" class="w-5 h-5 rounded-full bg-[#C59235] text-[#0A1628] text-[10px] font-black flex items-center justify-center">U</span>
            <span id="navUserNameLabel" class="max-w-[100px] truncate hidden sm:inline">Investor</span>
          </button>"""

    # Normalize line endings for matching
    content_lf = content.replace("\r\n", "\n")
    assert target_nav in content_lf, "target_nav not found in index.html"
    content_lf = content_lf.replace(target_nav, replacement_nav, 1)

    # 2. Inject #userPortfolioBanner right above #cardsContainer
    target_cards = '<div id="cardsContainer" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">'
    replacement_cards = """<!-- PER-USER PERSONAL PORTFOLIO BANNER (Visible when viewing 'My Properties' or logged in) -->
    <div id="userPortfolioBanner" class="hidden rounded-2xl bg-gradient-to-r from-[#0A1628] via-[#132847] to-[#0A1628] border border-[#C59235]/70 p-4 sm:p-5 text-white shadow-lg">
      <!-- Populated dynamically via updateUserPortfolioBanner() -->
    </div>

    <div id="cardsContainer" class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">"""
    assert target_cards in content_lf, "target_cards not found in index.html"
    content_lf = content_lf.replace(target_cards, replacement_cards, 1)

    # 3. Call updateUserPortfolioBanner() inside applyFiltersAndSort()
    target_sort_end = "      renderActiveFilterPills();"
    replacement_sort_end = """      renderActiveFilterPills();
      if (typeof updateUserPortfolioBanner === 'function') {
        updateUserPortfolioBanner();
      }"""
    assert target_sort_end in content_lf, "target_sort_end not found in index.html"
    content_lf = content_lf.replace(target_sort_end, replacement_sort_end, 1)

    # 4. Upgrade getSavedPropertyIds() and toggleBookmark() to isolate per logged-in user and sync with Django DB
    target_shortlist_js = """    function getSavedPropertyIds() {
      try {
        const raw = localStorage.getItem(SAVED_STORAGE_KEY);
        return raw ? JSON.parse(raw) : [];
      } catch (e) {
        return [];
      }
    }

    function isPropertySaved(auctionId) {
      return getSavedPropertyIds().includes(String(auctionId));
    }

    function toggleBookmark(auctionId, event) {
      if (event) event.stopPropagation();
      let ids = getSavedPropertyIds();
      const sId = String(auctionId);
      const isSaved = ids.includes(sId);
      if (isSaved) {
        ids = ids.filter(id => id !== sId);
        showToast('Property removed from Shortlist', 'info');
      } else {
        ids.push(sId);
        showToast('Property saved to Shortlist ❤️', 'success');
      }
      try {
        localStorage.setItem(SAVED_STORAGE_KEY, JSON.stringify(ids));
      } catch (e) {}"""

    replacement_shortlist_js = """    function getSavedPropertyIds() {
      if (window.currentAuthUser && Array.isArray(window.currentAuthUser.myPropertyIds)) {
        return window.currentAuthUser.myPropertyIds.map(String);
      }
      try {
        const raw = localStorage.getItem(SAVED_STORAGE_KEY);
        return raw ? JSON.parse(raw).map(String) : [];
      } catch (e) {
        return [];
      }
    }

    function isPropertySaved(auctionId) {
      return getSavedPropertyIds().includes(String(auctionId));
    }

    async function toggleBookmark(auctionId, event) {
      if (event) event.stopPropagation();
      let ids = getSavedPropertyIds();
      const sId = String(auctionId);
      const isSaved = ids.includes(sId);

      if (window.currentAuthUser) {
        // Optimistic update for logged-in user's personal portfolio
        if (isSaved) {
          window.currentAuthUser.myPropertyIds = ids.filter(id => id !== sId);
          showToast('Removed from your personal portfolio', 'info');
        } else {
          window.currentAuthUser.myPropertyIds = [...ids, sId];
          showToast(`Saved to ${window.currentAuthUser.firstName || 'your'}'s My Properties ❤️`, 'success');
        }
        try {
          localStorage.setItem('kp_auth_user', JSON.stringify(window.currentAuthUser));
        } catch (e) {}

        // Persist to Django SQLite database for this user
        try {
          const res = await window.BankAuctionAPI.toggleUserProperty(sId, 'toggle', 'SHORTLISTED');
          if (res && res.user) {
            window.currentAuthUser = res.user;
            localStorage.setItem('kp_auth_user', JSON.stringify(res.user));
          }
        } catch (err) {
          console.error('Failed to sync property with user account:', err);
        }
      } else {
        if (isSaved) {
          ids = ids.filter(id => id !== sId);
          showToast('Property removed from Shortlist', 'info');
        } else {
          ids.push(sId);
          showToast('Property saved! Login to sync with your account ❤️', 'success');
        }
        try {
          localStorage.setItem(SAVED_STORAGE_KEY, JSON.stringify(ids));
        } catch (e) {}
      }"""

    assert target_shortlist_js in content_lf, "target_shortlist_js not found in index.html"
    content_lf = content_lf.replace(target_shortlist_js, replacement_shortlist_js, 1)

    # 5. Inject Modals HTML and Auth/Admin JS Engine before Toast Container at the bottom of index.html
    target_footer = """  <!-- SYSTEM TOAST NOTIFICATIONS -->
  <div id="toastContainer" class="fixed top-5 left-1/2 -translate-x-1/2 z-50 flex flex-col items-center gap-2 pointer-events-none"></div>

</body>
</html>"""

    auth_and_admin_modals_html_and_js = """  <!-- ======================================================================= -->
  <!-- 1. AUTHENTICATION MODAL (USER LOGIN, USER SIGN UP & ADMIN LOGIN)        -->
  <!-- ======================================================================= -->
  <div id="authModal" class="hidden fixed inset-0 z-50 bg-[#0A1628]/80 backdrop-blur-md flex items-center justify-center p-3 sm:p-4 overflow-y-auto">
    <div class="w-full max-w-md rounded-2xl bg-white dark:bg-[#0A1628] border-2 border-[#C59235] shadow-2xl overflow-hidden animate-fadeIn my-auto">
      
      <!-- Modal Header -->
      <div class="bg-gradient-to-r from-[#0A1628] via-[#132847] to-[#0A1628] px-5 py-4 border-b border-[#C59235]/50 flex items-center justify-between">
        <div class="flex items-center gap-2.5">
          <div class="w-9 h-9 rounded-xl bg-[#C59235]/20 border border-[#D4AF37] flex items-center justify-center text-[#D4AF37]">
            <i data-lucide="shield-check" class="w-5 h-5"></i>
          </div>
          <div>
            <h3 class="text-sm sm:text-base font-black text-white tracking-tight">KP Auction Realty Portal</h3>
            <p class="text-[10px] text-[#D4AF37] font-semibold uppercase tracking-wider">Investor Portfolio &amp; Admin Access</p>
          </div>
        </div>
        <button onclick="closeAuthModal()" class="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 transition cursor-pointer">
          <i data-lucide="x" class="w-4 h-4"></i>
        </button>
      </div>

      <!-- Mode Switcher Tabs: User Login | Sign Up | Admin Login -->
      <div class="grid grid-cols-3 bg-[#FAF8F5] dark:bg-slate-900 p-1.5 gap-1 border-b border-slate-200 dark:border-white/10">
        <button type="button" id="authTabBtn_login" onclick="switchAuthTab('login')" class="py-2 px-2 rounded-xl text-xs font-bold transition cursor-pointer flex items-center justify-center gap-1.5 bg-[#0A1628] text-[#F5EBD6] shadow-xs">
          <i data-lucide="smartphone" class="w-3.5 h-3.5 text-[#D4AF37]"></i>
          <span>User Login</span>
        </button>
        <button type="button" id="authTabBtn_signup" onclick="switchAuthTab('signup')" class="py-2 px-2 rounded-xl text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-[#0A1628] transition cursor-pointer flex items-center justify-center gap-1.5">
          <i data-lucide="user-plus" class="w-3.5 h-3.5 text-[#8A6017]"></i>
          <span>Sign Up</span>
        </button>
        <button type="button" id="authTabBtn_admin" onclick="switchAuthTab('admin')" class="py-2 px-2 rounded-xl text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-[#0A1628] transition cursor-pointer flex items-center justify-center gap-1.5">
          <i data-lucide="shield" class="w-3.5 h-3.5 text-[#8A6017]"></i>
          <span>Admin Login</span>
        </button>
      </div>

      <!-- Modal Body -->
      <div class="p-5 space-y-4">

        <!-- Alert / Error Banner -->
        <div id="authModalAlert" class="hidden p-3 rounded-xl text-xs font-semibold border"></div>

        <!-- TAB 1: USER LOGIN FORM -->
        <form id="authForm_login" onsubmit="handleUserLoginSubmit(event)" class="space-y-3.5">
          <div>
            <label class="block text-[11px] font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1">
              Mobile Number <span class="text-rose-500">*</span>
            </label>
            <div class="relative flex items-center">
              <span class="px-3 py-2.5 bg-slate-100 dark:bg-slate-800 border border-r-0 border-slate-300 dark:border-white/15 rounded-l-xl text-xs font-mono font-bold text-slate-600 dark:text-slate-300">+91</span>
              <input
                type="tel"
                id="authLoginMobile"
                maxlength="10"
                required
                placeholder="Enter 10-digit mobile number"
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] focus:bg-white rounded-r-xl px-3 py-2.5 text-xs font-mono font-bold text-[#0A1628] dark:text-white outline-none"
              />
            </div>
          </div>

          <!-- OTP Field (Bypassed per specification) -->
          <div class="p-3 rounded-xl bg-amber-50/80 dark:bg-slate-900 border border-[#C59235]/40 space-y-2">
            <div class="flex items-center justify-between">
              <label class="text-[11px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37] flex items-center gap-1">
                <i data-lucide="key-round" class="w-3.5 h-3.5"></i>
                <span>Mobile OTP Verification</span>
              </label>
              <span class="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[9px] font-mono font-bold">OTP Bypassed (Dev Mode)</span>
            </div>
            <input
              type="text"
              id="authLoginOtp"
              maxlength="6"
              placeholder="OTP optional (verification disabled for now)"
              class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-3 py-2 text-xs font-mono text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]"
            />
            <p class="text-[10px] text-slate-600 dark:text-slate-400">
              No verification code is required right now. Enter your registered mobile number and click <strong>Verify &amp; Login</strong>.
            </p>
          </div>

          <button type="submit" id="authLoginSubmitBtn" class="w-full py-2.5 px-4 rounded-xl kp-navy-gold-btn font-bold text-xs flex items-center justify-center gap-2 cursor-pointer shadow-md">
            <i data-lucide="log-in" class="w-4 h-4 text-[#D4AF37]"></i>
            <span>Verify &amp; Login to My Properties</span>
          </button>

          <div class="text-center pt-1">
            <button type="button" onclick="switchAuthTab('signup')" class="text-xs font-bold text-[#8A6017] dark:text-[#D4AF37] hover:underline cursor-pointer">
              New user? Click here to Sign Up with Mobile &amp; Details →
            </button>
          </div>
        </form>

        <!-- TAB 2: USER SIGN UP FORM -->
        <form id="authForm_signup" onsubmit="handleUserSignupSubmit(event)" class="hidden space-y-3">
          <div>
            <label class="block text-[11px] font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1">
              Mobile Number <span class="text-rose-500">*</span>
            </label>
            <div class="relative flex items-center">
              <span class="px-3 py-2 bg-slate-100 dark:bg-slate-800 border border-r-0 border-slate-300 dark:border-white/15 rounded-l-xl text-xs font-mono font-bold text-slate-600 dark:text-slate-300">+91</span>
              <input
                type="tel"
                id="authSignupMobile"
                maxlength="10"
                required
                placeholder="10-digit mobile number"
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] focus:bg-white rounded-r-xl px-3 py-2 text-xs font-mono font-bold text-[#0A1628] dark:text-white outline-none"
              />
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div>
              <label class="block text-[11px] font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1">
                First Name <span class="text-rose-500">*</span>
              </label>
              <input
                type="text"
                id="authSignupFirstName"
                required
                placeholder="e.g. Rajesh"
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] focus:bg-white rounded-xl px-3 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none"
              />
            </div>
            <div>
              <label class="block text-[11px] font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1">
                Last Name <span class="text-rose-500">*</span>
              </label>
              <input
                type="text"
                id="authSignupLastName"
                required
                placeholder="e.g. Patel"
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] focus:bg-white rounded-xl px-3 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none"
              />
            </div>
          </div>

          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div>
              <label class="block text-[11px] font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1">
                Email Address <span class="text-rose-500">*</span>
              </label>
              <input
                type="email"
                id="authSignupEmail"
                required
                placeholder="name@example.com"
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] focus:bg-white rounded-xl px-3 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none"
              />
            </div>
            <div>
              <label class="block text-[11px] font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1">
                Date of Birth (DOB)
              </label>
              <input
                type="date"
                id="authSignupDob"
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] focus:bg-white rounded-xl px-3 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none"
              />
            </div>
          </div>

          <!-- OTP Field (Bypassed per specification) -->
          <div class="p-2.5 rounded-xl bg-amber-50/80 dark:bg-slate-900 border border-[#C59235]/40 space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37]">Mobile OTP Verification</span>
              <span class="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[9px] font-mono font-bold">Bypassed for Now</span>
            </div>
            <input
              type="text"
              id="authSignupOtp"
              maxlength="6"
              placeholder="OTP optional (no verification code needed right now)"
              class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-2.5 py-1.5 text-xs font-mono text-[#0A1628] dark:text-white outline-none"
            />
          </div>

          <button type="submit" id="authSignupSubmitBtn" class="w-full py-2.5 px-4 rounded-xl kp-navy-gold-btn font-bold text-xs flex items-center justify-center gap-2 cursor-pointer shadow-md">
            <i data-lucide="user-plus" class="w-4 h-4 text-[#D4AF37]"></i>
            <span>Create Investor Account &amp; Login</span>
          </button>
        </form>

        <!-- TAB 3: ADMIN LOGIN FORM -->
        <form id="authForm_admin" onsubmit="handleAdminLoginSubmit(event)" class="hidden space-y-3.5">
          <div class="p-3 rounded-xl bg-[#0A1628] text-white border border-[#C59235]/60 space-y-1">
            <div class="flex items-center justify-between">
              <span class="text-xs font-black text-[#D4AF37] flex items-center gap-1.5">
                <i data-lucide="shield" class="w-4 h-4"></i>
                <span>Administrator Access</span>
              </span>
              <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-white/10 text-[#F5EBD6]">Default: 9999999999</span>
            </div>
            <p class="text-[11px] text-slate-300">
              Admin can view all registered users, their Mobile, Email, First/Last Name, DOB, and inspect or assign properties per user.
            </p>
          </div>

          <div>
            <label class="block text-[11px] font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1">
              Admin Mobile Number <span class="text-rose-500">*</span>
            </label>
            <div class="relative flex items-center">
              <span class="px-3 py-2.5 bg-slate-100 dark:bg-slate-800 border border-r-0 border-slate-300 dark:border-white/15 rounded-l-xl text-xs font-mono font-bold text-slate-600 dark:text-slate-300">+91</span>
              <input
                type="tel"
                id="authAdminMobile"
                maxlength="10"
                value="9999999999"
                required
                placeholder="9999999999"
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] focus:bg-white rounded-r-xl px-3 py-2.5 text-xs font-mono font-bold text-[#0A1628] dark:text-white outline-none"
              />
            </div>
          </div>

          <div class="p-2.5 rounded-xl bg-amber-50/80 dark:bg-slate-900 border border-[#C59235]/40 space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-[10px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37]">Admin OTP Verification</span>
              <span class="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[9px] font-mono font-bold">Bypassed for Now</span>
            </div>
            <input
              type="text"
              id="authAdminOtp"
              maxlength="6"
              placeholder="OTP optional (click Login to enter Admin Console)"
              class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-2.5 py-1.5 text-xs font-mono text-[#0A1628] dark:text-white outline-none"
            />
          </div>

          <button type="submit" id="authAdminSubmitBtn" class="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] font-black text-xs flex items-center justify-center gap-2 cursor-pointer shadow-md hover:brightness-105 transition">
            <i data-lucide="shield-check" class="w-4 h-4"></i>
            <span>Login as Admin &amp; Open User Console</span>
          </button>
        </form>

      </div>
    </div>
  </div>

  <!-- ======================================================================= -->
  <!-- 2. USER PROFILE & MY PROPERTIES MODAL                                   -->
  <!-- ======================================================================= -->
  <div id="userProfileModal" class="hidden fixed inset-0 z-50 bg-[#0A1628]/80 backdrop-blur-md flex items-center justify-center p-3 sm:p-4 overflow-y-auto">
    <div class="w-full max-w-2xl rounded-2xl bg-white dark:bg-[#0A1628] border-2 border-[#C59235] shadow-2xl overflow-hidden animate-fadeIn my-auto max-h-[90vh] flex flex-col">
      
      <!-- Header -->
      <div class="bg-gradient-to-r from-[#0A1628] via-[#132847] to-[#0A1628] px-5 py-4 border-b border-[#C59235]/50 flex items-center justify-between flex-shrink-0">
        <div class="flex items-center gap-3">
          <div id="profileModalAvatar" class="w-10 h-10 rounded-xl bg-[#C59235] text-[#0A1628] font-black text-base flex items-center justify-center shadow-sm">
            U
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h3 id="profileModalFullName" class="text-sm sm:text-base font-black text-white">Investor Profile</h3>
              <span id="profileModalRoleBadge" class="px-2 py-0.5 rounded-full bg-[#C59235]/20 border border-[#D4AF37] text-[#F5EBD6] text-[10px] font-mono font-bold">USER</span>
            </div>
            <p id="profileModalMobileSub" class="text-xs font-mono text-[#D4AF37]">+91 ----------</p>
          </div>
        </div>
        <button onclick="closeUserProfileModal()" class="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 transition cursor-pointer">
          <i data-lucide="x" class="w-4 h-4"></i>
        </button>
      </div>

      <!-- Scrollable Body -->
      <div class="p-5 overflow-y-auto space-y-5 flex-1">
        
        <!-- Personal Details Edit Form -->
        <form onsubmit="handleProfileUpdateSubmit(event)" class="p-4 rounded-xl bg-[#FAF8F5] dark:bg-slate-900 border border-[#E2DACB] dark:border-white/10 space-y-3">
          <div class="flex items-center justify-between">
            <span class="text-xs font-black uppercase tracking-wider text-[#0A1628] dark:text-[#F5EBD6] flex items-center gap-1.5">
              <i data-lucide="user" class="w-3.5 h-3.5 text-[#8A6017]"></i>
              <span>My Personal Details</span>
            </span>
            <button type="submit" class="px-3 py-1 rounded-lg kp-navy-gold-btn text-[11px] font-bold cursor-pointer">
              Save Changes
            </button>
          </div>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-[10px] font-bold uppercase text-slate-500 mb-1">First Name</label>
              <input type="text" id="profileEditFirstName" required class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-2.5 py-1.5 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]" />
            </div>
            <div>
              <label class="block text-[10px] font-bold uppercase text-slate-500 mb-1">Last Name</label>
              <input type="text" id="profileEditLastName" class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-2.5 py-1.5 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]" />
            </div>
            <div>
              <label class="block text-[10px] font-bold uppercase text-slate-500 mb-1">Email Address</label>
              <input type="email" id="profileEditEmail" class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-2.5 py-1.5 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]" />
            </div>
            <div>
              <label class="block text-[10px] font-bold uppercase text-slate-500 mb-1">Date of Birth (DOB)</label>
              <input type="date" id="profileEditDob" class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-2.5 py-1.5 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]" />
            </div>
          </div>
        </form>

        <!-- User's Own Properties Section -->
        <div class="space-y-2.5">
          <div class="flex items-center justify-between">
            <h4 class="text-xs font-black uppercase tracking-wider text-[#0A1628] dark:text-white flex items-center gap-1.5">
              <i data-lucide="building-2" class="w-4 h-4 text-[#C59235]"></i>
              <span>My Properties (<span id="profileModalPropCount">0</span>)</span>
            </h4>
            <button onclick="closeUserProfileModal(); filterBySaved();" class="text-[11px] font-bold text-[#8A6017] dark:text-[#D4AF37] hover:underline cursor-pointer">
              Filter Main Catalog to My Properties →
            </button>
          </div>
          <div id="profileModalPropertiesList" class="space-y-2 max-h-64 overflow-y-auto pr-1">
            <!-- Populated dynamically -->
          </div>
        </div>

      </div>

      <!-- Footer -->
      <div class="px-5 py-3 bg-[#FAF8F5] dark:bg-slate-900 border-t border-slate-200 dark:border-white/10 flex items-center justify-between flex-shrink-0">
        <button onclick="handleLogout()" class="px-3.5 py-1.5 rounded-xl bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200 text-xs font-bold flex items-center gap-1.5 transition cursor-pointer">
          <i data-lucide="log-out" class="w-3.5 h-3.5"></i>
          <span>Logout</span>
        </button>
        <div class="flex items-center gap-2">
          <button id="profileOpenAdminBtn" onclick="closeUserProfileModal(); openAdminDashboardModal();" class="hidden px-3.5 py-1.5 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] text-xs font-black cursor-pointer">
            Open Admin Console
          </button>
          <button onclick="closeUserProfileModal()" class="px-4 py-1.5 rounded-xl bg-slate-200 dark:bg-slate-800 text-slate-700 dark:text-slate-200 text-xs font-bold cursor-pointer">
            Close
          </button>
        </div>
      </div>

    </div>
  </div>

  <!-- ======================================================================= -->
  <!-- 3. ADMIN DASHBOARD MODAL (VIEW ALL USERS, DETAILS & USER PROPERTIES)    -->
  <!-- ======================================================================= -->
  <div id="adminDashboardModal" class="hidden fixed inset-0 z-50 bg-[#0A1628]/85 backdrop-blur-md flex items-center justify-center p-2 sm:p-4 overflow-y-auto">
    <div class="w-full max-w-6xl rounded-2xl bg-white dark:bg-[#0A1628] border-2 border-[#C59235] shadow-2xl overflow-hidden animate-fadeIn my-auto max-h-[92vh] flex flex-col">
      
      <!-- Admin Header -->
      <div class="bg-gradient-to-r from-[#0A1628] via-[#132847] to-[#0A1628] px-5 py-4 border-b border-[#C59235]/60 flex flex-wrap items-center justify-between gap-3 flex-shrink-0">
        <div class="flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-gradient-to-br from-[#C59235] to-[#D4AF37] text-[#0A1628] flex items-center justify-center font-black shadow-md">
            <i data-lucide="shield" class="w-5 h-5"></i>
          </div>
          <div>
            <div class="flex items-center gap-2">
              <h3 class="text-base sm:text-lg font-black text-white tracking-tight">Admin User &amp; Property Management Console</h3>
              <span class="px-2.5 py-0.5 rounded-full bg-emerald-500/20 border border-emerald-400/50 text-emerald-300 text-[10px] font-mono font-bold">ADMINISTRATION</span>
            </div>
            <p class="text-[11px] text-slate-300">Inspect registered users (Mobile, Email, First/Last Name, DOB) and manage each user's property portfolio.</p>
          </div>
        </div>
        <div class="flex items-center gap-2">
          <button onclick="loadAdminUsersDashboard()" class="px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 text-[#F5EBD6] border border-[#C59235]/50 text-xs font-bold flex items-center gap-1.5 transition cursor-pointer">
            <i data-lucide="refresh-cw" class="w-3.5 h-3.5 text-[#D4AF37]"></i>
            <span>Refresh</span>
          </button>
          <button onclick="closeAdminDashboardModal()" class="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 transition cursor-pointer">
            <i data-lucide="x" class="w-5 h-5"></i>
          </button>
        </div>
      </div>

      <!-- Admin KPI Bar + Search -->
      <div class="p-4 bg-[#FAF8F5] dark:bg-slate-900 border-b border-slate-200 dark:border-white/10 space-y-3 flex-shrink-0">
        <div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
          <div class="p-3 rounded-xl bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 shadow-xs">
            <div class="text-[10px] font-bold uppercase tracking-wider text-slate-500">Total Registered Users</div>
            <div id="adminStatTotalUsers" class="text-lg font-black font-mono text-[#0A1628] dark:text-white mt-0.5">0</div>
          </div>
          <div class="p-3 rounded-xl bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 shadow-xs">
            <div class="text-[10px] font-bold uppercase tracking-wider text-slate-500">Investor Accounts</div>
            <div id="adminStatInvestors" class="text-lg font-black font-mono text-emerald-600 mt-0.5">0</div>
          </div>
          <div class="p-3 rounded-xl bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 shadow-xs">
            <div class="text-[10px] font-bold uppercase tracking-wider text-slate-500">Admin Accounts</div>
            <div id="adminStatAdmins" class="text-lg font-black font-mono text-[#8A6017] dark:text-[#D4AF37] mt-0.5">0</div>
          </div>
          <div class="p-3 rounded-xl bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 shadow-xs">
            <div class="text-[10px] font-bold uppercase tracking-wider text-slate-500">User-Linked Properties</div>
            <div id="adminStatLinkedProps" class="text-lg font-black font-mono text-[#0A1628] dark:text-white mt-0.5">0</div>
          </div>
        </div>

        <div class="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-2">
          <div class="relative flex-1">
            <i data-lucide="search" class="w-4 h-4 text-[#8A6017] absolute left-3 top-1/2 -translate-y-1/2"></i>
            <input
              type="text"
              id="adminUserSearchInput"
              oninput="renderAdminUsersList()"
              placeholder="Search users by Mobile Number, First Name, Last Name, or Email..."
              class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-xl pl-9 pr-4 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]"
            />
          </div>
          <button onclick="closeAdminDashboardModal(); openAuthModal('signup');" class="px-3.5 py-2 rounded-xl kp-navy-gold-btn text-xs font-bold flex items-center justify-center gap-1.5 cursor-pointer whitespace-nowrap">
            <i data-lucide="user-plus" class="w-3.5 h-3.5 text-[#D4AF37]"></i>
            <span>+ Register New User</span>
          </button>
        </div>
      </div>

      <!-- Users List & Property Assignment Container -->
      <div id="adminUsersTableContainer" class="p-4 overflow-y-auto space-y-3 flex-1">
        <!-- Populated dynamically via renderAdminUsersList() -->
      </div>

    </div>
  </div>

  <script>
    // =========================================================================
    // USER AUTHENTICATION, PER-USER PORTFOLIO & ADMIN CONSOLE ENGINE
    // =========================================================================
    window.currentAuthUser = null;
    window.currentAuthToken = '';
    window.adminAllUsersCache = [];

    function initAuthSession() {
      try {
        const savedToken = localStorage.getItem('kp_auth_token') || '';
        const savedUserRaw = localStorage.getItem('kp_auth_user');
        if (savedToken && savedUserRaw) {
          window.currentAuthToken = savedToken;
          window.currentAuthUser = JSON.parse(savedUserRaw);
          if (window.BankAuctionAPI) {
            window.BankAuctionAPI.setAuthToken(savedToken);
          }
          updateAuthNavbarUI();
          // Refresh user profile & properties from backend
          window.BankAuctionAPI.getMe().then(res => {
            if (res && res.success && res.user) {
              window.currentAuthUser = res.user;
              localStorage.setItem('kp_auth_user', JSON.stringify(res.user));
              updateAuthNavbarUI();
              updateSavedUI();
              if (typeof updateUserPortfolioBanner === 'function') updateUserPortfolioBanner();
              if (activeFilter === 'saved') applyFiltersAndSort(false);
            }
          }).catch(() => {
            // Token expired or invalid
          });
        } else {
          updateAuthNavbarUI();
        }
      } catch (e) {
        console.error('Auth session init error:', e);
      }
    }

    function setAuthenticatedSession(token, userObj) {
      window.currentAuthToken = token || '';
      window.currentAuthUser = userObj || null;
      try {
        if (token && userObj) {
          localStorage.setItem('kp_auth_token', token);
          localStorage.setItem('kp_auth_user', JSON.stringify(userObj));
        } else {
          localStorage.removeItem('kp_auth_token');
          localStorage.removeItem('kp_auth_user');
        }
      } catch (e) {}

      if (window.BankAuctionAPI) {
        window.BankAuctionAPI.setAuthToken(window.currentAuthToken);
      }
      updateAuthNavbarUI();
      updateSavedUI();
      if (typeof updateUserPortfolioBanner === 'function') updateUserPortfolioBanner();
      if (typeof renderCards === 'function' && Array.isArray(filteredProperties)) {
        renderCards(filteredProperties.slice(0, visibleCount), false);
      }
    }

    function updateAuthNavbarUI() {
      const loginBtn = document.getElementById('navAuthLoginBtn');
      const userBtn = document.getElementById('navUserMenuBtn');
      const adminBtn = document.getElementById('navAdminPortalBtn');
      const initialsEl = document.getElementById('navUserInitials');
      const nameEl = document.getElementById('navUserNameLabel');

      if (window.currentAuthUser) {
        if (loginBtn) loginBtn.classList.add('hidden');
        if (userBtn) {
          userBtn.classList.remove('hidden');
          userBtn.classList.add('flex');
        }
        const fn = (window.currentAuthUser.firstName || 'U').trim();
        const ln = (window.currentAuthUser.lastName || '').trim();
        const initials = ((fn[0] || 'U') + (ln[0] || '')).toUpperCase();
        if (initialsEl) initialsEl.textContent = initials;
        if (nameEl) nameEl.textContent = fn;

        if (window.currentAuthUser.isAdmin || window.currentAuthUser.role === 'ADMIN') {
          if (adminBtn) {
            adminBtn.classList.remove('hidden');
            adminBtn.classList.add('flex');
          }
        } else {
          if (adminBtn) {
            adminBtn.classList.add('hidden');
            adminBtn.classList.remove('flex');
          }
        }
      } else {
        if (loginBtn) loginBtn.classList.remove('hidden');
        if (userBtn) {
          userBtn.classList.add('hidden');
          userBtn.classList.remove('flex');
        }
        if (adminBtn) {
          adminBtn.classList.add('hidden');
          adminBtn.classList.remove('flex');
        }
      }
      if (window.lucide) window.lucide.createIcons();
    }

    function openAuthModal(tab = 'login', prefillMobile = '') {
      const modal = document.getElementById('authModal');
      if (!modal) return;
      modal.classList.remove('hidden');
      hideAuthAlert();
      switchAuthTab(tab);
      if (prefillMobile) {
        const sMob = document.getElementById('authSignupMobile');
        if (sMob) sMob.value = prefillMobile;
        const lMob = document.getElementById('authLoginMobile');
        if (lMob) lMob.value = prefillMobile;
      }
      if (window.lucide) window.lucide.createIcons({ root: modal });
    }

    function closeAuthModal() {
      const modal = document.getElementById('authModal');
      if (modal) modal.classList.add('hidden');
    }

    function showAuthAlert(msg, type = 'error') {
      const el = document.getElementById('authModalAlert');
      if (!el) return;
      el.classList.remove('hidden', 'bg-rose-50', 'text-rose-700', 'border-rose-200', 'bg-emerald-50', 'text-emerald-800', 'border-emerald-200', 'bg-amber-50', 'text-amber-800', 'border-amber-200');
      if (type === 'error') {
        el.classList.add('bg-rose-50', 'text-rose-700', 'border-rose-200');
      } else if (type === 'info') {
        el.classList.add('bg-amber-50', 'text-amber-800', 'border-amber-200');
      } else {
        el.classList.add('bg-emerald-50', 'text-emerald-800', 'border-emerald-200');
      }
      el.textContent = msg;
    }

    function hideAuthAlert() {
      const el = document.getElementById('authModalAlert');
      if (el) el.classList.add('hidden');
    }

    function switchAuthTab(tab) {
      hideAuthAlert();
      ['login', 'signup', 'admin'].forEach(t => {
        const form = document.getElementById(`authForm_${t}`);
        const btn = document.getElementById(`authTabBtn_${t}`);
        if (form) {
          if (t === tab) form.classList.remove('hidden');
          else form.classList.add('hidden');
        }
        if (btn) {
          if (t === tab) {
            btn.className = 'py-2 px-2 rounded-xl text-xs font-bold transition cursor-pointer flex items-center justify-center gap-1.5 bg-[#0A1628] text-[#F5EBD6] shadow-xs';
          } else {
            btn.className = 'py-2 px-2 rounded-xl text-xs font-semibold text-slate-600 dark:text-slate-300 hover:text-[#0A1628] transition cursor-pointer flex items-center justify-center gap-1.5';
          }
        }
      });
    }

    async function handleUserLoginSubmit(e) {
      if (e && e.preventDefault) e.preventDefault();
      hideAuthAlert();
      const mobile = (document.getElementById('authLoginMobile').value || '').trim();
      const otp = (document.getElementById('authLoginOtp').value || '').trim();

      try {
        const res = await window.BankAuctionAPI.login(mobile, otp);
        if (res && res.success) {
          setAuthenticatedSession(res.token, res.user);
          closeAuthModal();
          showToast(res.message || `Logged in as ${res.user.fullName}`, 'success');
        }
      } catch (err) {
        if (err.data && err.data.requiresSignup) {
          switchAuthTab('signup');
          const sMob = document.getElementById('authSignupMobile');
          if (sMob) sMob.value = err.data.mobile || mobile;
          showAuthAlert('Mobile number not registered yet. Please complete your Sign Up details below.', 'info');
        } else {
          showAuthAlert(err.message || 'Login failed. Please check your mobile number.', 'error');
        }
      }
    }

    async function handleUserSignupSubmit(e) {
      if (e && e.preventDefault) e.preventDefault();
      hideAuthAlert();
      const mobile = (document.getElementById('authSignupMobile').value || '').trim();
      const firstName = (document.getElementById('authSignupFirstName').value || '').trim();
      const lastName = (document.getElementById('authSignupLastName').value || '').trim();
      const email = (document.getElementById('authSignupEmail').value || '').trim();
      const dob = (document.getElementById('authSignupDob').value || '').trim();

      try {
        const res = await window.BankAuctionAPI.signup({
          mobile,
          firstName,
          lastName,
          email,
          dob
        });
        if (res && res.success) {
          setAuthenticatedSession(res.token, res.user);
          closeAuthModal();
          showToast(`Welcome ${res.user.fullName}! Account created & logged in.`, 'success');
        }
      } catch (err) {
        showAuthAlert(err.message || 'Sign Up failed. Please check your inputs.', 'error');
      }
    }

    async function handleAdminLoginSubmit(e) {
      if (e && e.preventDefault) e.preventDefault();
      hideAuthAlert();
      const mobile = (document.getElementById('authAdminMobile').value || '9999999999').trim();
      const otp = (document.getElementById('authAdminOtp').value || '').trim();

      try {
        const res = await window.BankAuctionAPI.adminLogin(mobile, otp);
        if (res && res.success) {
          setAuthenticatedSession(res.token, res.user);
          closeAuthModal();
          showToast('Admin Console authenticated!', 'success');
          openAdminDashboardModal();
        }
      } catch (err) {
        showAuthAlert(err.message || 'Admin login failed.', 'error');
      }
    }

    function handleLogout() {
      const prevName = window.currentAuthUser ? window.currentAuthUser.fullName : 'User';
      setAuthenticatedSession('', null);
      closeUserProfileModal();
      closeAdminDashboardModal();
      if (activeFilter === 'saved') {
        setFilter('all');
      }
      showToast(`Logged out (${prevName})`, 'info');
    }

    function updateUserPortfolioBanner() {
      const banner = document.getElementById('userPortfolioBanner');
      if (!banner) return;

      const isSavedFilter = Boolean(filterState && filterState.savedOnly);
      if (!isSavedFilter && !window.currentAuthUser) {
        banner.classList.add('hidden');
        return;
      }

      banner.classList.remove('hidden');
      if (window.currentAuthUser) {
        const u = window.currentAuthUser;
        const propIds = Array.isArray(u.myPropertyIds) ? u.myPropertyIds : [];
        const dobBadge = u.dob ? `<span class="px-2 py-0.5 rounded bg-white/10 text-[10px] font-mono">DOB: ${u.dob}</span>` : '';
        const emailBadge = u.email ? `<span class="px-2 py-0.5 rounded bg-white/10 text-[10px] font-mono">${u.email}</span>` : '';

        banner.innerHTML = `
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-3">
            <div class="space-y-1">
              <div class="flex flex-wrap items-center gap-2">
                <span class="px-2.5 py-0.5 rounded-full bg-[#C59235] text-[#0A1628] text-[10px] font-black uppercase tracking-wider">
                  ${u.isAdmin ? 'Admin Account' : 'Logged-In Investor'}
                </span>
                <span class="text-sm sm:text-base font-black text-white">${u.fullName}</span>
                <span class="text-xs font-mono text-[#D4AF37]">+91 ${u.mobile}</span>
                ${emailBadge}
                ${dobBadge}
              </div>
              <p class="text-xs text-slate-300">
                ${isSavedFilter
                  ? `Showing <strong>${propIds.length}</strong> properties in <strong>${u.firstName}'s</strong> personal portfolio.`
                  : `You have <strong>${propIds.length}</strong> properties saved in your personal account. Click <strong>My Properties</strong> to isolate your portfolio.`}
              </p>
            </div>
            <div class="flex flex-wrap items-center gap-2 flex-shrink-0">
              <button onclick="filterBySaved()" class="px-3 py-1.5 rounded-xl ${isSavedFilter ? 'bg-[#C59235] text-[#0A1628]' : 'bg-white/10 hover:bg-white/20 text-white'} text-xs font-bold transition cursor-pointer">
                ${isSavedFilter ? 'Viewing My Properties (' + propIds.length + ')' : 'View My Properties (' + propIds.length + ')'}
              </button>
              ${isSavedFilter ? `<button onclick="setFilter('all')" class="px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 text-white text-xs font-semibold transition cursor-pointer">Show All Catalog</button>` : ''}
              <button onclick="openUserProfileModal()" class="px-3 py-1.5 rounded-xl bg-white/10 hover:bg-white/20 text-[#F5EBD6] border border-[#C59235]/50 text-xs font-bold transition cursor-pointer">
                My Profile
              </button>
              ${u.isAdmin ? `<button onclick="openAdminDashboardModal()" class="px-3 py-1.5 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] text-xs font-black transition cursor-pointer">Admin Console</button>` : ''}
            </div>
          </div>
        `;
      } else {
        banner.innerHTML = `
          <div class="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div>
              <h4 class="text-sm font-black text-white">Sign In to View &amp; Save Your Personal Property Portfolio</h4>
              <p class="text-xs text-slate-300">Login with your Mobile Number so your shortlisted &amp; assigned auction properties are saved to your personal account.</p>
            </div>
            <div class="flex items-center gap-2">
              <button onclick="openAuthModal('login')" class="px-3.5 py-2 rounded-xl bg-[#C59235] text-[#0A1628] text-xs font-black cursor-pointer">
                User Login / Sign Up
              </button>
              <button onclick="openAuthModal('admin')" class="px-3 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-white text-xs font-bold cursor-pointer">
                Admin Login
              </button>
            </div>
          </div>
        `;
      }
    }

    // =========================================================================
    // USER PROFILE MODAL LOGIC
    // =========================================================================
    async function openUserProfileModal() {
      if (!window.currentAuthUser) {
        openAuthModal('login');
        return;
      }
      const modal = document.getElementById('userProfileModal');
      if (!modal) return;
      modal.classList.remove('hidden');

      try {
        const res = await window.BankAuctionAPI.getMe();
        if (res && res.user) {
          window.currentAuthUser = res.user;
          localStorage.setItem('kp_auth_user', JSON.stringify(res.user));
        }
      } catch (e) {}

      renderUserProfileModalContent();
    }

    function closeUserProfileModal() {
      const modal = document.getElementById('userProfileModal');
      if (modal) modal.classList.add('hidden');
    }

    function renderUserProfileModalContent() {
      const u = window.currentAuthUser;
      if (!u) return;

      const fn = (u.firstName || 'U').trim();
      const ln = (u.lastName || '').trim();
      document.getElementById('profileModalAvatar').textContent = ((fn[0] || 'U') + (ln[0] || '')).toUpperCase();
      document.getElementById('profileModalFullName').textContent = u.fullName || fn;
      document.getElementById('profileModalRoleBadge').textContent = u.role || 'USER';
      document.getElementById('profileModalMobileSub').textContent = `+91 ${u.mobile}`;

      document.getElementById('profileEditFirstName').value = u.firstName || '';
      document.getElementById('profileEditLastName').value = u.lastName || '';
      document.getElementById('profileEditEmail').value = u.email || '';
      document.getElementById('profileEditDob').value = u.dob || '';

      const adminBtn = document.getElementById('profileOpenAdminBtn');
      if (adminBtn) {
        if (u.isAdmin || u.role === 'ADMIN') adminBtn.classList.remove('hidden');
        else adminBtn.classList.add('hidden');
      }

      const props = Array.isArray(u.userProperties) ? u.userProperties : [];
      document.getElementById('profileModalPropCount').textContent = String(props.length);
      const listEl = document.getElementById('profileModalPropertiesList');
      if (props.length === 0) {
        listEl.innerHTML = `
          <div class="p-4 rounded-xl bg-slate-50 dark:bg-slate-900 border border-dashed border-slate-300 dark:border-white/10 text-center text-xs text-slate-500">
            You haven't added any properties to your personal portfolio yet. Click the heart icon on any property card to save it to your account!
          </div>
        `;
      } else {
        listEl.innerHTML = props.map(item => `
          <div class="p-3 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-white/10 flex items-center justify-between gap-3 shadow-xs">
            <div class="min-w-0 flex-1">
              <div class="flex items-center gap-2">
                <span class="font-mono text-[10px] font-bold px-2 py-0.5 rounded bg-[#0A1628] text-[#D4AF37]">#${item.auctionId}</span>
                <span class="text-[10px] font-bold px-2 py-0.5 rounded bg-emerald-50 text-emerald-700 border border-emerald-200">${item.relationshipType}</span>
                <span class="text-xs font-black text-[#8A6017] dark:text-[#D4AF37] font-mono">${item.priceText || item.reservePrice}</span>
              </div>
              <div class="text-xs font-bold text-[#0A1628] dark:text-white truncate mt-1">${item.title}</div>
              <div class="text-[11px] text-slate-500 truncate">${item.bank} · ${item.branch || item.city}</div>
            </div>
            <div class="flex items-center gap-1.5 flex-shrink-0">
              <button onclick="closeUserProfileModal(); openPropertyDetail('${item.auctionId}');" class="px-2.5 py-1.5 rounded-lg bg-[#0A1628] text-[#F5EBD6] text-[11px] font-bold cursor-pointer">
                View
              </button>
              <button onclick="removePropertyFromMyProfile('${item.auctionId}')" class="p-1.5 rounded-lg bg-rose-50 hover:bg-rose-100 text-rose-600 text-xs cursor-pointer" title="Remove from My Properties">
                ✕
              </button>
            </div>
          </div>
        `).join('');
      }
      if (window.lucide) window.lucide.createIcons();
    }

    async function removePropertyFromMyProfile(auctionId) {
      await toggleBookmark(auctionId);
      renderUserProfileModalContent();
    }

    async function handleProfileUpdateSubmit(e) {
      if (e && e.preventDefault) e.preventDefault();
      const firstName = document.getElementById('profileEditFirstName').value.trim();
      const lastName = document.getElementById('profileEditLastName').value.trim();
      const email = document.getElementById('profileEditEmail').value.trim();
      const dob = document.getElementById('profileEditDob').value.trim();

      try {
        const res = await window.BankAuctionAPI.updateMe({ firstName, lastName, email, dob });
        if (res && res.success) {
          window.currentAuthUser = res.user;
          localStorage.setItem('kp_auth_user', JSON.stringify(res.user));
          updateAuthNavbarUI();
          renderUserProfileModalContent();
          updateUserPortfolioBanner();
          showToast('Profile details updated!', 'success');
        }
      } catch (err) {
        showToast(err.message || 'Could not update profile', 'error');
      }
    }

    // =========================================================================
    // ADMIN CONSOLE MODAL (VIEW ALL USERS, DETAILS & MANAGE USER PROPERTIES)
    // =========================================================================
    async function openAdminDashboardModal() {
      if (!window.currentAuthUser || (!window.currentAuthUser.isAdmin && window.currentAuthUser.role !== 'ADMIN')) {
        openAuthModal('admin');
        return;
      }
      const modal = document.getElementById('adminDashboardModal');
      if (!modal) return;
      modal.classList.remove('hidden');
      await loadAdminUsersDashboard();
    }

    function closeAdminDashboardModal() {
      const modal = document.getElementById('adminDashboardModal');
      if (modal) modal.classList.add('hidden');
    }

    async function loadAdminUsersDashboard() {
      const container = document.getElementById('adminUsersTableContainer');
      if (container) {
        container.innerHTML = `<div class="p-8 text-center text-xs text-slate-500 font-semibold">Loading registered users and property portfolios...</div>`;
      }
      try {
        const res = await window.BankAuctionAPI.getAdminUsers();
        if (res && res.success) {
          window.adminAllUsersCache = res.users || [];
          const sum = res.summary || {};
          document.getElementById('adminStatTotalUsers').textContent = String(sum.totalUsers || 0);
          document.getElementById('adminStatInvestors').textContent = String(sum.totalInvestors || 0);
          document.getElementById('adminStatAdmins').textContent = String(sum.totalAdmins || 0);
          document.getElementById('adminStatLinkedProps').textContent = String(sum.totalUserProperties || 0);
          renderAdminUsersList();
        }
      } catch (err) {
        if (container) {
          container.innerHTML = `<div class="p-6 text-center text-xs text-rose-600 font-bold">Failed to load Admin Console: ${err.message}</div>`;
        }
      }
    }

    function renderAdminUsersList() {
      const container = document.getElementById('adminUsersTableContainer');
      if (!container) return;

      const q = ((document.getElementById('adminUserSearchInput') && document.getElementById('adminUserSearchInput').value) || '').toLowerCase().trim();
      const users = (window.adminAllUsersCache || []).filter(u => {
        if (!q) return true;
        return (
          (u.mobile || '').toLowerCase().includes(q) ||
          (u.fullName || '').toLowerCase().includes(q) ||
          (u.email || '').toLowerCase().includes(q) ||
          (u.dob || '').toLowerCase().includes(q)
        );
      });

      if (users.length === 0) {
        container.innerHTML = `<div class="p-8 text-center text-xs text-slate-500">No matching registered users found.</div>`;
        return;
      }

      const propOptionsHtml = (Array.isArray(allProperties) ? allProperties : []).map(p =>
        `<option value="${p.auctionId}">#${p.auctionId} — ${p.title.slice(0, 48)} (${p.priceText || p.reservePrice})</option>`
      ).join('');

      container.innerHTML = users.map(u => {
        const userProps = Array.isArray(u.userProperties) ? u.userProperties : [];
        const joinedDate = u.createdAt ? new Date(u.createdAt).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—';
        const lastLogin = u.lastLoginAt ? new Date(u.lastLoginAt).toLocaleString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : '—';

        const propsHtml = userProps.length === 0
          ? `<div class="text-[11px] text-slate-400 italic py-1">No properties linked to this user yet. Use the dropdown below to assign a property.</div>`
          : `<div class="grid grid-cols-1 md:grid-cols-2 gap-2 mt-2">` + userProps.map(up => `
              <div class="p-2.5 rounded-xl bg-[#FAF8F5] dark:bg-slate-900 border border-slate-200 dark:border-white/10 flex items-center justify-between gap-2">
                <div class="min-w-0">
                  <div class="flex items-center gap-1.5">
                    <span class="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded bg-[#0A1628] text-[#D4AF37]">#${up.auctionId}</span>
                    <span class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800">${up.relationshipType}</span>
                    <span class="text-[11px] font-bold text-[#8A6017] font-mono">${up.priceText || ''}</span>
                  </div>
                  <div class="text-xs font-bold text-[#0A1628] dark:text-white truncate mt-0.5">${up.title}</div>
                </div>
                <div class="flex items-center gap-1 flex-shrink-0">
                  <button onclick="closeAdminDashboardModal(); openPropertyDetail('${up.auctionId}');" class="px-2 py-1 rounded bg-[#0A1628] text-white text-[10px] font-bold cursor-pointer">Open</button>
                  <button onclick="handleAdminRemoveUserProperty(${u.id}, '${up.auctionId}')" class="px-2 py-1 rounded bg-rose-100 text-rose-700 text-[10px] font-bold cursor-pointer" title="Unassign Property">✕</button>
                </div>
              </div>
            `).join('') + `</div>`;

        return `
          <div class="p-4 rounded-2xl bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 shadow-sm space-y-3">
            <!-- User Details Top Row -->
            <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-2 border-b border-slate-100 dark:border-white/5 pb-3">
              <div class="flex flex-wrap items-center gap-2.5">
                <div class="w-9 h-9 rounded-xl bg-[#0A1628] text-[#D4AF37] font-black text-xs flex items-center justify-center">
                  ${((u.firstName || 'U')[0] || 'U').toUpperCase()}
                </div>
                <div>
                  <div class="flex flex-wrap items-center gap-2">
                    <span class="text-sm font-black text-[#0A1628] dark:text-white">${u.fullName}</span>
                    <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold ${u.role === 'ADMIN' ? 'bg-amber-100 text-amber-800 border border-amber-300' : 'bg-blue-50 text-blue-700 border border-blue-200'}">${u.role}</span>
                    <span class="px-2 py-0.5 rounded-full bg-[#C59235]/15 text-[#8A6017] dark:text-[#D4AF37] text-[10px] font-mono font-bold">${userProps.length} Properties</span>
                  </div>
                  <div class="flex flex-wrap items-center gap-3 text-[11px] text-slate-600 dark:text-slate-400 mt-0.5 font-medium">
                    <span>📱 <strong>Mobile:</strong> <span class="font-mono">+91 ${u.mobile}</span></span>
                    <span>✉️ <strong>Email:</strong> ${u.email || '—'}</span>
                    <span>🎂 <strong>DOB:</strong> ${u.dob || '—'}</span>
                    <span>📅 <strong>Joined:</strong> ${joinedDate}</span>
                    <span>🕒 <strong>Last Login:</strong> ${lastLogin}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- User's Properties List -->
            <div>
              <div class="text-[10px] font-bold uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37]">
                ${u.firstName}'s Linked Properties (${userProps.length})
              </div>
              ${propsHtml}
            </div>

            <!-- Admin Assign Property Bar -->
            <div class="pt-2 border-t border-slate-100 dark:border-white/5 flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
              <select id="adminAssignPropSelect_${u.id}" class="flex-1 bg-[#FAF8F5] dark:bg-slate-900 border border-slate-200 dark:border-white/10 rounded-xl px-2.5 py-1.5 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]">
                <option value="">+ Select Auction Property to Assign to ${u.firstName}...</option>
                ${propOptionsHtml}
              </select>
              <select id="adminAssignRelSelect_${u.id}" class="bg-[#FAF8F5] dark:bg-slate-900 border border-slate-200 dark:border-white/10 rounded-xl px-2.5 py-1.5 text-xs font-semibold text-[#0A1628] dark:text-white outline-none">
                <option value="ASSIGNED">Assigned by Admin</option>
                <option value="SHORTLISTED">Shortlisted</option>
                <option value="SITE_VISIT">Site Visit Requested</option>
                <option value="BIDDING">Active Bidding</option>
              </select>
              <button onclick="handleAdminAssignProperty(${u.id})" class="px-3.5 py-1.5 rounded-xl kp-navy-gold-btn text-xs font-bold cursor-pointer whitespace-nowrap">
                Assign Property
              </button>
            </div>
          </div>
        `;
      }).join('');
    }

    async function handleAdminAssignProperty(userId) {
      const propSel = document.getElementById(`adminAssignPropSelect_${userId}`);
      const relSel = document.getElementById(`adminAssignRelSelect_${userId}`);
      const auctionId = propSel ? propSel.value : '';
      const relType = relSel ? relSel.value : 'ASSIGNED';

      if (!auctionId) {
        showToast('Please select a property from the dropdown first', 'info');
        return;
      }
      try {
        const res = await window.BankAuctionAPI.adminAssignProperty(userId, auctionId, 'add', relType);
        if (res && res.success) {
          showToast(`Assigned property #${auctionId} to ${res.user.fullName}!`, 'success');
          if (window.currentAuthUser && window.currentAuthUser.id === userId) {
            window.currentAuthUser = res.user;
            localStorage.setItem('kp_auth_user', JSON.stringify(res.user));
            updateSavedUI();
          }
          await loadAdminUsersDashboard();
        }
      } catch (err) {
        showToast(err.message || 'Failed to assign property', 'error');
      }
    }

    async function handleAdminRemoveUserProperty(userId, auctionId) {
      try {
        const res = await window.BankAuctionAPI.adminAssignProperty(userId, auctionId, 'remove');
        if (res && res.success) {
          showToast(`Removed property #${auctionId} from ${res.user.fullName}`, 'info');
          if (window.currentAuthUser && window.currentAuthUser.id === userId) {
            window.currentAuthUser = res.user;
            localStorage.setItem('kp_auth_user', JSON.stringify(res.user));
            updateSavedUI();
          }
          await loadAdminUsersDashboard();
        }
      } catch (err) {
        showToast(err.message || 'Failed to remove property', 'error');
      }
    }

    document.addEventListener('DOMContentLoaded', () => {
      initAuthSession();
    });
  </script>

  <!-- SYSTEM TOAST NOTIFICATIONS -->
  <div id="toastContainer" class="fixed top-5 left-1/2 -translate-x-1/2 z-50 flex flex-col items-center gap-2 pointer-events-none"></div>

</body>
</html>"""

    assert target_footer in content_lf, "target_footer not found in index.html"
    content_lf = content_lf.replace(target_footer, auth_and_admin_modals_html_and_js, 1)

    INDEX_PATH.write_text(content_lf, encoding="utf-8")
    print("Successfully integrated User Login/Sign-Up, Per-User Portfolio, and Admin Console UI into index.html!")


if __name__ == "__main__":
    main()
