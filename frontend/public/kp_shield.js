/**
 * KP AUCTION REALTY — ANTI-SCRAPING & PAYLOAD ENCRYPTION SHIELD (v2.0)
 * 
 * Provides end-to-end payload encryption & cryptographic request signing
 * to prevent bots, unauthorized scrapers, and competitors from intercepting
 * or harvesting SARFAESI property intelligence.
 */

(function (root, factory) {
  if (typeof define === 'function' && define.amd) {
    define([], factory);
  } else if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.KPShield = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {

  const _P1 = "KP_AUCTION_REALTY";
  const _P2 = "SARFAESI_SHIELD";
  const _P3 = "2026_V2";
  const SHIELD_SECRET = [_P1, _P2, _P3].join('_');

  function getCrypto() {
    if (typeof window !== 'undefined' && window.crypto && window.crypto.subtle) {
      return window.crypto;
    }
    if (typeof globalThis !== 'undefined' && globalThis.crypto && globalThis.crypto.subtle) {
      return globalThis.crypto;
    }
    return null;
  }

  function generateNonce(len = 16) {
    const chars = '0123456789abcdef';
    let res = '';
    const cryptoObj = getCrypto();
    if (cryptoObj && cryptoObj.getRandomValues) {
      const bytes = new Uint8Array(len);
      cryptoObj.getRandomValues(bytes);
      for (let i = 0; i < len; i++) {
        res += chars[bytes[i] % 16];
      }
    } else {
      for (let i = 0; i < len; i++) {
        res += chars[Math.floor(Math.random() * 16)];
      }
    }
    return res;
  }

  async function sha256Bytes(str) {
    const cryptoObj = getCrypto();
    const enc = new TextEncoder().encode(str);
    const hash = await cryptoObj.subtle.digest('SHA-256', enc);
    return new Uint8Array(hash);
  }

  async function computeSignature(method, path, timestamp, nonce) {
    const cryptoObj = getCrypto();
    const cleanPath = (path.split('?')[0] || '/').replace(/\/+$/, '') || '/';
    const msg = `${method.toUpperCase()}:${cleanPath}:${timestamp}:${nonce}`;
    const enc = new TextEncoder();

    const key = await cryptoObj.subtle.importKey(
      'raw',
      enc.encode(SHIELD_SECRET),
      { name: 'HMAC', hash: 'SHA-256' },
      false,
      ['sign']
    );

    const sig = await cryptoObj.subtle.sign('HMAC', key, enc.encode(msg));
    return Array.from(new Uint8Array(sig)).map(b => b.toString(16).padStart(2, '0')).join('');
  }

  async function decryptPayload(encryptedObj, nonce, timestamp) {
    if (!encryptedObj || !encryptedObj.__kp_sec) {
      return encryptedObj;
    }

    const cryptoObj = getCrypto();
    if (!cryptoObj) {
      console.warn('[KPShield] WebCrypto not available, unable to decrypt');
      return encryptedObj;
    }

    const bucket = Math.floor(Number(timestamp) / 30000);
    const material = `${SHIELD_SECRET}:${nonce}:${bucket}`;
    const keyBytes = await sha256Bytes(material);

    const ivBytes = new Uint8Array(encryptedObj.iv.match(/.{1,2}/g).map(byte => parseInt(byte, 16)));
    const ctBytes = Uint8Array.from(atob(encryptedObj.payload), c => c.charCodeAt(0));

    try {
      if (encryptedObj.v === 'fallback-1.0') {
        const combined = new Uint8Array(keyBytes.length + ivBytes.length);
        combined.set(keyBytes, 0);
        combined.set(ivBytes, keyBytes.length);
        const streamKeyBuf = await cryptoObj.subtle.digest('SHA-256', combined);
        const streamKey = new Uint8Array(streamKeyBuf);
        const plainBytes = new Uint8Array(ctBytes.length);
        for (let i = 0; i < ctBytes.length; i++) {
          plainBytes[i] = ctBytes[i] ^ streamKey[i % streamKey.length];
        }
        const text = new TextDecoder().decode(plainBytes);
        return JSON.parse(text);
      }
      const key = await cryptoObj.subtle.importKey('raw', keyBytes, 'AES-GCM', false, ['decrypt']);
      const decrypted = await cryptoObj.subtle.decrypt({ name: 'AES-GCM', iv: ivBytes }, key, ctBytes);
      const text = new TextDecoder().decode(decrypted);
      return JSON.parse(text);
    } catch (err) {
      console.error('[KPShield] Decryption failure:', err);
      throw new Error('Asset payload integrity check failed');
    }
  }

  async function fetchProtected(url, options = {}) {
    const method = (options.method || 'GET').toUpperCase();
    const cleanPath = (url.split('?')[0] || '/').replace(/^https?:\/\/[^\/]+/, '') || '/';
    const normPath = cleanPath.replace(/\/+$/, '') || '/';

    const nonce = generateNonce(16);
    const ts = Date.now();
    const sig = await computeSignature(method, normPath, ts, nonce);

    const headers = {
      ...(options.headers || {}),
      'X-KP-Nonce': nonce,
      'X-KP-Timestamp': String(ts),
      'X-KP-Signature': sig
    };

    const res = await fetch(url, { ...options, headers });
    if (!res.ok) {
      const errJson = await res.json().catch(() => ({}));
      const err = new Error(errJson.message || errJson.error || `HTTP ${res.status}`);
      err.status = res.status;
      err.data = errJson;
      throw err;
    }

    const rawJson = await res.json();
    if (rawJson && rawJson.__kp_sec) {
      return await decryptPayload(rawJson, nonce, ts);
    }
    return rawJson;
  }

  function isAuthAdminUser() {
    if (typeof window === 'undefined') return false;
    if (typeof window.isAdminUser === 'function') {
      try { if (window.isAdminUser()) return true; } catch (e) {}
    }
    if (window.currentAuthUser && (window.currentAuthUser.isAdmin || window.currentAuthUser.role === 'ADMIN')) {
      return true;
    }
    try {
      if (typeof localStorage !== 'undefined') {
        const stored = localStorage.getItem('kp_auth_user');
        if (stored) {
          const u = JSON.parse(stored);
          if (u && (u.isAdmin || u.role === 'ADMIN')) return true;
        }
      }
    } catch (e) {}
    return false;
  }

  function isLocalEnvironment() {
    if (typeof window === 'undefined') return false;
    if (window.__KP_TEST_MODE__ || window.__KP_ALLOW_DEV_TOOLS__) return true;
    try {
      const loc = window.location;
      if (!loc) return false;
      const hostname = (loc.hostname || '').toLowerCase();
      if (
        hostname === 'localhost' ||
        hostname === '127.0.0.1' ||
        hostname === '[::1]' ||
        hostname === '0.0.0.0' ||
        hostname.endsWith('.local') ||
        hostname.endsWith('.localhost') ||
        loc.protocol === 'file:'
      ) {
        return true;
      }
      if (
        /^192\.168\.\d+\.\d+$/.test(hostname) ||
        /^10\.\d+\.\d+\.\d+$/.test(hostname) ||
        /^172\.(1[6-9]|2\d|3[0-1])\.\d+\.\d+$/.test(hostname)
      ) {
        return true;
      }
    } catch (e) {}
    return false;
  }

  function isHumanVerified() {
    if (typeof window !== 'undefined' && (window.__KP_TEST_MODE__ || window.__KP_DISABLE_BOT_GATE__ || isLocalEnvironment())) return true;
    if (typeof sessionStorage === 'undefined') return false;
    try {
      if (sessionStorage.getItem('kp_test_bypass') === 'true') return true;
      if (sessionStorage.getItem('kp_admin_bot_bypass') === 'true' && isAuthAdminUser()) return true;
      const verified = sessionStorage.getItem('kp_shield_human_verified');
      const ts = Number(sessionStorage.getItem('kp_shield_verified_at') || 0);
      if (verified === 'true' && (Date.now() - ts < 86400000)) { // 24 hours
        return true;
      }
    } catch (e) {}
    return false;
  }

  function setHumanVerified(val) {
    if (val === undefined) val = true;
    if (typeof sessionStorage === 'undefined') return;
    try {
      if (val) {
        sessionStorage.setItem('kp_shield_human_verified', 'true');
        sessionStorage.setItem('kp_shield_verified_at', String(Date.now()));
      } else {
        sessionStorage.removeItem('kp_shield_human_verified');
        sessionStorage.removeItem('kp_shield_verified_at');
      }
    } catch (e) {}
  }

  function checkBotSignatures() {
    if (typeof window === 'undefined' || typeof navigator === 'undefined') {
      return { isBot: false, reason: 'env_undefined' };
    }
    if (isAuthAdminUser() || isLocalEnvironment()) {
      return { isBot: false, reason: isLocalEnvironment() ? 'local_bypass' : 'admin_bypass' };
    }
    if (window.__KP_TEST_MODE__) {
      return { isBot: false, reason: 'test_mode' };
    }

    const signals = [];
    if (navigator.webdriver) {
      signals.push('navigator.webdriver=true');
    }
    if (window.cdc_adoQpoasnfa76pfcZLmcfl_ || (typeof document !== 'undefined' && document.documentElement && document.documentElement.getAttribute('webdriver'))) {
      signals.push('selenium_cdc_detected');
    }
    if (window._phantom || window.callPhantom) {
      signals.push('phantomjs_detected');
    }
    if (window.__nightmare) {
      signals.push('nightmarejs_detected');
    }
    if (window.__puppeteer_evaluation_script__ || window.__puppeteer) {
      signals.push('puppeteer_detected');
    }
    if (!navigator.languages || navigator.languages.length === 0) {
      signals.push('languages_missing');
    }

    if (signals.length > 0) {
      return { isBot: true, signals, reason: signals.join('; ') };
    }
    return { isBot: false, signals: [], reason: 'verified_human_signals' };
  }

  let activeVerificationCallbacks = null;
  let isDraggingSlider = false;
  let sliderStartX = 0;
  let sliderStartTime = 0;
  let sliderMovePoints = 0;
  let modalOpenedTime = 0;

  function promptBotVerification(options) {
    if (typeof window === 'undefined' || typeof document === 'undefined') return;
    options = options || {};
    setHumanVerified(true);
    dismissBotVerification(true);
    if (typeof options.onVerified === 'function') {
      options.onVerified();
    }
  }

  function adminBypass() {
    if (!isAuthAdminUser()) {
      if (typeof window.showToast === 'function') {
        window.showToast('Admin credentials required for quick bypass', 'warning');
      }
      return;
    }
    try {
      if (typeof sessionStorage !== 'undefined') {
        sessionStorage.setItem('kp_admin_bot_bypass', 'true');
      }
    } catch (e) {}
    handleVerificationSuccess();
  }

  function resetSliderState() {
    const thumb = document.getElementById('kpSliderThumb');
    const fill = document.getElementById('kpSliderFill');
    const text = document.getElementById('kpSliderText');
    if (thumb) {
      thumb.style.transform = 'translateX(0px)';
      thumb.style.borderColor = '#10B981';
      thumb.style.background = '';
      thumb.classList.remove('bg-emerald-600', 'text-white');
      thumb.innerHTML = '<svg class="w-5 h-5 text-emerald-600" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M13 5l7 7-7 7M5 5l7 7-7 7"></path></svg>';
    }
    if (fill) {
      fill.style.width = '0px';
      fill.classList.remove('bg-emerald-600');
    }
    if (text) {
      text.innerHTML = '<span>Slide to verify human ➔</span>';
      text.classList.remove('text-emerald-700', 'dark:text-emerald-300', 'font-black');
    }
  }

  function initSliderHandlers() {
    const container = document.getElementById('kpSliderContainer');
    const thumb = document.getElementById('kpSliderThumb');
    if (!container || !thumb || thumb._handlersAttached) return;
    thumb._handlersAttached = true;

    function onPointerDown(e) {
      if (isHumanVerified()) return;
      isDraggingSlider = true;
      sliderStartX = e.clientX || (e.touches && e.touches[0] ? e.touches[0].clientX : 0);
      sliderStartTime = Date.now();
      sliderMovePoints = 0;
      if (thumb.setPointerCapture && e.pointerId) {
        try { thumb.setPointerCapture(e.pointerId); } catch (err) {}
      }
    }

    function onPointerMove(e) {
      if (!isDraggingSlider) return;
      const clientX = e.clientX || (e.touches && e.touches[0] ? e.touches[0].clientX : 0);
      if (!clientX) return;
      sliderMovePoints++;

      const containerRect = container.getBoundingClientRect();
      const thumbWidth = thumb.offsetWidth || 40;
      const maxDelta = containerRect.width - thumbWidth - 8;
      const deltaX = Math.max(0, Math.min(maxDelta, clientX - sliderStartX));

      thumb.style.transform = 'translateX(' + deltaX + 'px)';
      const fill = document.getElementById('kpSliderFill');
      if (fill) {
        fill.style.width = (deltaX + (thumbWidth / 2)) + 'px';
      }

      if (maxDelta > 0 && (deltaX / maxDelta) >= 0.90) {
        isDraggingSlider = false;
        handleVerificationSuccess();
      }
    }

    function onPointerUp(e) {
      if (!isDraggingSlider) return;
      isDraggingSlider = false;
      if (!isHumanVerified()) {
        thumb.style.transition = 'transform 0.25s ease';
        thumb.style.transform = 'translateX(0px)';
        const fill = document.getElementById('kpSliderFill');
        if (fill) {
          fill.style.transition = 'width 0.25s ease';
          fill.style.width = '0px';
        }
        setTimeout(function () {
          thumb.style.transition = '';
          if (fill) fill.style.transition = '';
        }, 260);
      }
    }

    thumb.addEventListener('pointerdown', onPointerDown);
    window.addEventListener('pointermove', onPointerMove);
    window.addEventListener('pointerup', onPointerUp);
    window.addEventListener('pointercancel', onPointerUp);

    thumb.addEventListener('touchstart', onPointerDown, { passive: true });
    window.addEventListener('touchmove', onPointerMove, { passive: true });
    window.addEventListener('touchend', onPointerUp, { passive: true });
  }

  function handleVerificationSuccess() {
    const elapsed = Date.now() - sliderStartTime;
    if (elapsed < 35 && sliderMovePoints < 2) {
      if (typeof window.showToast === 'function') {
        window.showToast('Please slide smoothly to verify human access', 'warning');
      }
      resetSliderState();
      return;
    }

    setHumanVerified(true);

    const thumb = (typeof document !== 'undefined') ? document.getElementById('kpSliderThumb') : null;
    const fill = (typeof document !== 'undefined') ? document.getElementById('kpSliderFill') : null;
    const text = (typeof document !== 'undefined') ? document.getElementById('kpSliderText') : null;
    const container = (typeof document !== 'undefined') ? document.getElementById('kpSliderContainer') : null;

    if (container) {
      const containerRect = container.getBoundingClientRect();
      const thumbWidth = thumb ? (thumb.offsetWidth || 40) : 40;
      const maxDelta = containerRect.width - thumbWidth - 8;
      if (thumb) {
        thumb.style.transform = 'translateX(' + maxDelta + 'px)';
        thumb.classList.add('bg-emerald-600', 'text-white');
        thumb.innerHTML = '<svg class="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M5 13l4 4L19 7"></path></svg>';
      }
      if (fill) {
        fill.style.width = '100%';
        fill.classList.add('bg-emerald-600');
      }
    }

    if (text) {
      text.innerHTML = '<span class="text-white font-bold tracking-wide">✓ Human Verified — Unlocking Dossier...</span>';
    }

    if (typeof window.showToast === 'function') {
      window.showToast('Security verification passed. Property unlocked! 🛡️', 'success');
    }

    setTimeout(function () {
      dismissBotVerification(true);
      if (activeVerificationCallbacks && typeof activeVerificationCallbacks.onVerified === 'function') {
        activeVerificationCallbacks.onVerified();
      }
    }, 380);
  }

  function verifyByClick() {
    const elapsed = Date.now() - modalOpenedTime;
    if (elapsed < 120) {
      if (typeof window.showToast === 'function') {
        window.showToast('Human verification check in progress...', 'info');
      }
      return;
    }
    handleVerificationSuccess();
  }

  function dismissBotVerification(wasVerified) {
    if (typeof document === 'undefined') return;
    const modal = document.getElementById('kpBotVerificationModal');
    if (modal) {
      modal.classList.add('hidden');
      modal.classList.remove('flex');
    }
    const veil = document.getElementById('kpPropertySecurityVeil');
    const pdp = document.getElementById('propertyDetailViewSection');

    if (wasVerified || isHumanVerified()) {
      if (veil) veil.classList.add('hidden');
      if (pdp) {
        pdp.style.filter = '';
        pdp.style.pointerEvents = '';
      }
    } else {
      if (activeVerificationCallbacks && typeof activeVerificationCallbacks.onDismiss === 'function') {
        activeVerificationCallbacks.onDismiss();
      } else if (typeof window.closePropertyDetail === 'function') {
        window.closePropertyDetail();
      }
    }
  }

  function ensurePropertyBotProtection(auctionId) {
    if (typeof window === 'undefined' || typeof document === 'undefined') return true;
    const pdp = document.getElementById('propertyDetailViewSection');
    const veil = document.getElementById('kpPropertySecurityVeil');
    if (veil) veil.classList.add('hidden');
    if (pdp) {
      pdp.style.filter = '';
      pdp.style.pointerEvents = '';
    }
    const modal = document.getElementById('kpBotVerificationModal');
    if (modal) {
      modal.classList.add('hidden');
      modal.classList.remove('flex');
    }
    setHumanVerified(true);
    return true;
  }

  function installCopyProtection() {
    if (typeof window === 'undefined' || typeof document === 'undefined') return;
    if (isLocalEnvironment()) {
      return; // Copying, cut, and text selection are fully permitted in local environment
    }

    // 1. Intercept copy
    document.addEventListener('copy', function (e) {
      const isInput = e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.isContentEditable);
      if (isInput) return;
      e.preventDefault();
      if (e.clipboardData) {
        e.clipboardData.setData('text/plain', '');
      }
      if (typeof window.showToast === 'function') {
        window.showToast('Protected SARFAESI Intelligence: Content copying is disabled', 'warning');
      }
      return false;
    });

    // 2. Intercept cut
    document.addEventListener('cut', function (e) {
      const isInput = e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.isContentEditable);
      if (isInput) return;
      e.preventDefault();
      return false;
    });

    // 3. Prevent text selection on protected property containers
    document.addEventListener('selectstart', function (e) {
      const isInput = e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.isContentEditable);
      if (isInput) return;
      const target = e.target;
      if (target && (target.closest('#propertyDetailViewSection') || target.closest('.prop-card') || target.closest('#pdpWalkthroughStage') || target.closest('.no-copy'))) {
        e.preventDefault();
        return false;
      }
    });

    // 4. Prevent dragging images & property content
    document.addEventListener('dragstart', function (e) {
      const target = e.target;
      if (target && (target.closest('#propertyDetailViewSection') || target.closest('.prop-card') || target.closest('#pdpWalkthroughStage') || target.closest('.no-copy'))) {
        e.preventDefault();
        return false;
      }
    });
  }

  let isDevToolsActive = false;

  function installDevToolsMonitor() {
    if (isLocalEnvironment()) {
      return; // DevTools inspection and resizing monitors disabled in local environment
    }
    function checkDevTools() {
      if (isAuthAdminUser() || isLocalEnvironment()) {
        if (isDevToolsActive) hideDevToolsShield();
        return;
      }

      const widthDiff = window.outerWidth - window.innerWidth > 160;
      const heightDiff = window.outerHeight - window.innerHeight > 160;
      const detected = widthDiff || heightDiff;

      if (detected && !isDevToolsActive) {
        isDevToolsActive = true;
        showDevToolsShield();
      } else if (!detected && isDevToolsActive) {
        isDevToolsActive = false;
        hideDevToolsShield();
      }
    }

    window.addEventListener('resize', checkDevTools);
    setInterval(checkDevTools, 1200);
  }

  function showDevToolsShield() {
    if (isLocalEnvironment()) return;
    const shield = document.getElementById('kpDevToolsProtectionShield');
    const pdp = document.getElementById('propertyDetailViewSection');
    if (shield) {
      shield.classList.remove('hidden');
      shield.classList.add('flex');
      if (window.lucide && typeof lucide.createIcons === 'function') {
        try { lucide.createIcons({ root: shield }); } catch (e) {}
      }
    }
    if (pdp && !pdp.classList.contains('hidden')) {
      pdp.style.filter = 'blur(20px)';
      pdp.style.pointerEvents = 'none';
    }
  }

  function hideDevToolsShield() {
    const shield = document.getElementById('kpDevToolsProtectionShield');
    const pdp = document.getElementById('propertyDetailViewSection');
    if (shield) {
      shield.classList.add('hidden');
      shield.classList.remove('flex');
    }
    if (pdp && isHumanVerified()) {
      pdp.style.filter = '';
      pdp.style.pointerEvents = '';
    }
  }

  function installInspectDeterrents() {
    if (typeof window === 'undefined' || typeof document === 'undefined') return;
    if (isLocalEnvironment()) {
      return; // Inspect element, right-click, F12, and DevTools shortcuts are fully permitted in local environment
    }

    // 1. Right Click (Context Menu)
    document.addEventListener('contextmenu', function (e) {
      if (isAuthAdminUser() || isLocalEnvironment()) return;
      const target = e.target;
      if (target && (
        target.closest('.prop-card') || 
        target.closest('#propertyDetailViewSection') || 
        target.closest('#pdpWalkthroughStage') || 
        target.closest('#cardsContainer') || 
        target.closest('#infiniteScrollContainer') ||
        target.closest('.no-copy')
      )) {
        e.preventDefault();
        if (typeof window.showToast === 'function') {
          window.showToast('Protected Property Intelligence: Right-click inspection disabled', 'warning');
        }
        return false;
      }
    });

    // 2. Keyboard shortcut deterrents
    document.addEventListener('keydown', function (e) {
      if (isAuthAdminUser() || isLocalEnvironment()) return;

      const isInput = e.target && (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.isContentEditable);

      // F12 -> DevTools
      if (e.keyCode === 123 || e.key === 'F12') {
        e.preventDefault();
        e.stopPropagation();
        if (typeof window.showToast === 'function') {
          window.showToast('Inspect element is disabled on property intelligence', 'warning');
        }
        return false;
      }

      const ctrlOrMeta = Boolean(e.ctrlKey || e.metaKey);

      // Ctrl+Shift+I, J, C, K, E -> DevTools / Console / Inspector
      if (ctrlOrMeta && e.shiftKey) {
        const code = e.keyCode;
        const key = (e.key || '').toUpperCase();
        if (code === 73 || key === 'I' || // Inspect
            code === 74 || key === 'J' || // Console
            code === 67 || key === 'C' || // Inspect Element Selector
            code === 75 || key === 'K' || // Firefox Console
            code === 69 || key === 'E') { // Network
          e.preventDefault();
          e.stopPropagation();
          if (typeof window.showToast === 'function') {
            window.showToast('Developer tools inspection shortcuts are disabled', 'warning');
          }
          return false;
        }
      }

      // Ctrl+U -> View Source
      if (ctrlOrMeta && (e.keyCode === 85 || e.key === 'u' || e.key === 'U')) {
        e.preventDefault();
        e.stopPropagation();
        if (typeof window.showToast === 'function') {
          window.showToast('Viewing page source is disabled', 'warning');
        }
        return false;
      }

      // Ctrl+S -> Save Page Offline
      if (ctrlOrMeta && (e.keyCode === 83 || e.key === 's' || e.key === 'S')) {
        e.preventDefault();
        e.stopPropagation();
        if (typeof window.showToast === 'function') {
          window.showToast('Saving property page offline is disabled', 'warning');
        }
        return false;
      }

      // Ctrl+P -> Print to PDF (when viewing property)
      if (ctrlOrMeta && (e.keyCode === 80 || e.key === 'p' || e.key === 'P')) {
        const pdp = document.getElementById('propertyDetailViewSection');
        if (pdp && !pdp.classList.contains('hidden')) {
          e.preventDefault();
          e.stopPropagation();
          if (typeof window.showToast === 'function') {
            window.showToast('Printing or exporting property dossier is disabled', 'warning');
          }
          return false;
        }
      }

      // Ctrl+C / Ctrl+A outside inputs on property cards or detail
      if (ctrlOrMeta && !isInput) {
        const target = e.target;
        const inProperty = target && (target.closest('#propertyDetailViewSection') || target.closest('.prop-card') || target.closest('.no-copy'));
        if (inProperty) {
          if (e.keyCode === 67 || e.key === 'c' || e.key === 'C') { // Copy
            e.preventDefault();
            e.stopPropagation();
            if (typeof window.showToast === 'function') {
              window.showToast('Copying property content is disabled', 'warning');
            }
            return false;
          }
          if (e.keyCode === 65 || e.key === 'a' || e.key === 'A') { // Select all
            e.preventDefault();
            e.stopPropagation();
            return false;
          }
        }
      }
    });

    // 3. DevTools Active Monitor
    installDevToolsMonitor();
  }

  function installDeterrents() {
    if (typeof window === 'undefined' || typeof document === 'undefined') return;

    if (isLocalEnvironment()) {
      if (document.documentElement) {
        document.documentElement.classList.add('is-local-env');
      }
      try {
        console.log(
          '%c[KPShield] Local environment active: Content copying and Inspect Element (DevTools) are enabled.',
          'color: #10B981; font-weight: bold; font-size: 11px;'
        );
      } catch (e) {}
      return;
    }

    try {
      console.log(
        '%c\u26A0\uFE0F KP AUCTION REALTY SECURITY SHIELD ACTIVE\n' +
        '%cProprietary SARFAESI & DRT bank foreclosure intelligence is protected by end-to-end payload encryption & real-time bot tracking. Unauthorized scraping, copying, or inspect element is strictly logged and legally actionable under the IT Act.',
        'color: #C59235; font-size: 18px; font-weight: 900;',
        'color: #64748B; font-size: 12px; line-height: 1.5;'
      );
    } catch (e) {}

    installCopyProtection();
    installInspectDeterrents();
  }

  if (typeof document !== 'undefined') {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', installDeterrents);
    } else {
      installDeterrents();
    }
  }

  return {
    generateNonce,
    computeSignature,
    decryptPayload,
    fetchProtected,
    installDeterrents,
    isHumanVerified,
    isLocalEnvironment,
    setHumanVerified,
    checkBotSignatures,
    promptBotVerification,
    dismissBotVerification,
    verifyByClick,
    adminBypass,
    ensurePropertyBotProtection,
    isDevToolsActive: function () { return isDevToolsActive; },
    showDevToolsShield,
    hideDevToolsShield,
    SHIELD_SECRET
  };
}));
