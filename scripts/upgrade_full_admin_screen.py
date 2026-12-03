from pathlib import Path

INDEX_PATH = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")


def main():
    content = INDEX_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")

    # 1. Make #navAdminPortalBtn ALWAYS VISIBLE in the top navbar and open the full-page Admin Screen
    old_admin_btn = """          <!-- Admin Portal Button (Visible when logged in as Admin) -->
          <button onclick="openAdminDashboardModal()" id="navAdminPortalBtn" class="hidden px-2.5 py-1.5 sm:py-2 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] border border-[#0A1628]/20 text-xs font-black transition items-center gap-1.5 cursor-pointer shadow-sm whitespace-nowrap" title="Open Admin User & Property Management Console">
            <i data-lucide="shield" class="w-3.5 h-3.5 text-[#0A1628]"></i>
            <span class="hidden lg:inline">Admin Console</span>
          </button>"""

    new_admin_btn = """          <!-- Dedicated Admin Screen Button (Always Visible in Top Navbar) -->
          <button onclick="openAdminScreen()" id="navAdminPortalBtn" class="flex px-2.5 sm:px-3 py-1.5 sm:py-2 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] border border-[#0A1628]/20 text-xs font-black transition items-center gap-1.5 cursor-pointer shadow-sm whitespace-nowrap hover:brightness-105" title="Open Dedicated Full-Page Admin Screen">
            <i data-lucide="shield" class="w-3.5 h-3.5 text-[#0A1628]"></i>
            <span>Admin Screen</span>
          </button>"""

    assert old_admin_btn in content, "old_admin_btn not found"
    content = content.replace(old_admin_btn, new_admin_btn, 1)

    # 2. Inject Full-Page Dedicated Admin Screen (#adminPortalScreenSection) right after <!-- /propertyDetailViewSection -->
    pdp_end_marker = "    </div>\n    <!-- /propertyDetailViewSection -->"
    assert pdp_end_marker in content, "pdp_end_marker not found"

    admin_full_screen_html = """    </div>
    <!-- /propertyDetailViewSection -->

    <!-- ========================================================================= -->
    <!-- DEDICATED FULL-PAGE ADMIN PORTAL SCREEN (#adminPortalScreenSection)       -->
    <!-- ========================================================================= -->
    <div id="adminPortalScreenSection" class="hidden w-full min-w-0 max-w-full space-y-5 animate-fadeIn pb-20">

      <!-- TOP STICKY ADMIN COMMAND BAR -->
      <div class="rounded-2xl sm:rounded-3xl bg-gradient-to-r from-[#0A1628] via-[#132847] to-[#0A1628] border-2 border-[#C59235] p-4 sm:p-6 text-white shadow-xl">
        <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
          <div class="flex items-start sm:items-center gap-3.5">
            <button onclick="closeAdminScreen()" class="px-3 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-[#F5EBD6] border border-[#C59235]/50 text-xs font-bold flex items-center gap-1.5 transition cursor-pointer flex-shrink-0" title="Return to Public Property Catalog">
              <i data-lucide="arrow-left" class="w-4 h-4 text-[#D4AF37]"></i>
              <span>Back to Website</span>
            </button>
            <div>
              <div class="flex flex-wrap items-center gap-2">
                <span class="px-2.5 py-0.5 rounded-full bg-[#C59235] text-[#0A1628] text-[10px] font-black uppercase tracking-widest">
                  ADMINISTRATION PORTAL
                </span>
                <span id="adminScreenStatusBadge" class="px-2.5 py-0.5 rounded-full bg-emerald-500/20 border border-emerald-400/50 text-emerald-300 text-[10px] font-mono font-bold">
                  Ready
                </span>
              </div>
              <h1 class="text-lg sm:text-2xl font-black tracking-tight text-white mt-1">
                KP Auction Realty — Full Admin Control Screen
              </h1>
              <p class="text-xs text-slate-300">
                Manage all registered users (Mobile, Email, First Name, Last Name, DOB), inspect each user's property portfolio, and assign auction properties.
              </p>
            </div>
          </div>

          <div id="adminScreenHeaderActions" class="flex flex-wrap items-center gap-2">
            <button onclick="openAuthModal('signup')" class="px-3.5 py-2 rounded-xl bg-white/10 hover:bg-white/20 text-white border border-white/20 text-xs font-bold flex items-center gap-1.5 transition cursor-pointer">
              <i data-lucide="user-plus" class="w-3.5 h-3.5 text-[#D4AF37]"></i>
              <span>+ Register New User</span>
            </button>
            <button onclick="loadAdminUsersDashboard()" class="px-3.5 py-2 rounded-xl bg-[#C59235] text-[#0A1628] text-xs font-black flex items-center gap-1.5 transition cursor-pointer shadow-sm">
              <i data-lucide="refresh-cw" class="w-3.5 h-3.5"></i>
              <span>Refresh Data</span>
            </button>
            <button onclick="handleLogout()" id="adminScreenLogoutBtn" class="hidden px-3.5 py-2 rounded-xl bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 border border-rose-400/40 text-xs font-bold flex items-center gap-1.5 transition cursor-pointer">
              <i data-lucide="log-out" class="w-3.5 h-3.5"></i>
              <span>Logout Admin</span>
            </button>
          </div>
        </div>
      </div>

      <!-- STATE A: ADMIN LOGIN GATE (Shown on the Admin Screen if not yet logged in as Admin) -->
      <div id="adminScreenLoginGate" class="max-w-lg mx-auto my-8 rounded-2xl bg-white dark:bg-[#0A1628] border-2 border-[#C59235] shadow-2xl overflow-hidden">
        <div class="bg-[#0A1628] px-6 py-4 border-b border-[#C59235]/50 flex items-center gap-3">
          <div class="w-10 h-10 rounded-xl bg-[#C59235] text-[#0A1628] flex items-center justify-center font-black">
            <i data-lucide="shield-check" class="w-5 h-5"></i>
          </div>
          <div>
            <h2 class="text-base font-black text-white">Administrator Screen Login</h2>
            <p class="text-[11px] text-[#D4AF37]">Verify Admin mobile number to unlock user details &amp; property controls</p>
          </div>
        </div>
        <form onsubmit="handleAdminScreenGateSubmit(event)" class="p-6 space-y-4">
          <div id="adminScreenGateAlert" class="hidden p-3 rounded-xl text-xs font-bold bg-rose-50 text-rose-700 border border-rose-200"></div>

          <div>
            <label class="block text-xs font-bold uppercase tracking-wider text-[#0A1628] dark:text-slate-200 mb-1.5">
              Admin Mobile Number <span class="text-rose-500">*</span>
            </label>
            <div class="flex items-center">
              <span class="px-3.5 py-2.5 bg-slate-100 dark:bg-slate-800 border border-r-0 border-slate-300 dark:border-white/15 rounded-l-xl text-xs font-mono font-bold text-slate-600 dark:text-slate-300">+91</span>
              <input
                type="tel"
                id="adminScreenMobileInput"
                maxlength="10"
                value="9999999999"
                required
                class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 focus:border-[#C59235] rounded-r-xl px-3.5 py-2.5 text-sm font-mono font-black text-[#0A1628] dark:text-white outline-none"
              />
            </div>
            <p class="text-[11px] text-slate-500 mt-1">Default Admin Mobile: <strong class="font-mono text-[#8A6017] dark:text-[#D4AF37]">9999999999</strong></p>
          </div>

          <div class="p-3.5 rounded-xl bg-amber-50/90 dark:bg-slate-900 border border-[#C59235]/50 space-y-1.5">
            <div class="flex items-center justify-between">
              <span class="text-xs font-bold text-[#8A6017] dark:text-[#D4AF37]">Admin OTP Verification</span>
              <span class="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 text-[10px] font-mono font-bold">OTP Bypassed for Now</span>
            </div>
            <input
              type="text"
              id="adminScreenOtpInput"
              maxlength="6"
              placeholder="OTP optional (verification disabled right now)"
              class="w-full bg-white dark:bg-slate-950 border border-slate-200 dark:border-white/10 rounded-lg px-3 py-2 text-xs font-mono text-[#0A1628] dark:text-white outline-none"
            />
          </div>

          <button type="submit" id="adminScreenGateSubmitBtn" class="w-full py-3 px-5 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] font-black text-sm flex items-center justify-center gap-2 cursor-pointer shadow-lg hover:brightness-105 transition">
            <i data-lucide="unlock" class="w-4 h-4"></i>
            <span>Unlock Full Admin Screen</span>
          </button>
        </form>
      </div>

      <!-- STATE B: FULL ADMIN DASHBOARD WORKSPACE (Visible once authenticated as Admin) -->
      <div id="adminScreenDashboardWorkspace" class="hidden space-y-5">

        <!-- 4 EXECUTIVE KPI CARDS -->
        <div class="grid grid-cols-2 lg:grid-cols-4 gap-3.5">
          <div class="light-panel rounded-2xl p-4 border-l-4 border-l-[#0A1628] flex items-center justify-between">
            <div>
              <div class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Total Registered Users</div>
              <div id="adminStatTotalUsers" class="text-2xl sm:text-3xl font-black font-mono text-[#0A1628] dark:text-white mt-1">0</div>
              <div class="text-[11px] text-slate-400 mt-0.5">All platform accounts</div>
            </div>
            <div class="w-11 h-11 rounded-2xl bg-[#0A1628] text-[#D4AF37] flex items-center justify-center">
              <i data-lucide="users" class="w-5 h-5"></i>
            </div>
          </div>

          <div class="light-panel rounded-2xl p-4 border-l-4 border-l-emerald-600 flex items-center justify-between">
            <div>
              <div class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Investor Accounts</div>
              <div id="adminStatInvestors" class="text-2xl sm:text-3xl font-black font-mono text-emerald-600 mt-1">0</div>
              <div class="text-[11px] text-slate-400 mt-0.5">Standard buyer logins</div>
            </div>
            <div class="w-11 h-11 rounded-2xl bg-emerald-50 text-emerald-700 border border-emerald-200 flex items-center justify-center">
              <i data-lucide="user-check" class="w-5 h-5"></i>
            </div>
          </div>

          <div class="light-panel rounded-2xl p-4 border-l-4 border-l-[#C59235] flex items-center justify-between">
            <div>
              <div class="text-[11px] font-bold uppercase tracking-wider text-slate-500">Admin Accounts</div>
              <div id="adminStatAdmins" class="text-2xl sm:text-3xl font-black font-mono text-[#8A6017] dark:text-[#D4AF37] mt-1">0</div>
              <div class="text-[11px] text-slate-400 mt-0.5">System administrators</div>
            </div>
            <div class="w-11 h-11 rounded-2xl bg-amber-50 text-[#8A6017] border border-amber-200 flex items-center justify-center">
              <i data-lucide="shield" class="w-5 h-5"></i>
            </div>
          </div>

          <div class="light-panel rounded-2xl p-4 border-l-4 border-l-blue-600 flex items-center justify-between">
            <div>
              <div class="text-[11px] font-bold uppercase tracking-wider text-slate-500">User-Linked Properties</div>
              <div id="adminStatLinkedProps" class="text-2xl sm:text-3xl font-black font-mono text-blue-600 mt-1">0</div>
              <div class="text-[11px] text-slate-400 mt-0.5">Saved &amp; assigned assets</div>
            </div>
            <div class="w-11 h-11 rounded-2xl bg-blue-50 text-blue-700 border border-blue-200 flex items-center justify-center">
              <i data-lucide="building-2" class="w-5 h-5"></i>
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
          </div>

          <div class="relative flex-1 max-w-md">
            <i data-lucide="search" class="w-4 h-4 text-[#8A6017] absolute left-3.5 top-1/2 -translate-y-1/2"></i>
            <input
              type="text"
              id="adminUserSearchInput"
              oninput="renderAdminUsersList()"
              placeholder="Filter users by Mobile, First/Last Name, Email, or DOB..."
              class="w-full bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 rounded-xl pl-10 pr-4 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]"
            />
          </div>
        </div>

        <!-- TAB PANEL 1: DETAILED USER CARDS & PROPERTY ASSIGNMENT -->
        <div id="adminTabView_users" class="space-y-4">
          <div id="adminUsersTableContainer" class="space-y-4">
            <!-- Populated dynamically via renderAdminUsersList() -->
          </div>
        </div>

        <!-- TAB PANEL 2: MASTER USER DIRECTORY TABLE -->
        <div id="adminTabView_table" class="hidden light-panel rounded-2xl overflow-hidden border border-slate-200 dark:border-white/10">
          <div class="overflow-x-auto">
            <table class="w-full text-left border-collapse">
              <thead>
                <tr class="bg-[#0A1628] text-[#F5EBD6] text-[11px] font-bold uppercase tracking-wider">
                  <th class="py-3.5 px-4">ID</th>
                  <th class="py-3.5 px-4">Full Name (First &amp; Last)</th>
                  <th class="py-3.5 px-4">Mobile Number</th>
                  <th class="py-3.5 px-4">Email Address</th>
                  <th class="py-3.5 px-4">Date of Birth (DOB)</th>
                  <th class="py-3.5 px-4">Role</th>
                  <th class="py-3.5 px-4">User's Properties</th>
                  <th class="py-3.5 px-4">Actions</th>
                </tr>
              </thead>
              <tbody id="adminMasterDirectoryTableBody" class="divide-y divide-slate-200 dark:divide-white/10 text-xs">
                <!-- Populated dynamically -->
              </tbody>
            </table>
          </div>
        </div>

        <!-- TAB PANEL 3: USER-PROPERTY ASSIGNMENTS MATRIX -->
        <div id="adminTabView_assignments" class="hidden space-y-4">
          <div class="light-panel rounded-2xl p-4 overflow-x-auto">
            <h3 class="text-sm font-black text-[#0A1628] dark:text-white mb-3">All User-Linked Properties Across Platform</h3>
            <table class="w-full text-left border-collapse">
              <thead>
                <tr class="bg-[#0A1628] text-[#F5EBD6] text-[11px] font-bold uppercase tracking-wider">
                  <th class="py-3 px-4">User Name</th>
                  <th class="py-3 px-4">User Mobile</th>
                  <th class="py-3 px-4">Auction ID</th>
                  <th class="py-3 px-4">Property Title &amp; Bank</th>
                  <th class="py-3 px-4">Reserve Price</th>
                  <th class="py-3 px-4">Relationship Status</th>
                  <th class="py-3 px-4">Action</th>
                </tr>
              </thead>
              <tbody id="adminAssignmentsMatrixBody" class="divide-y divide-slate-200 dark:divide-white/10 text-xs">
                <!-- Populated dynamically -->
              </tbody>
            </table>
          </div>
        </div>

      </div>

    </div>
    <!-- /adminPortalScreenSection -->"""

    content = content.replace(pdp_end_marker, admin_full_screen_html, 1)

    # 3. Update JavaScript functions so openAdminScreen() / openAdminDashboardModal() opens the Full-Page Admin Screen
    old_admin_js_start = "    // =========================================================================\n    // ADMIN CONSOLE MODAL (VIEW ALL USERS, DETAILS & MANAGE USER PROPERTIES)\n    // ========================================================================="
    assert old_admin_js_start in content, "old_admin_js_start not found"

    end_script_marker = """    document.addEventListener('DOMContentLoaded', () => {
      initAuthSession();
    });
  </script>"""
    assert end_script_marker in content, "end_script_marker not found"

    start_idx = content.index(old_admin_js_start)
    end_idx = content.index(end_script_marker) + len(end_script_marker)

    new_admin_screen_js = """    // =========================================================================
    // FULL-PAGE DEDICATED ADMIN SCREEN ENGINE
    // =========================================================================
    window.currentAdminTab = 'users';

    async function openAdminScreen(updateHash = true) {
      // Hide other main sections & modals
      closeAuthModal();
      closeUserProfileModal();
      const modal = document.getElementById('adminDashboardModal');
      if (modal) modal.classList.add('hidden');

      const catalogSec = document.getElementById('catalogViewSection');
      const pdpSec = document.getElementById('propertyDetailViewSection');
      const infiniteSec = document.getElementById('infiniteScrollContainer');
      const mobileBar = document.getElementById('pdpMobileBottomBar');
      const adminSec = document.getElementById('adminPortalScreenSection');

      if (catalogSec) catalogSec.classList.add('hidden');
      if (pdpSec) pdpSec.classList.add('hidden');
      if (infiniteSec) infiniteSec.classList.add('hidden');
      if (mobileBar) {
        mobileBar.classList.add('hidden');
        mobileBar.classList.remove('flex');
      }
      if (adminSec) adminSec.classList.remove('hidden');

      if (updateHash && window.location.hash !== '#/admin') {
        window.location.hash = '#/admin';
      }

      window.scrollTo({ top: 0, behavior: 'smooth' });
      await refreshAdminScreenAuthState();
    }

    // Alias openAdminDashboardModal to openAdminScreen so every Admin button opens the full screen
    async function openAdminDashboardModal() {
      await openAdminScreen(true);
    }

    function closeAdminScreen(updateHash = true) {
      const adminSec = document.getElementById('adminPortalScreenSection');
      const catalogSec = document.getElementById('catalogViewSection');
      const infiniteSec = document.getElementById('infiniteScrollContainer');

      if (adminSec) adminSec.classList.add('hidden');
      if (catalogSec) catalogSec.classList.remove('hidden');
      if (infiniteSec) infiniteSec.classList.remove('hidden');

      if (updateHash && window.location.hash === '#/admin') {
        history.pushState("", document.title, window.location.pathname + window.location.search);
      }
      if (window.lucide) window.lucide.createIcons();
    }

    function closeAdminDashboardModal() {
      closeAdminScreen(true);
    }

    async function refreshAdminScreenAuthState() {
      const gate = document.getElementById('adminScreenLoginGate');
      const workspace = document.getElementById('adminScreenDashboardWorkspace');
      const statusBadge = document.getElementById('adminScreenStatusBadge');
      const logoutBtn = document.getElementById('adminScreenLogoutBtn');

      const isAdminLoggedIn = Boolean(
        window.currentAuthUser &&
        (window.currentAuthUser.isAdmin || window.currentAuthUser.role === 'ADMIN')
      );

      if (isAdminLoggedIn) {
        if (gate) gate.classList.add('hidden');
        if (workspace) workspace.classList.remove('hidden');
        if (logoutBtn) logoutBtn.classList.remove('hidden');
        if (statusBadge) {
          statusBadge.textContent = `Authenticated: ${window.currentAuthUser.fullName} (+91 ${window.currentAuthUser.mobile})`;
        }
        await loadAdminUsersDashboard();
      } else {
        if (gate) gate.classList.remove('hidden');
        if (workspace) workspace.classList.add('hidden');
        if (logoutBtn) logoutBtn.classList.add('hidden');
        if (statusBadge) {
          statusBadge.textContent = 'Admin Login Required';
        }
      }
      if (window.lucide) window.lucide.createIcons();
    }

    async function handleAdminScreenGateSubmit(e) {
      if (e && e.preventDefault) e.preventDefault();
      const alertEl = document.getElementById('adminScreenGateAlert');
      if (alertEl) alertEl.classList.add('hidden');

      const mobile = (document.getElementById('adminScreenMobileInput').value || '9999999999').trim();
      const otp = (document.getElementById('adminScreenOtpInput').value || '').trim();

      try {
        const res = await window.BankAuctionAPI.adminLogin(mobile, otp);
        if (res && res.success) {
          setAuthenticatedSession(res.token, res.user);
          showToast('Welcome to the Full Admin Control Screen!', 'success');
          await refreshAdminScreenAuthState();
        }
      } catch (err) {
        if (alertEl) {
          alertEl.textContent = err.message || 'Admin login failed.';
          alertEl.classList.remove('hidden');
        }
      }
    }

    function switchAdminScreenTab(tabName) {
      window.currentAdminTab = tabName;
      ['users', 'table', 'assignments'].forEach(t => {
        const panel = document.getElementById(`adminTabView_${t}`);
        const btn = document.getElementById(`adminMainTab_${t}`);
        if (panel) {
          if (t === tabName) panel.classList.remove('hidden');
          else panel.classList.add('hidden');
        }
        if (btn) {
          if (t === tabName) {
            btn.className = 'px-4 py-2 rounded-xl text-xs font-black kp-navy-gold-btn flex items-center gap-2 cursor-pointer transition';
          } else {
            btn.className = 'px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition';
          }
        }
      });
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
          const elTotal = document.getElementById('adminStatTotalUsers');
          const elInv = document.getElementById('adminStatInvestors');
          const elAdm = document.getElementById('adminStatAdmins');
          const elProps = document.getElementById('adminStatLinkedProps');
          if (elTotal) elTotal.textContent = String(sum.totalUsers || 0);
          if (elInv) elInv.textContent = String(sum.totalInvestors || 0);
          if (elAdm) elAdm.textContent = String(sum.totalAdmins || 0);
          if (elProps) elProps.textContent = String(sum.totalUserProperties || 0);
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
      const tableBody = document.getElementById('adminMasterDirectoryTableBody');
      const matrixBody = document.getElementById('adminAssignmentsMatrixBody');
      if (!container) return;

      const q = ((document.getElementById('adminUserSearchInput') && document.getElementById('adminUserSearchInput').value) || '').toLowerCase().trim();
      const users = (window.adminAllUsersCache || []).filter(u => {
        if (!q) return true;
        return (
          (u.mobile || '').toLowerCase().includes(q) ||
          (u.fullName || '').toLowerCase().includes(q) ||
          (u.firstName || '').toLowerCase().includes(q) ||
          (u.lastName || '').toLowerCase().includes(q) ||
          (u.email || '').toLowerCase().includes(q) ||
          (u.dob || '').toLowerCase().includes(q)
        );
      });

      const propOptionsHtml = (Array.isArray(allProperties) ? allProperties : []).map(p =>
        `<option value="${p.auctionId}">#${p.auctionId} — ${p.title.slice(0, 48)} (${p.priceText || p.reservePrice})</option>`
      ).join('');

      // 1. Render Detailed User Cards
      if (users.length === 0) {
        container.innerHTML = `<div class="light-panel p-8 rounded-2xl text-center text-xs text-slate-500">No matching registered users found.</div>`;
      } else {
        container.innerHTML = users.map(u => {
          const userProps = Array.isArray(u.userProperties) ? u.userProperties : [];
          const joinedDate = u.createdAt ? new Date(u.createdAt).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—';
          const lastLogin = u.lastLoginAt ? new Date(u.lastLoginAt).toLocaleString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : '—';

          const propsHtml = userProps.length === 0
            ? `<div class="text-xs text-slate-400 italic py-2">No properties saved or assigned to ${u.fullName} yet. Use the selector below to assign a property.</div>`
            : `<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 mt-2">` + userProps.map(up => `
                <div class="p-3 rounded-xl bg-[#FAF8F5] dark:bg-slate-900 border border-slate-200 dark:border-white/10 flex items-center justify-between gap-2 shadow-xs">
                  <div class="min-w-0">
                    <div class="flex items-center gap-1.5">
                      <span class="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded bg-[#0A1628] text-[#D4AF37]">#${up.auctionId}</span>
                      <span class="text-[9px] font-bold px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800">${up.relationshipType}</span>
                      <span class="text-[11px] font-bold text-[#8A6017] font-mono">${up.priceText || ''}</span>
                    </div>
                    <div class="text-xs font-bold text-[#0A1628] dark:text-white truncate mt-1">${up.title}</div>
                    <div class="text-[10px] text-slate-500 truncate">${up.bank || ''} · ${up.branch || ''}</div>
                  </div>
                  <div class="flex items-center gap-1 flex-shrink-0">
                    <button onclick="closeAdminScreen(); openPropertyDetail('${up.auctionId}');" class="px-2.5 py-1 rounded-lg bg-[#0A1628] text-white text-[10px] font-bold cursor-pointer">Open</button>
                    <button onclick="handleAdminRemoveUserProperty(${u.id}, '${up.auctionId}')" class="px-2 py-1 rounded-lg bg-rose-100 hover:bg-rose-200 text-rose-700 text-[10px] font-bold cursor-pointer" title="Unassign Property">✕</button>
                  </div>
                </div>
              `).join('') + `</div>`;

          return `
            <div class="light-panel p-5 rounded-2xl border border-slate-200 dark:border-white/10 shadow-sm space-y-4">
              <!-- User Details Header -->
              <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-3 border-b border-slate-200/80 dark:border-white/10 pb-3.5">
                <div class="flex items-start sm:items-center gap-3">
                  <div class="w-11 h-11 rounded-2xl bg-[#0A1628] text-[#D4AF37] font-black text-sm flex items-center justify-center flex-shrink-0 shadow-sm">
                    ${((u.firstName || 'U')[0] || 'U').toUpperCase()}${((u.lastName || '')[0] || '').toUpperCase()}
                  </div>
                  <div>
                    <div class="flex flex-wrap items-center gap-2">
                      <span class="text-base font-black text-[#0A1628] dark:text-white">${u.fullName}</span>
                      <span class="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold ${u.role === 'ADMIN' ? 'bg-amber-100 text-amber-800 border border-amber-300' : 'bg-blue-50 text-blue-700 border border-blue-200'}">${u.role}</span>
                      <span class="px-2.5 py-0.5 rounded-full bg-[#C59235]/20 text-[#8A6017] dark:text-[#D4AF37] text-[10px] font-mono font-bold">${userProps.length} Linked Properties</span>
                    </div>
                    <div class="grid grid-cols-1 sm:grid-cols-2 lg:flex lg:flex-wrap items-center gap-x-5 gap-y-1 text-xs text-slate-600 dark:text-slate-300 mt-1.5 font-medium">
                      <span>📱 <strong>Mobile:</strong> <span class="font-mono font-bold text-[#0A1628] dark:text-[#D4AF37]">+91 ${u.mobile}</span></span>
                      <span>👤 <strong>First Name:</strong> ${u.firstName || '—'}</span>
                      <span>👤 <strong>Last Name:</strong> ${u.lastName || '—'}</span>
                      <span>✉️ <strong>Email:</strong> ${u.email || '—'}</span>
                      <span>🎂 <strong>DOB:</strong> <span class="font-mono">${u.dob || 'Not set'}</span></span>
                      <span>📅 <strong>Joined:</strong> ${joinedDate}</span>
                      <span>🕒 <strong>Last Login:</strong> ${lastLogin}</span>
                    </div>
                  </div>
                </div>

                <div class="flex items-center gap-2 self-start lg:self-center">
                  <button onclick="adminSwitchToUserView('${u.mobile}')" class="px-3 py-1.5 rounded-xl bg-emerald-50 hover:bg-emerald-100 text-emerald-800 border border-emerald-300 text-xs font-bold cursor-pointer whitespace-nowrap" title="Login as this user to see their personal property view">
                    👁️ View as ${u.firstName}
                  </button>
                </div>
              </div>

              <!-- User's Properties List -->
              <div>
                <div class="text-[11px] font-black uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37]">
                  ${u.fullName}'s Personal Property Portfolio (${userProps.length})
                </div>
                ${propsHtml}
              </div>

              <!-- Admin Assign Property Bar -->
              <div class="pt-3 border-t border-slate-200/70 dark:border-white/10 flex flex-col sm:flex-row items-stretch sm:items-center gap-2">
                <select id="adminAssignPropSelect_${u.id}" class="flex-1 bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 rounded-xl px-3 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none focus:border-[#C59235]">
                  <option value="">+ Select Auction Property to Assign to ${u.fullName}...</option>
                  ${propOptionsHtml}
                </select>
                <select id="adminAssignRelSelect_${u.id}" class="bg-[#FAF8F5] dark:bg-slate-900 border border-slate-300 dark:border-white/15 rounded-xl px-3 py-2 text-xs font-semibold text-[#0A1628] dark:text-white outline-none">
                  <option value="ASSIGNED">Assigned by Admin</option>
                  <option value="SHORTLISTED">Shortlisted</option>
                  <option value="SITE_VISIT">Site Visit Requested</option>
                  <option value="BIDDING">Active Bidding</option>
                </select>
                <button onclick="handleAdminAssignProperty(${u.id})" class="px-4 py-2 rounded-xl kp-navy-gold-btn text-xs font-bold cursor-pointer whitespace-nowrap">
                  Assign Property
                </button>
              </div>
            </div>
          `;
        }).join('');
      }

      // 2. Render Master User Directory Table
      if (tableBody) {
        tableBody.innerHTML = users.map(u => {
          const userProps = Array.isArray(u.userProperties) ? u.userProperties : [];
          return `
            <tr class="hover:bg-slate-50 dark:hover:bg-slate-900/60 transition">
              <td class="py-3 px-4 font-mono font-bold text-slate-500">#${u.id}</td>
              <td class="py-3 px-4 font-black text-[#0A1628] dark:text-white">${u.firstName} ${u.lastName || ''}</td>
              <td class="py-3 px-4 font-mono font-bold text-[#8A6017] dark:text-[#D4AF37]">+91 ${u.mobile}</td>
              <td class="py-3 px-4 text-slate-600 dark:text-slate-300">${u.email || '—'}</td>
              <td class="py-3 px-4 font-mono text-slate-600 dark:text-slate-300">${u.dob || '—'}</td>
              <td class="py-3 px-4">
                <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold ${u.role === 'ADMIN' ? 'bg-amber-100 text-amber-800' : 'bg-blue-50 text-blue-700'}">${u.role}</span>
              </td>
              <td class="py-3 px-4">
                <span class="font-mono font-bold text-[#0A1628] dark:text-white">${userProps.length} Properties</span>
                <div class="text-[10px] text-slate-500 truncate max-w-[220px]">${userProps.map(p => '#' + p.auctionId).join(', ') || 'None'}</div>
              </td>
              <td class="py-3 px-4">
                <button onclick="adminSwitchToUserView('${u.mobile}')" class="px-2.5 py-1 rounded-lg bg-[#0A1628] text-[#F5EBD6] text-[10px] font-bold cursor-pointer">
                  View User Screen
                </button>
              </td>
            </tr>
          `;
        }).join('');
      }

      // 3. Render Assignments Matrix Table
      if (matrixBody) {
        const allLinks = [];
        users.forEach(u => {
          (u.userProperties || []).forEach(up => {
            allLinks.push({ user: u, prop: up });
          });
        });
        if (allLinks.length === 0) {
          matrixBody.innerHTML = `<tr><td colspan="7" class="py-6 text-center text-slate-400">No user-property links recorded yet.</td></tr>`;
        } else {
          matrixBody.innerHTML = allLinks.map(({ user, prop }) => `
            <tr class="hover:bg-slate-50 dark:hover:bg-slate-900/60">
              <td class="py-3 px-4 font-bold text-[#0A1628] dark:text-white">${user.fullName}</td>
              <td class="py-3 px-4 font-mono text-[#8A6017] dark:text-[#D4AF37]">+91 ${user.mobile}</td>
              <td class="py-3 px-4 font-mono font-bold">#${prop.auctionId}</td>
              <td class="py-3 px-4">
                <div class="font-bold text-[#0A1628] dark:text-white truncate max-w-xs">${prop.title}</div>
                <div class="text-[10px] text-slate-500">${prop.bank || ''}</div>
              </td>
              <td class="py-3 px-4 font-mono font-bold">${prop.priceText || prop.reservePrice}</td>
              <td class="py-3 px-4"><span class="px-2 py-0.5 rounded bg-emerald-100 text-emerald-800 text-[10px] font-mono font-bold">${prop.relationshipType}</span></td>
              <td class="py-3 px-4">
                <button onclick="handleAdminRemoveUserProperty(${user.id}, '${prop.auctionId}')" class="px-2.5 py-1 rounded bg-rose-100 text-rose-700 text-[10px] font-bold cursor-pointer">Remove</button>
              </td>
            </tr>
          `).join('');
        }
      }
      if (window.lucide) window.lucide.createIcons();
    }

    async function adminSwitchToUserView(mobile) {
      try {
        const res = await window.BankAuctionAPI.login(mobile, '');
        if (res && res.success) {
          setAuthenticatedSession(res.token, res.user);
          closeAdminScreen(true);
          filterBySaved();
          showToast(`Now viewing ${res.user.fullName}'s personal property screen`, 'success');
        }
      } catch (err) {
        showToast(err.message || 'Could not switch user view', 'error');
      }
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

    window.addEventListener('hashchange', () => {
      if (window.location.hash === '#/admin') {
        openAdminScreen(false);
      }
    });

    document.addEventListener('DOMContentLoaded', () => {
      initAuthSession();
      if (window.location.pathname.includes('/admin-portal') || window.location.hash === '#/admin') {
        setTimeout(() => openAdminScreen(false), 150);
      }
    });
  </script>"""

    content = content[:start_idx] + new_admin_screen_js + content[end_idx:]

    # Also ensure updateAuthNavbarUI never hides #navAdminPortalBtn so the user can always see the Admin Screen button
    content = content.replace(
        """        if (window.currentAuthUser.isAdmin || window.currentAuthUser.role === 'ADMIN') {
          if (adminBtn) {
            adminBtn.classList.remove('hidden');
            adminBtn.classList.add('flex');
          }
        } else {
          if (adminBtn) {
            adminBtn.classList.add('hidden');
            adminBtn.classList.remove('flex');
          }
        }""",
        """        if (adminBtn) {
          adminBtn.classList.remove('hidden');
          adminBtn.classList.add('flex');
        }"""
    )
    content = content.replace(
        """        if (adminBtn) {
          adminBtn.classList.add('hidden');
          adminBtn.classList.remove('flex');
        }""",
        """        if (adminBtn) {
          adminBtn.classList.remove('hidden');
          adminBtn.classList.add('flex');
        }"""
    )

    INDEX_PATH.write_text(content, encoding="utf-8")
    print("Successfully upgraded Admin Console to a Full-Page Dedicated Admin Screen!")


if __name__ == "__main__":
    main()
