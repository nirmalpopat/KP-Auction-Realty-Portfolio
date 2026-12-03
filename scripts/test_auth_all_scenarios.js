const path = require('path');

let puppeteer;
const candidatePuppeteerPaths = [
  path.resolve(__dirname, 'node_modules/puppeteer-core'),
  path.resolve(__dirname, '../frontend/node_modules/puppeteer-core'),
  'puppeteer-core'
];
for (const p of candidatePuppeteerPaths) {
  try {
    puppeteer = require(p);
    break;
  } catch (e) {}
}
if (!puppeteer) throw new Error('puppeteer-core not found');

const BASE_URL = 'http://localhost:8001/';
const ARTIFACT_DIR = 'C:\\Users\\popat\\.gemini\\antigravity\\brain\\1c6fea01-41a1-443a-afc7-56ae6082c758';

async function runAllAuthScenarios() {
  console.log('================================================================');
  console.log('🧪 COMPREHENSIVE E2E AUTH, PER-USER PORTFOLIO & ADMIN TEST SUITE');
  console.log('================================================================\n');

  const results = [];
  const record = (scenario, passed, info = '') => {
    results.push({ scenario, passed, info });
    console.log(`${passed ? '✅ PASS' : '❌ FAIL'} | ${scenario}${info ? ' — ' + info : ''}`);
    if (!passed) {
      throw new Error(`Scenario Failed: ${scenario} (${info})`);
    }
  };

  const browser = await puppeteer.launch({
    executablePath: 'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    headless: 'new',
    args: ['--no-sandbox', '--disable-setuid-sandbox', '--window-size=1440,900']
  });

  const page = await browser.newPage();
  await page.setViewport({ width: 1440, height: 900 });

  const pageErrors = [];
  page.on('pageerror', err => pageErrors.push(err.message));

  try {
    // -------------------------------------------------------------------------
    // SCENARIO 1: Initial Guest Load & Navbar Controls
    // -------------------------------------------------------------------------
    const resp = await page.goto(BASE_URL, { waitUntil: 'networkidle2', timeout: 30000 });
    await page.evaluate(() => localStorage.clear());
    await page.reload({ waitUntil: 'networkidle2' });
    await new Promise(r => setTimeout(r, 500));

    const guestState = await page.evaluate(() => ({
      mandatoryModalOpen: !document.getElementById('authModal').classList.contains('hidden'),
      closeBtnHidden: document.getElementById('authModalCloseBtn').classList.contains('hidden'),
      loginBtnVisible: !document.getElementById('navAuthLoginBtn').classList.contains('hidden'),
      userChipHidden: document.getElementById('navUserMenuBtn').classList.contains('hidden'),
      adminBtnHiddenForGuest: document.getElementById('navAdminPortalBtn').classList.contains('hidden'),
      totalProps: Array.isArray(allProperties) ? allProperties.length : 0,
      firstThreeIds: (allProperties || []).slice(0, 3).map(p => String(p.auctionId))
    }));

    // Verify guest cannot close mandatory login modal without logging in
    await page.evaluate(() => window.closeAuthModal());
    const stillLocked = await page.evaluate(() => !document.getElementById('authModal').classList.contains('hidden'));

    record(
      'Scenario 1: Mandatory Login Gate Enforced on Load & Admin Button Hidden for Guests',
      resp.status() === 200 && guestState.mandatoryModalOpen && guestState.closeBtnHidden && stillLocked && guestState.adminBtnHiddenForGuest && guestState.totalProps >= 3,
      `HTTP ${resp.status()}, MandatoryModalOpen=${guestState.mandatoryModalOpen}, CloseBtnHidden=${guestState.closeBtnHidden}, AdminBtnHiddenForGuest=${guestState.adminBtnHiddenForGuest}, LockedOnCloseAttempt=${stillLocked}, Catalog=${guestState.totalProps} props`
    );

    const [propA, propB, propC] = guestState.firstThreeIds;
    const randSuffix = String(Math.floor(1000 + Math.random() * 8999));
    const user1Mobile = `971111${randSuffix}`;
    const user2Mobile = `972222${randSuffix}`;

    // -------------------------------------------------------------------------
    // SCENARIO 2: Invalid Mobile Validation & Unregistered Mobile Auto-Switch to Sign Up
    // -------------------------------------------------------------------------
    await page.click('#navAuthLoginBtn');
    await new Promise(r => setTimeout(r, 200));

    // 2a: Short/Invalid mobile number
    await page.evaluate(() => {
      document.getElementById('authLoginMobile').value = '12345';
    });
    await page.click('#authLoginSubmitBtn');
    await new Promise(r => setTimeout(r, 300));
    const invalidAlert = await page.evaluate(() => {
      const el = document.getElementById('authModalAlert');
      return !el.classList.contains('hidden') ? el.textContent.trim() : '';
    });
    record(
      'Scenario 2a: Invalid 5-digit Mobile Rejected Cleanly',
      invalidAlert.toLowerCase().includes('valid 10-digit'),
      invalidAlert
    );

    // 2b: Unregistered 10-digit mobile -> auto-switches to Sign Up tab with mobile pre-filled
    await page.evaluate((mob) => {
      document.getElementById('authLoginMobile').value = mob;
      document.getElementById('authLoginOtp').value = '';
    }, user1Mobile);
    await page.click('#authLoginSubmitBtn');
    await new Promise(r => setTimeout(r, 400));

    const switchedToSignup = await page.evaluate(() => ({
      signupVisible: !document.getElementById('authForm_signup').classList.contains('hidden'),
      prefilledMobile: document.getElementById('authSignupMobile').value,
      alertText: document.getElementById('authModalAlert').textContent.trim()
    }));
    record(
      'Scenario 2b: Unregistered Mobile Auto-Redirects to Sign Up with Pre-filled Mobile',
      switchedToSignup.signupVisible && switchedToSignup.prefilledMobile === user1Mobile,
      `Prefilled=${switchedToSignup.prefilledMobile}, Alert="${switchedToSignup.alertText}"`
    );

    // -------------------------------------------------------------------------
    // SCENARIO 3: User 1 Sign Up (Mobile, First Name, Last Name, Email, DOB, No OTP)
    // -------------------------------------------------------------------------
    await page.evaluate(() => {
      document.getElementById('authSignupFirstName').value = 'Aarav';
      document.getElementById('authSignupLastName').value = 'Mehta';
      document.getElementById('authSignupEmail').value = 'aarav.mehta@example.com';
      document.getElementById('authSignupDob').value = '1991-08-15';
      document.getElementById('authSignupOtp').value = ''; // OTP intentionally blank
    });
    await page.click('#authSignupSubmitBtn');
    await new Promise(r => setTimeout(r, 500));

    const user1Session = await page.evaluate(() => ({
      modalClosed: document.getElementById('authModal').classList.contains('hidden'),
      currentUser: window.currentAuthUser,
      navName: document.getElementById('navUserNameLabel').textContent.trim(),
      navInitials: document.getElementById('navUserInitials').textContent.trim(),
      bannerVisible: !document.getElementById('userPortfolioBanner').classList.contains('hidden'),
      bannerText: document.getElementById('userPortfolioBanner').innerText
    }));

    record(
      'Scenario 3: User 1 Sign Up (Mobile + Email + First/Last Name + DOB, OTP Bypassed)',
      user1Session.modalClosed &&
      user1Session.currentUser &&
      user1Session.currentUser.fullName === 'Aarav Mehta' &&
      user1Session.currentUser.dob === '1991-08-15' &&
      user1Session.navInitials === 'AM' &&
      user1Session.bannerVisible,
      `Logged in as ${user1Session.currentUser.fullName} (${user1Session.currentUser.mobile}), DOB=${user1Session.currentUser.dob}`
    );

    const user1Id = user1Session.currentUser.id;

    // -------------------------------------------------------------------------
    // SCENARIO 3b: User 1 Behavioral Telemetry (Search, Budget Filter, Compare, Property View + Time Spent)
    // -------------------------------------------------------------------------
    await page.evaluate((pIdA, pIdB) => {
      const sInput = document.getElementById('searchInput');
      if (sInput) sInput.value = 'Paldi';
      window.handleSearch('Paldi');
      window.handleDropdownFilter('price', '20to50');
      window.toggleCompareProperty(pIdB);
      window.openPropertyDetail(pIdA);
    }, propA, propB);
    // Spend ~2.2 seconds viewing Property A and let search debounce fire
    await new Promise(r => setTimeout(r, 2200));

    // Verify Normal User Contact Masking & Official Portal Link Hiding while on Property A PDP
    const normalUserCheck = await page.evaluate((pIdA) => {
      window.triggerPdpWhatsApp();
      const offName = document.getElementById('pdpOfficerName') ? document.getElementById('pdpOfficerName').textContent.trim() : '';
      const offPhone = document.getElementById('pdpOfficerPhone') ? document.getElementById('pdpOfficerPhone').textContent.trim() : '';
      const deepAoName = document.getElementById('pdpDeepAoName') ? document.getElementById('pdpDeepAoName').textContent.trim() : '';
      const deepInspMob = document.getElementById('pdpDeepInspMobile') ? document.getElementById('pdpDeepInspMobile').textContent.trim() : '';
      const deepInspHref = document.getElementById('pdpDeepInspMobile') ? document.getElementById('pdpDeepInspMobile').getAttribute('href') : '';
      const sidebarCallHref = document.getElementById('pdpSidebarCallBtn') ? document.getElementById('pdpSidebarCallBtn').getAttribute('href') : '';
      const mobileCallHref = document.getElementById('pdpMobileCallBtn') ? document.getElementById('pdpMobileCallBtn').getAttribute('href') : '';
      const waLabel = document.getElementById('waOfficerLabel') ? document.getElementById('waOfficerLabel').textContent.trim() : '';
      const activeWaPhone = (typeof activeWA !== 'undefined' && activeWA) ? activeWA.phone : '';

      // Official Portal Link Hiding Checks
      const sBidEl = document.getElementById('pdpSidebarBidBtn');
      const topPortalEl = document.getElementById('pdpTopPortalLink');
      const mBidEl = document.getElementById('pdpMobileBidBtn');
      const deepBankEl = document.getElementById('pdpDeepOfficialBankBtn');
      const deepProvEl = document.getElementById('pdpDeepProviderBtn');
      const gazetteEl = document.getElementById('pdpOriginalNoticeBtn');

      const portalLinksHiddenOnPdp =
        (!sBidEl || (sBidEl.classList.contains('hidden') && !sBidEl.getAttribute('href'))) &&
        (!topPortalEl || (topPortalEl.classList.contains('hidden') && !topPortalEl.getAttribute('href'))) &&
        (!mBidEl || (mBidEl.classList.contains('hidden') && !mBidEl.getAttribute('href'))) &&
        (!deepBankEl || (deepBankEl.classList.contains('hidden') && !deepBankEl.getAttribute('href'))) &&
        (!deepProvEl || (deepProvEl.classList.contains('hidden') && !deepProvEl.getAttribute('href'))) &&
        (!gazetteEl || (gazetteEl.classList.contains('hidden') && !gazetteEl.getAttribute('href')));

      window.closeWhatsAppModal();
      window.closePropertyDetail();
      window.handleDropdownFilter('price', 'all');
      const sInput = document.getElementById('searchInput');
      if (sInput) sInput.value = '';
      window.handleSearch('');
      const cardEl = document.getElementById(`prop-card-${pIdA}`) || document.querySelector('.prop-card');
      const cardCallLink = cardEl ? cardEl.querySelector('a[href^="tel:"]') : null;
      const cardCallHref = cardCallLink ? cardCallLink.getAttribute('href') : '';
      const cardPortalLink = cardEl ? cardEl.querySelector('a[title="Visit Official Bank Recovery Portal"]') : null;
      return {
        offName,
        offPhone,
        deepAoName,
        deepInspMob,
        deepInspHref,
        sidebarCallHref,
        mobileCallHref,
        waLabel,
        cardCallHref,
        activeWaPhone,
        portalLinksHiddenOnPdp,
        cardHasPortalLink: Boolean(cardPortalLink)
      };
    }, propA);

    record(
      'Scenario 3c: Normal User Sees ONLY KP Auction Realty (+91 8200859223) & Official Portal Links Are Hidden',
      normalUserCheck.offName === 'KP Auction Realty' &&
      normalUserCheck.offPhone === '+91 8200859223' &&
      normalUserCheck.deepAoName === 'KP Auction Realty' &&
      normalUserCheck.deepInspMob === '+91 8200859223' &&
      normalUserCheck.deepInspHref === 'tel:+918200859223' &&
      normalUserCheck.sidebarCallHref === 'tel:+918200859223' &&
      normalUserCheck.mobileCallHref === 'tel:+918200859223' &&
      normalUserCheck.cardCallHref === 'tel:+918200859223' &&
      normalUserCheck.activeWaPhone === '8200859223' &&
      normalUserCheck.waLabel.includes('8200859223') &&
      normalUserCheck.portalLinksHiddenOnPdp === true &&
      normalUserCheck.cardHasPortalLink === false,
      `Officer="${normalUserCheck.offName}", Phone="${normalUserCheck.offPhone}", PortalLinksHidden=${normalUserCheck.portalLinksHiddenOnPdp}, CardHasPortalLink=${normalUserCheck.cardHasPortalLink}`
    );
    await new Promise(r => setTimeout(r, 500));

    // -------------------------------------------------------------------------
    // SCENARIO 4: User 1 Bookmarks Property A & Views "My Properties" + Profile Edit
    // -------------------------------------------------------------------------
    await page.evaluate(async (pId) => {
      await window.toggleBookmark(pId);
    }, propA);
    await new Promise(r => setTimeout(r, 400));

    await page.click('#navSavedBtn');
    await new Promise(r => setTimeout(r, 300));

    const user1Portfolio = await page.evaluate(() => ({
      savedCountBadge: document.getElementById('navSavedCount').textContent.trim(),
      filteredIds: (filteredProperties || []).map(p => String(p.auctionId)),
      myPropertyIds: window.currentAuthUser ? window.currentAuthUser.myPropertyIds : []
    }));

    record(
      'Scenario 4a: User 1 Saves Property A & Isolates "My Properties" View',
      user1Portfolio.savedCountBadge === '1' &&
      user1Portfolio.filteredIds.length === 1 &&
      user1Portfolio.filteredIds[0] === propA,
      `User 1 sees ${JSON.stringify(user1Portfolio.filteredIds)}`
    );

    // Open Profile Modal & test updating DOB / Name
    await page.click('#navUserMenuBtn');
    await new Promise(r => setTimeout(r, 400));

    const profileModalCheck = await page.evaluate(() => ({
      visible: !document.getElementById('userProfileModal').classList.contains('hidden'),
      propCount: document.getElementById('profileModalPropCount').textContent.trim(),
      dobVal: document.getElementById('profileEditDob').value
    }));
    record(
      'Scenario 4b: User 1 Profile Modal Displays Personal Details & Linked Properties',
      profileModalCheck.visible && profileModalCheck.propCount === '1' && profileModalCheck.dobVal === '1991-08-15',
      `Profile PropCount=${profileModalCheck.propCount}, DOB=${profileModalCheck.dobVal}`
    );

    // Logout User 1
    await page.evaluate(() => window.handleLogout());
    await new Promise(r => setTimeout(r, 300));

    // -------------------------------------------------------------------------
    // SCENARIO 5: User 2 Sign Up & Strict Per-User Property Isolation
    // -------------------------------------------------------------------------
    await page.evaluate((mob) => {
      window.openAuthModal('signup', mob);
      document.getElementById('authSignupFirstName').value = 'Diya';
      document.getElementById('authSignupLastName').value = 'Desai';
      document.getElementById('authSignupEmail').value = 'diya.desai@example.com';
      document.getElementById('authSignupDob').value = '1995-03-20';
    }, user2Mobile);
    await page.click('#authSignupSubmitBtn');
    await new Promise(r => setTimeout(r, 500));

    const user2InitialCheck = await page.evaluate(() => ({
      fullName: window.currentAuthUser ? window.currentAuthUser.fullName : '',
      savedCount: document.getElementById('navSavedCount').textContent.trim(),
      myPropertyIds: window.currentAuthUser ? window.currentAuthUser.myPropertyIds : []
    }));

    record(
      'Scenario 5a: User 2 Starts with Clean Empty Portfolio (Cannot See User 1 Properties)',
      user2InitialCheck.fullName === 'Diya Desai' &&
      user2InitialCheck.savedCount === '0' &&
      user2InitialCheck.myPropertyIds.length === 0,
      `User 2 (${user2InitialCheck.fullName}) initial properties: ${JSON.stringify(user2InitialCheck.myPropertyIds)}`
    );

    // User 2 bookmarks Property B
    await page.evaluate(async (pId) => {
      await window.toggleBookmark(pId);
    }, propB);
    await new Promise(r => setTimeout(r, 400));

    await page.click('#navSavedBtn');
    await new Promise(r => setTimeout(r, 300));

    const user2Portfolio = await page.evaluate(() => ({
      filteredIds: (filteredProperties || []).map(p => String(p.auctionId)),
      myPropertyIds: window.currentAuthUser ? window.currentAuthUser.myPropertyIds : []
    }));

    record(
      'Scenario 5b: User 2 Sees ONLY Property B in "My Properties" (Strict Isolation)',
      user2Portfolio.filteredIds.length === 1 &&
      user2Portfolio.filteredIds[0] === propB &&
      !user2Portfolio.filteredIds.includes(propA),
      `User 2 sees ${JSON.stringify(user2Portfolio.filteredIds)} (Prop A=${propA} excluded)`
    );

    // Logout User 2
    await page.evaluate(() => window.handleLogout());
    await new Promise(r => setTimeout(r, 300));

    // -------------------------------------------------------------------------
    // SCENARIO 6: Existing User 1 Re-Login via Mobile Only (OTP Bypassed)
    // -------------------------------------------------------------------------
    await page.evaluate((mob) => {
      window.openAuthModal('login', mob);
      document.getElementById('authLoginOtp').value = ''; // No OTP code
    }, user1Mobile);
    await page.click('#authLoginSubmitBtn');
    await new Promise(r => setTimeout(r, 500));

    const user1Relogin = await page.evaluate(() => ({
      fullName: window.currentAuthUser ? window.currentAuthUser.fullName : '',
      myPropertyIds: window.currentAuthUser ? window.currentAuthUser.myPropertyIds : [],
      savedCount: document.getElementById('navSavedCount').textContent.trim()
    }));

    record(
      'Scenario 6: Existing User 1 Re-Logins via Mobile (OTP Bypassed) & Restores Own Portfolio',
      user1Relogin.fullName === 'Aarav Mehta' &&
      user1Relogin.myPropertyIds.includes(propA) &&
      !user1Relogin.myPropertyIds.includes(propB) &&
      user1Relogin.savedCount === '1',
      `Restored ${user1Relogin.fullName}'s properties: ${JSON.stringify(user1Relogin.myPropertyIds)}`
    );

    await page.evaluate(() => window.handleLogout());
    await new Promise(r => setTimeout(r, 300));

    // -------------------------------------------------------------------------
    // SCENARIO 7: Security Check — Non-Admin Mobile Rejected on Admin Login Tab
    // -------------------------------------------------------------------------
    await page.evaluate((mob) => {
      window.openAuthModal('admin');
      document.getElementById('authAdminMobile').value = mob;
    }, user1Mobile);
    await page.click('#authAdminSubmitBtn');
    await new Promise(r => setTimeout(r, 400));

    const nonAdminAlert = await page.evaluate(() => {
      const el = document.getElementById('authModalAlert');
      return !el.classList.contains('hidden') ? el.textContent.trim() : '';
    });
    record(
      'Scenario 7: Non-Admin Mobile Blocked from Admin Login (HTTP 403)',
      nonAdminAlert.toLowerCase().includes('not authorized'),
      nonAdminAlert
    );

    // -------------------------------------------------------------------------
    // SCENARIO 8: Valid Admin Login, View All User Details & Assign Property to User 1
    // -------------------------------------------------------------------------
    await page.evaluate(() => {
      document.getElementById('authAdminMobile').value = '9999999999';
      document.getElementById('authAdminOtp').value = '';
    });
    await page.click('#authAdminSubmitBtn');
    await new Promise(r => setTimeout(r, 700));

    const adminDashboardState = await page.evaluate((u1Mob, u2Mob) => {
      const screenOpen = !document.getElementById('adminPortalScreenSection').classList.contains('hidden');
      const catalogHidden = document.getElementById('catalogViewSection').classList.contains('hidden');
      const workspaceVisible = !document.getElementById('adminScreenDashboardWorkspace').classList.contains('hidden');
      const graphsVisible = Boolean(
        document.getElementById('adminChartUserTimeBars') &&
        document.getElementById('adminChartUserTimeBars').innerHTML.length > 50 &&
        document.getElementById('adminChartTopPropertiesBars') &&
        document.getElementById('adminChartTopPropertiesBars').innerHTML.length > 50 &&
        document.getElementById('adminChartActivityDonutAndFunnel') &&
        document.getElementById('adminChartActivityDonutAndFunnel').innerHTML.length > 50 &&
        document.getElementById('adminChartSearchAndBudgetBars') &&
        document.getElementById('adminChartSearchAndBudgetBars').innerHTML.length > 50
      );
      const totalUsers = Number(document.getElementById('adminStatTotalUsers').textContent.trim());
      const usersCache = window.adminAllUsersCache || [];
      const u1 = usersCache.find(u => u.mobile === u1Mob);
      const u2 = usersCache.find(u => u.mobile === u2Mob);
      return { modalOpen: screenOpen && catalogHidden && workspaceVisible && graphsVisible, totalUsers, u1, u2 };
    }, user1Mobile, user2Mobile);

    record(
      'Scenario 8a: Admin Login Opens Admin Console & Displays All User Details + Search/Budget/Compare/Wishlist/Time Telemetry',
      adminDashboardState.modalOpen &&
      adminDashboardState.totalUsers >= 3 &&
      adminDashboardState.u1 &&
      adminDashboardState.u1.email === 'aarav.mehta@example.com' &&
      adminDashboardState.u1.dob === '1991-08-15' &&
      Array.isArray(adminDashboardState.u1.searchHistory) &&
      adminDashboardState.u1.searchHistory.some(s => s.query === 'Paldi') &&
      adminDashboardState.u1.searchHistory.some(s => (s.filterSummary || '').includes('Budget: ₹20L – ₹50L')) &&
      adminDashboardState.u1.searchHistory.some(s => (s.filterSummary || '').includes(`Compare Added: #${propB}`)) &&
      adminDashboardState.u1.searchHistory.some(s => (s.filterSummary || '').includes(`Wishlist Added: #${propA}`)) &&
      Array.isArray(adminDashboardState.u1.viewedProperties) &&
      adminDashboardState.u1.viewedProperties.some(vp => String(vp.auctionId) === propA && vp.totalDurationSeconds >= 2) &&
      adminDashboardState.u1.totalTimeSpentSeconds >= 2 &&
      adminDashboardState.u2 &&
      adminDashboardState.u2.email === 'diya.desai@example.com' &&
      adminDashboardState.u2.dob === '1995-03-20',
      `Total Users=${adminDashboardState.totalUsers}; Aarav Activity=${JSON.stringify((adminDashboardState.u1.searchHistory || []).map(s => s.query || s.filterSummary))}, Viewed=${JSON.stringify((adminDashboardState.u1.viewedProperties || []).map(v => '#' + v.auctionId + ' (' + v.durationFormatted + ')'))}, TotalTime=${adminDashboardState.u1.totalTimeFormatted}`
    );

    // Take screenshot of Admin Dashboard for visual verification
    await page.screenshot({ path: path.join(ARTIFACT_DIR, 'admin_console_verified.png') });

    // Admin assigns Property C to User 1
    await page.evaluate(async (uId, pId) => {
      const sel = document.getElementById(`adminAssignPropSelect_${uId}`);
      const rel = document.getElementById(`adminAssignRelSelect_${uId}`);
      if (sel) sel.value = pId;
      if (rel) rel.value = 'ASSIGNED';
      await window.handleAdminAssignProperty(uId);
    }, user1Id, propC);
    await new Promise(r => setTimeout(r, 600));

    const afterAssignCheck = await page.evaluate((u1Mob) => {
      const u1 = (window.adminAllUsersCache || []).find(u => u.mobile === u1Mob);
      return u1 ? u1.myPropertyIds : [];
    }, user1Mobile);

    record(
      'Scenario 8b: Admin Assigns Property C to User 1 via Admin Console',
      afterAssignCheck.includes(propA) && afterAssignCheck.includes(propC),
      `User 1 now has properties: ${JSON.stringify(afterAssignCheck)}`
    );

    // Verify Admin sees real Bank Officer Name, Phone Number, AND Official Bank Portal Links
    const adminContactCheck = await page.evaluate((pIdA) => {
      window.closeAdminScreen(false);
      window.openPropertyDetail(pIdA, false);
      window.triggerPdpWhatsApp();
      const p = ((typeof allProperties !== 'undefined' ? allProperties : []) || []).find(item => String(item.auctionId) === String(pIdA)) || {};
      const expectedRawPhone = window.extractRawOfficerPhone(p);
      const offName = document.getElementById('pdpOfficerName') ? document.getElementById('pdpOfficerName').textContent.trim() : '';
      const offPhone = document.getElementById('pdpOfficerPhone') ? document.getElementById('pdpOfficerPhone').textContent.trim() : '';
      const deepAoName = document.getElementById('pdpDeepAoName') ? document.getElementById('pdpDeepAoName').textContent.trim() : '';
      const sidebarCallHref = document.getElementById('pdpSidebarCallBtn') ? document.getElementById('pdpSidebarCallBtn').getAttribute('href') : '';
      const waLabel = document.getElementById('waOfficerLabel') ? document.getElementById('waOfficerLabel').textContent.trim() : '';
      const sBidEl = document.getElementById('pdpSidebarBidBtn');
      const deepBankEl = document.getElementById('pdpDeepOfficialBankBtn');
      const portalLinksVisibleForAdmin =
        Boolean(sBidEl && !sBidEl.classList.contains('hidden') && sBidEl.getAttribute('href')) &&
        Boolean(deepBankEl && !deepBankEl.classList.contains('hidden') && deepBankEl.getAttribute('href'));
      const sBidHref = sBidEl ? sBidEl.getAttribute('href') : '';
      window.closeWhatsAppModal();
      window.closePropertyDetail(false);
      return {
        expectedRawPhone,
        offName,
        offPhone,
        deepAoName,
        sidebarCallHref,
        waLabel,
        portalLinksVisibleForAdmin,
        sBidHref
      };
    }, propA);

    record(
      'Scenario 8c: Admin Sees Real Bank Officer Contact AND Official Bank Portal Links',
      adminContactCheck.offName !== 'KP Auction Realty' &&
      adminContactCheck.deepAoName !== 'KP Auction Realty' &&
      adminContactCheck.offPhone.includes(adminContactCheck.expectedRawPhone) &&
      adminContactCheck.sidebarCallHref.includes(adminContactCheck.expectedRawPhone) &&
      adminContactCheck.waLabel.includes('Bank Officer:') &&
      adminContactCheck.portalLinksVisibleForAdmin === true,
      `Admin sees: Officer="${adminContactCheck.offName}", Phone="${adminContactCheck.offPhone}", PortalBtnVisible=${adminContactCheck.portalLinksVisibleForAdmin} (${adminContactCheck.sBidHref})`
    );

    // -------------------------------------------------------------------------
    // SCENARIO 9: User 1 Logs Back In & Sees Admin-Assigned Property C + Own Property A
    // -------------------------------------------------------------------------
    await page.evaluate(() => window.handleLogout());
    await new Promise(r => setTimeout(r, 300));

    await page.evaluate((mob) => {
      window.openAuthModal('login', mob);
    }, user1Mobile);
    await page.click('#authLoginSubmitBtn');
    await new Promise(r => setTimeout(r, 500));

    await page.click('#navSavedBtn');
    await new Promise(r => setTimeout(r, 300));

    const finalUser1Check = await page.evaluate(() => ({
      myPropertyIds: window.currentAuthUser ? window.currentAuthUser.myPropertyIds : [],
      filteredIds: (filteredProperties || []).map(p => String(p.auctionId)),
      savedCount: document.getElementById('navSavedCount').textContent.trim()
    }));

    record(
      'Scenario 9: User 1 Logs In & Sees Both Shortlisted (Prop A) and Admin-Assigned (Prop C) Properties',
      finalUser1Check.savedCount === '2' &&
      finalUser1Check.filteredIds.includes(propA) &&
      finalUser1Check.filteredIds.includes(propC) &&
      !finalUser1Check.filteredIds.includes(propB),
      `User 1 My Properties=${JSON.stringify(finalUser1Check.filteredIds)}`
    );

    record(
      'Scenario 10: Zero Unhandled JavaScript Page Errors Across Entire E2E Flow',
      pageErrors.length === 0,
      `Console/Page errors: ${pageErrors.length}`
    );

    console.log('\n================================================================');
    console.log(`🎉 ALL ${results.length}/${results.length} E2E SCENARIOS PASSED PERFECTLY!`);
    console.log('================================================================');
  } finally {
    await browser.close();
  }
}

runAllAuthScenarios().catch(err => {
  console.error('\n❌ E2E TEST SUITE FAILED:', err.message);
  process.exit(1);
});
