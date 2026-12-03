from pathlib import Path

INDEX_PATH = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")


def main():
    content = INDEX_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")

    # 1. Add ID to authModal close button so it is hidden when mandatory login is active
    old_close_btn = '<button onclick="closeAuthModal()" class="p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 transition cursor-pointer">'
    new_close_btn = '<button id="authModalCloseBtn" onclick="closeAuthModal()" class="hidden p-1.5 rounded-lg text-slate-300 hover:text-white hover:bg-white/10 transition cursor-pointer">'
    if old_close_btn in content:
        content = content.replace(old_close_btn, new_close_btn, 1)

    # 2. Add 4th tab button ("4. Live Activity & Search Feed") & panel in #adminPortalScreenSection
    old_admin_tabs = """            <button id="adminMainTab_assignments" onclick="switchAdminScreenTab('assignments')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="link" class="w-4 h-4 text-[#8A6017]"></i>
              <span>3. Property Assignments Matrix</span>
            </button>
          </div>"""

    new_admin_tabs = """            <button id="adminMainTab_assignments" onclick="switchAdminScreenTab('assignments')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="link" class="w-4 h-4 text-[#8A6017]"></i>
              <span>3. Property Assignments Matrix</span>
            </button>
            <button id="adminMainTab_activity" onclick="switchAdminScreenTab('activity')" class="px-4 py-2 rounded-xl text-xs font-bold bg-[#FAF8F5] dark:bg-slate-800 text-[#0A1628] dark:text-slate-200 border border-[#E2DACB] dark:border-white/10 hover:border-[#C59235] flex items-center gap-2 cursor-pointer transition">
              <i data-lucide="activity" class="w-4 h-4 text-emerald-600"></i>
              <span>4. Live Search &amp; View Activity Log</span>
            </button>
          </div>"""

    assert old_admin_tabs in content, "old_admin_tabs not found"
    content = content.replace(old_admin_tabs, new_admin_tabs, 1)

    # Add Activity Feed panel after #adminTabView_assignments
    old_assignments_panel_end = """              <tbody id="adminAssignmentsMatrixBody" class="divide-y divide-slate-200 dark:divide-white/10 text-xs">
                <!-- Populated dynamically -->
              </tbody>
            </table>
          </div>
        </div>"""

    new_assignments_and_activity_panels = """              <tbody id="adminAssignmentsMatrixBody" class="divide-y divide-slate-200 dark:divide-white/10 text-xs">
                <!-- Populated dynamically -->
              </tbody>
            </table>
          </div>
        </div>

        <!-- TAB PANEL 4: LIVE USER SEARCH, VIEW & TIME TELEMETRY FEED -->
        <div id="adminTabView_activity" class="hidden space-y-4">
          <div class="light-panel rounded-2xl p-4 overflow-x-auto">
            <h3 class="text-sm font-black text-[#0A1628] dark:text-white mb-3">Chronological User Search Queries, Viewed Properties &amp; Time Spent</h3>
            <table class="w-full text-left border-collapse">
              <thead>
                <tr class="bg-[#0A1628] text-[#F5EBD6] text-[11px] font-bold uppercase tracking-wider">
                  <th class="py-3 px-4">Time</th>
                  <th class="py-3 px-4">User Name &amp; Mobile</th>
                  <th class="py-3 px-4">Event Type</th>
                  <th class="py-3 px-4">What They Searched / Which Property Viewed</th>
                  <th class="py-3 px-4">Time Spent</th>
                </tr>
              </thead>
              <tbody id="adminGlobalActivityFeedBody" class="divide-y divide-slate-200 dark:divide-white/10 text-xs">
                <!-- Populated dynamically -->
              </tbody>
            </table>
          </div>
        </div>"""

    assert old_assignments_panel_end in content, "old_assignments_panel_end not found"
    content = content.replace(old_assignments_panel_end, new_assignments_and_activity_panels, 1)

    # Update Master User Directory Table headers to include Time Spent, Searches, and Viewed Properties
    old_table_head = """                  <th class="py-3.5 px-4">Role</th>
                  <th class="py-3.5 px-4">User's Properties</th>
                  <th class="py-3.5 px-4">Actions</th>"""
    new_table_head = """                  <th class="py-3.5 px-4">Time Spent</th>
                  <th class="py-3.5 px-4">What They Searched</th>
                  <th class="py-3.5 px-4">Properties Viewed &amp; Time</th>
                  <th class="py-3.5 px-4">Saved / Assigned</th>
                  <th class="py-3.5 px-4">Actions</th>"""
    if old_table_head in content:
        content = content.replace(old_table_head, new_table_head, 1)

    # 3. Replace the Auth, Telemetry & Admin Screen script block with the upgraded mandatory login + full telemetry engine
    script_start_marker = "  <script>\n    // =========================================================================\n    // USER AUTHENTICATION, PER-USER PORTFOLIO & ADMIN CONSOLE ENGINE"
    script_end_marker = "  <!-- SYSTEM TOAST NOTIFICATIONS -->"
    assert script_start_marker in content and script_end_marker in content, "script markers not found"

    s_idx = content.index(script_start_marker)
    e_idx = content.index(script_end_marker)

    upgraded_script = """  <script>
    // =========================================================================
    // MANDATORY USER AUTHENTICATION, BEHAVIORAL TELEMETRY & ADMIN SCREEN ENGINE
    // =========================================================================
    window.currentAuthUser = null;
    window.currentAuthToken = '';
    window.adminAllUsersCache = [];
    window.adminGlobalActivityCache = [];
    window.currentAdminTab = 'users';

    // Telemetry Timers
    window.currentViewedAuctionId = null;
    window.currentPropertyLastTickMs = null;
    window.searchTelemetryDebounce = null;
    window.sessionHeartbeatInterval = null;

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
            // Token invalid -> enforce mandatory login
            setAuthenticatedSession('', null);
            enforceMandatoryLoginGate();
          });
        } else {
          updateAuthNavbarUI();
          enforceMandatoryLoginGate();
        }
      } catch (e) {
        console.error('Auth session init error:', e);
        enforceMandatoryLoginGate();
      }
      startTelemetryEngine();
    }

    function enforceMandatoryLoginGate() {
      // Do not block if the user is on the dedicated Admin Screen login gate
      const isOnAdminRoute = window.location.pathname.includes('/admin-portal') || window.location.hash === '#/admin';
      if (isOnAdminRoute) return;
      if (!window.currentAuthUser) {
        openAuthModal('login');
        showAuthAlert('🔒 Mandatory Login: Please login or sign up with your Mobile Number to browse properties.', 'info');
      }
    }

    function setAuthenticatedSession(token, userObj) {
      flushCurrentPropertyTimeSpent();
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
      const closeBtn = document.getElementById('authModalCloseBtn');

      if (adminBtn) {
        adminBtn.classList.remove('hidden');
        adminBtn.classList.add('flex');
      }

      if (window.currentAuthUser) {
        if (closeBtn) closeBtn.classList.remove('hidden');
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
      } else {
        if (closeBtn) closeBtn.classList.add('hidden');
        if (loginBtn) loginBtn.classList.remove('hidden');
        if (userBtn) {
          userBtn.classList.add('hidden');
          userBtn.classList.remove('flex');
        }
      }
      if (window.lucide) window.lucide.createIcons();
    }

    // =========================================================================
    // REAL-TIME BEHAVIORAL TELEMETRY ENGINE (SEARCHES, VIEWS, TIME SPENT)
    // =========================================================================
    async function trackUserActivity(payload) {
      if (!window.currentAuthUser || !window.BankAuctionAPI) return;
      try {
        const res = await window.BankAuctionAPI.trackActivity(payload);
        if (res && res.totalTimeFormatted && window.currentAuthUser) {
          window.currentAuthUser.totalTimeSpentSeconds = res.totalTimeSpentSeconds;
          window.currentAuthUser.totalTimeFormatted = res.totalTimeFormatted;
        }
      } catch (e) {}
    }

    function flushCurrentPropertyTimeSpent() {
      if (window.currentViewedAuctionId && window.currentPropertyLastTickMs && window.currentAuthUser) {
        const elapsedSec = Math.round((Date.now() - window.currentPropertyLastTickMs) / 1000);
        window.currentPropertyLastTickMs = Date.now();
        if (elapsedSec >= 1) {
          trackUserActivity({
            activityType: 'PROPERTY_TIME',
            auctionId: window.currentViewedAuctionId,
            durationSeconds: elapsedSec
          });
        }
      }
    }

    function startTelemetryEngine() {
      // 1. Hook into openPropertyDetail and closePropertyDetail to record exact properties viewed & time spent
      const origOpenPdp = window.openPropertyDetail;
      if (typeof origOpenPdp === 'function' && !origOpenPdp._telemetryWrapped) {
        const wrappedOpen = function(auctionId, updateHistory = true) {
          if (!window.currentAuthUser) {
            enforceMandatoryLoginGate();
            return;
          }
          flushCurrentPropertyTimeSpent();
          window.currentViewedAuctionId = String(auctionId);
          window.currentPropertyLastTickMs = Date.now();
          trackUserActivity({
            activityType: 'PROPERTY_VIEW',
            auctionId: String(auctionId),
            actionLabel: 'Opened Property Dossier'
          });
          return origOpenPdp.apply(this, arguments);
        };
        wrappedOpen._telemetryWrapped = true;
        window.openPropertyDetail = wrappedOpen;
      }

      const origClosePdp = window.closePropertyDetail;
      if (typeof origClosePdp === 'function' && !origClosePdp._telemetryWrapped) {
        const wrappedClose = function(updateHistory = true) {
          flushCurrentPropertyTimeSpent();
          window.currentViewedAuctionId = null;
          window.currentPropertyLastTickMs = null;
          return origClosePdp.apply(this, arguments);
        };
        wrappedClose._telemetryWrapped = true;
        window.closePropertyDetail = wrappedClose;
      }

      // 2. Hook into handleSearch to record what the user searches
      const origHandleSearch = window.handleSearch;
      if (typeof origHandleSearch === 'function' && !origHandleSearch._telemetryWrapped) {
        const wrappedSearch = function(val) {
          origHandleSearch.apply(this, arguments);
          clearTimeout(window.searchTelemetryDebounce);
          const cleanVal = (val || '').trim();
          if (cleanVal.length >= 2 && window.currentAuthUser) {
            window.searchTelemetryDebounce = setTimeout(() => {
              trackUserActivity({
                activityType: 'SEARCH',
                searchQuery: cleanVal,
                metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
              });
            }, 600);
          }
        };
        wrappedSearch._telemetryWrapped = true;
        window.handleSearch = wrappedSearch;
      }

      // 3. Hook into setFilter & handleDropdownFilter to record filter actions
      const origSetFilter = window.setFilter;
      if (typeof origSetFilter === 'function' && !origSetFilter._telemetryWrapped) {
        const wrappedFilter = function(filterKey) {
          const res = origSetFilter.apply(this, arguments);
          if (window.currentAuthUser && filterKey && filterKey !== 'all') {
            trackUserActivity({
              activityType: 'FILTER',
              filterSummary: `Quick Filter: ${filterKey}`,
              metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
            });
          }
          return res;
        };
        wrappedFilter._telemetryWrapped = true;
        window.setFilter = wrappedFilter;
      }

      const origDropdownFilter = window.handleDropdownFilter;
      if (typeof origDropdownFilter === 'function' && !origDropdownFilter._telemetryWrapped) {
        const wrappedDropdown = function(type, val) {
          const res = origDropdownFilter.apply(this, arguments);
          if (window.currentAuthUser && val && val !== 'all') {
            trackUserActivity({
              activityType: 'FILTER',
              filterSummary: `${type.toUpperCase()}: ${val}`,
              metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
            });
          }
          return res;
        };
        wrappedDropdown._telemetryWrapped = true;
        window.handleDropdownFilter = wrappedDropdown;
      }

      // 4. Periodic 10-second active time heartbeat (accumulates total platform time & active property view time)
      if (!window.sessionHeartbeatInterval) {
        window.sessionHeartbeatInterval = setInterval(() => {
          if (document.hidden || !window.currentAuthUser) return;
          if (window.currentViewedAuctionId && window.currentPropertyLastTickMs) {
            flushCurrentPropertyTimeSpent();
          } else {
            trackUserActivity({
              activityType: 'HEARTBEAT',
              durationSeconds: 10
            });
          }
        }, 10000);
      }

      window.addEventListener('beforeunload', () => {
        flushCurrentPropertyTimeSpent();
      });
    }

    // =========================================================================
    // AUTH MODAL HANDLERS
    // =========================================================================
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
      updateAuthNavbarUI();
      if (window.lucide) window.lucide.createIcons({ root: modal });
    }

    function closeAuthModal() {
      if (!window.currentAuthUser) {
        const isOnAdminRoute = !document.getElementById('adminPortalScreenSection').classList.contains('hidden');
        if (!isOnAdminRoute) {
          showAuthAlert('🔒 Please login or sign up with your Mobile Number to continue.', 'info');
          return;
        }
      }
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
          document.getElementById('authModal').classList.add('hidden');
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
          document.getElementById('authModal').classList.add('hidden');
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
          document.getElementById('authModal').classList.add('hidden');
          showToast('Admin Console authenticated!', 'success');
          openAdminScreen(true);
        }
      } catch (err) {
        showAuthAlert(err.message || 'Admin login failed.', 'error');
      }
    }

    function handleLogout() {
      const prevName = window.currentAuthUser ? window.currentAuthUser.fullName : 'User';
      setAuthenticatedSession('', null);
      closeUserProfileModal();
      closeAdminScreen(true);
      if (activeFilter === 'saved') {
        setFilter('all');
      }
      showToast(`Logged out (${prevName})`, 'info');
      enforceMandatoryLoginGate();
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
        const timeBadge = u.totalTimeFormatted ? `<span class="px-2 py-0.5 rounded bg-emerald-500/20 text-emerald-300 border border-emerald-400/30 text-[10px] font-mono">⏱️ Active: ${u.totalTimeFormatted}</span>` : '';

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
                ${timeBadge}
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
              <button onclick="openAdminScreen()" class="px-3 py-1.5 rounded-xl bg-gradient-to-r from-[#C59235] to-[#D4AF37] text-[#0A1628] text-xs font-black transition cursor-pointer">Admin Screen</button>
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
      flushCurrentPropertyTimeSpent();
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
      document.getElementById('profileModalMobileSub').textContent = `+91 ${u.mobile} · Active Time: ${u.totalTimeFormatted || '0s'}`;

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
    // FULL-PAGE DEDICATED ADMIN SCREEN ENGINE
    // =========================================================================
    async function openAdminScreen(updateHash = true) {
      flushCurrentPropertyTimeSpent();
      const authModal = document.getElementById('authModal');
      if (authModal) authModal.classList.add('hidden');
      closeUserProfileModal();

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
      if (!window.currentAuthUser) {
        enforceMandatoryLoginGate();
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
      ['users', 'table', 'assignments', 'activity'].forEach(t => {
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
        container.innerHTML = `<div class="p-8 text-center text-xs text-slate-500 font-semibold">Loading registered users, search queries, viewed properties &amp; time spent...</div>`;
      }
      try {
        const res = await window.BankAuctionAPI.getAdminUsers();
        if (res && res.success) {
          window.adminAllUsersCache = res.users || [];
          window.adminGlobalActivityCache = res.globalActivityFeed || [];
          const sum = res.summary || {};
          const elTotal = document.getElementById('adminStatTotalUsers');
          const elInv = document.getElementById('adminStatInvestors');
          const elAdm = document.getElementById('adminStatAdmins');
          const elProps = document.getElementById('adminStatLinkedProps');
          if (elTotal) elTotal.textContent = String(sum.totalUsers || 0);
          if (elInv) elInv.textContent = String(sum.totalInvestors || 0);
          if (elAdm) elAdm.textContent = String(sum.totalAdmins || 0);
          if (elProps) elProps.textContent = `${sum.totalPropertyViews || 0} Views / ${sum.totalUserProperties || 0} Saved`;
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
      const activityBody = document.getElementById('adminGlobalActivityFeedBody');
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

      // 1. Render Detailed User Cards (with Search History, Viewed Properties + Time Spent, and Saved Portfolio)
      if (users.length === 0) {
        container.innerHTML = `<div class="light-panel p-8 rounded-2xl text-center text-xs text-slate-500">No matching registered users found.</div>`;
      } else {
        container.innerHTML = users.map(u => {
          const userProps = Array.isArray(u.userProperties) ? u.userProperties : [];
          const searchHist = Array.isArray(u.searchHistory) ? u.searchHistory : [];
          const viewedProps = Array.isArray(u.viewedProperties) ? u.viewedProperties : [];
          const joinedDate = u.createdAt ? new Date(u.createdAt).toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' }) : '—';
          const lastLogin = u.lastLoginAt ? new Date(u.lastLoginAt).toLocaleString('en-IN', { day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit' }) : '—';

          // A. What They Searched & Filtered HTML
          const searchesHtml = searchHist.length === 0
            ? `<span class="text-xs text-slate-400 italic">No searches or filters recorded yet.</span>`
            : `<div class="flex flex-wrap gap-1.5 mt-1.5">` + searchHist.slice(0, 15).map(s => {
                const label = s.query ? `🔍 "${s.query}"` : `⚡ ${s.filterSummary}`;
                const countStr = s.resultsCount !== undefined && s.resultsCount !== null ? ` (${s.resultsCount})` : '';
                return `<span class="px-2.5 py-1 rounded-lg bg-amber-50 dark:bg-slate-800 border border-[#C59235]/40 text-[#0A1628] dark:text-[#F5EBD6] text-[11px] font-semibold">${label}<span class="text-[10px] font-mono text-[#8A6017] dark:text-[#D4AF37]">${countStr}</span></span>`;
              }).join('') + `</div>`;

          // B. Which Properties They Viewed & How Much Time They Spent HTML
          const viewedHtml = viewedProps.length === 0
            ? `<div class="text-xs text-slate-400 italic py-1">Has not opened any property detail dossier yet.</div>`
            : `<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 mt-1.5">` + viewedProps.map(vp => `
                <div class="p-3 rounded-xl bg-blue-50/50 dark:bg-slate-900 border border-blue-200/80 dark:border-white/10 flex items-center justify-between gap-2">
                  <div class="min-w-0">
                    <div class="flex flex-wrap items-center gap-1.5">
                      <span class="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded bg-[#0A1628] text-[#D4AF37]">#${vp.auctionId}</span>
                      <span class="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-blue-100 text-blue-800">👁️ ${vp.viewCount}x Viewed</span>
                      <span class="text-[10px] font-mono font-bold px-1.5 py-0.5 rounded bg-emerald-100 text-emerald-800">⏱️ Spent: ${vp.durationFormatted || '0s'}</span>
                    </div>
                    <div class="text-xs font-bold text-[#0A1628] dark:text-white truncate mt-1">${vp.title}</div>
                    <div class="text-[10px] text-slate-500 truncate">${vp.bank || ''} · ${vp.priceText || ''}</div>
                  </div>
                  <button onclick="closeAdminScreen(); openPropertyDetail('${vp.auctionId}');" class="px-2.5 py-1 rounded-lg bg-[#0A1628] text-white text-[10px] font-bold cursor-pointer flex-shrink-0">Open</button>
                </div>
              `).join('') + `</div>`;

          // C. Saved / Assigned Portfolio HTML
          const propsHtml = userProps.length === 0
            ? `<div class="text-xs text-slate-400 italic py-1">No properties shortlisted or assigned yet.</div>`
            : `<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-2.5 mt-1.5">` + userProps.map(up => `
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
                      <span class="px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-300 text-[10px] font-mono font-bold">⏱️ Total Time Spent: ${u.totalTimeFormatted || '0s'}</span>
                      <span class="px-2.5 py-0.5 rounded-full bg-blue-100 text-blue-800 text-[10px] font-mono font-bold">👁️ ${viewedProps.length} Viewed</span>
                      <span class="px-2.5 py-0.5 rounded-full bg-[#C59235]/20 text-[#8A6017] dark:text-[#D4AF37] text-[10px] font-mono font-bold">❤️ ${userProps.length} Saved</span>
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

              <!-- 1. What This User Searched & Filtered -->
              <div class="p-3 rounded-xl bg-slate-50/80 dark:bg-slate-900/60 border border-slate-200/70 dark:border-white/5">
                <div class="text-[11px] font-black uppercase tracking-wider text-[#0A1628] dark:text-[#F5EBD6]">
                  🔍 What ${u.firstName} Searched &amp; Filtered (${searchHist.length})
                </div>
                ${searchesHtml}
              </div>

              <!-- 2. Which Properties This User Viewed & Time Spent per Property -->
              <div>
                <div class="text-[11px] font-black uppercase tracking-wider text-blue-800 dark:text-blue-300">
                  👁️ Properties Viewed by ${u.firstName} &amp; Time Spent (${viewedProps.length})
                </div>
                ${viewedHtml}
              </div>

              <!-- 3. User's Saved / Assigned Properties -->
              <div>
                <div class="text-[11px] font-black uppercase tracking-wider text-[#8A6017] dark:text-[#D4AF37]">
                  ❤️ ${u.fullName}'s Saved &amp; Assigned Portfolio (${userProps.length})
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
          const searchHist = Array.isArray(u.searchHistory) ? u.searchHistory : [];
          const viewedProps = Array.isArray(u.viewedProperties) ? u.viewedProperties : [];
          return `
            <tr class="hover:bg-slate-50 dark:hover:bg-slate-900/60 transition">
              <td class="py-3 px-4 font-mono font-bold text-slate-500">#${u.id}</td>
              <td class="py-3 px-4 font-black text-[#0A1628] dark:text-white">${u.firstName} ${u.lastName || ''}</td>
              <td class="py-3 px-4 font-mono font-bold text-[#8A6017] dark:text-[#D4AF37]">+91 ${u.mobile}</td>
              <td class="py-3 px-4 text-slate-600 dark:text-slate-300">${u.email || '—'}</td>
              <td class="py-3 px-4 font-mono text-slate-600 dark:text-slate-300">${u.dob || '—'}</td>
              <td class="py-3 px-4">
                <span class="px-2 py-0.5 rounded-full text-[10px] font-mono font-bold bg-emerald-100 text-emerald-800">⏱️ ${u.totalTimeFormatted || '0s'}</span>
              </td>
              <td class="py-3 px-4">
                <div class="text-xs font-bold text-[#0A1628] dark:text-white">${searchHist.length} Searches</div>
                <div class="text-[10px] text-slate-500 truncate max-w-[180px]">${searchHist.map(s => s.query || s.filterSummary).join(', ') || 'None'}</div>
              </td>
              <td class="py-3 px-4">
                <div class="text-xs font-bold text-blue-700 dark:text-blue-300">${viewedProps.length} Viewed</div>
                <div class="text-[10px] text-slate-500 truncate max-w-[200px]">${viewedProps.map(v => '#' + v.auctionId + ' (' + v.durationFormatted + ')').join(', ') || 'None'}</div>
              </td>
              <td class="py-3 px-4">
                <span class="font-mono font-bold text-[#0A1628] dark:text-white">${userProps.length} Saved</span>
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

      // 4. Render Live Global Activity Feed Table
      if (activityBody) {
        const feed = window.adminGlobalActivityCache || [];
        if (feed.length === 0) {
          activityBody.innerHTML = `<tr><td colspan="5" class="py-6 text-center text-slate-400">No search or property view activity recorded yet.</td></tr>`;
        } else {
          activityBody.innerHTML = feed.map(act => {
            const ts = act.timestamp ? new Date(act.timestamp).toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit', second: '2-digit' }) : '—';
            let detailHtml = '';
            if (act.activityType === 'SEARCH') {
              detailHtml = `<span class="font-bold text-[#8A6017]">Searched: "${act.searchQuery}"</span>`;
            } else if (act.activityType === 'FILTER') {
              detailHtml = `<span class="font-semibold text-amber-700">${act.filterSummary}</span>`;
            } else if (act.auctionId) {
              detailHtml = `<span class="font-mono font-bold text-[#0A1628] dark:text-[#D4AF37]">#${act.auctionId}</span> — ${act.propertyTitle || ''}`;
            } else {
              detailHtml = act.actionLabel || act.activityType;
            }
            return `
              <tr class="hover:bg-slate-50 dark:hover:bg-slate-900/60">
                <td class="py-2.5 px-4 font-mono text-[11px] text-slate-500">${ts}</td>
                <td class="py-2.5 px-4">
                  <div class="font-bold text-[#0A1628] dark:text-white">${act.userFullName}</div>
                  <div class="font-mono text-[10px] text-[#8A6017]">+91 ${act.userMobile}</div>
                </td>
                <td class="py-2.5 px-4">
                  <span class="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-[#0A1628] dark:text-slate-200">${act.activityType}</span>
                </td>
                <td class="py-2.5 px-4">${detailHtml}</td>
                <td class="py-2.5 px-4 font-mono font-bold text-emerald-700">${act.durationSeconds > 0 ? act.durationFormatted : '—'}</td>
              </tr>
            `;
          }).join('');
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
  </script>

"""

    content = content[:s_idx] + upgraded_script + content[e_idx:]
    INDEX_PATH.write_text(content, encoding="utf-8")
    print("Successfully integrated Mandatory Login Gate + Real-Time Search/View/Time Telemetry into index.html!")


if __name__ == "__main__":
    main()
