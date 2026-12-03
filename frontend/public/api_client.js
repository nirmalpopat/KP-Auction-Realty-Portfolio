/**
 * BankAuction.AI — Universal Client SDK (Web, Android, iOS)
 * 
 * Works across:
 * - Web Browser (SPA / PWA)
 * - Android (Capacitor / WebView / Native JS bridge)
 * - iOS (Capacitor / WKWebView / Native JS bridge)
 * - React Native / Node environments
 */

(function (root, factory) {
  if (typeof define === 'function' && define.amd) {
    define([], factory);
  } else if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.BankAuctionAPI = factory();
  }
}(typeof self !== 'undefined' ? self : this, function () {

  // Auto-detect environment base URL
  function getDefaultBaseUrl() {
    if (typeof window !== 'undefined' && window.location && window.location.origin && window.location.origin !== 'null' && !window.location.origin.startsWith('file:')) {
      return window.location.origin;
    }
    // Android emulator loopback fallback:
    return 'http://localhost:8001';
  }

  function getClientPlatform() {
    if (typeof window === 'undefined') return 'server';
    const ua = navigator.userAgent || '';
    if (/android/i.test(ua)) return 'android';
    if (/iPad|iPhone|iPod/.test(ua)) return 'ios';
    return 'web';
  }

  class BankAuctionAPIClient {
    constructor(config = {}) {
      this.baseUrl = (config.baseUrl || getDefaultBaseUrl()).replace(/\/+$/, '');
      this.platform = config.platform || getClientPlatform();
      this.version = '2.3.0';
      this.authToken = config.authToken || '';
    }

    setAuthToken(token) {
      this.authToken = token || '';
    }

    setBaseUrl(url) {
      this.baseUrl = (url || '').replace(/\/+$/, '');
    }

    async _request(endpoint, options = {}) {
      const url = `${this.baseUrl}${endpoint.startsWith('/') ? '' : '/'}${endpoint}`;
      let savedToken = this.authToken;
      if (!savedToken && typeof window !== 'undefined' && window.localStorage) {
        try {
          savedToken = window.localStorage.getItem('kp_auth_token') || '';
        } catch (e) {}
      }
      const method = (options.method || 'GET').toUpperCase();
      const shield = (typeof window !== 'undefined' && window.KPShield) ? window.KPShield : null;
      let shieldNonce = '';
      let shieldTs = 0;
      let shieldHeaders = {};

      if (shield && typeof shield.generateNonce === 'function') {
        try {
          shieldNonce = shield.generateNonce(16);
          shieldTs = Date.now();
          const cleanPath = (endpoint.split('?')[0] || '/').replace(/\/+$/, '') || '/';
          const sig = await shield.computeSignature(method, cleanPath, shieldTs, shieldNonce);
          shieldHeaders = {
            'X-KP-Nonce': shieldNonce,
            'X-KP-Timestamp': String(shieldTs),
            'X-KP-Signature': sig
          };
          const turnstileToken = (typeof window !== 'undefined' && (window.__cf_turnstile_token || window.turnstileToken || (window.sessionStorage && window.sessionStorage.getItem('cf_turnstile_token')))) || '';
          if (turnstileToken) {
            shieldHeaders['CF-Turnstile-Token'] = turnstileToken;
          }
        } catch (e) {}
      }

      const headers = {
        'Content-Type': 'application/json',
        'X-Client-Platform': this.platform,
        'X-App-Version': this.version,
        ...(savedToken ? { 'Authorization': `Bearer ${savedToken}`, 'X-Auth-Token': savedToken } : {}),
        ...shieldHeaders,
        ...(options.headers || {})
      };

      try {
        const response = await fetch(url, { ...options, headers });
        if (!response.ok) {
          const errData = await response.json().catch(() => ({}));
          const err = new Error(errData.error || `HTTP ${response.status} on ${endpoint}`);
          err.status = response.status;
          err.data = errData;
          throw err;
        }
        const jsonPayload = await response.json();
        if (jsonPayload && jsonPayload.__kp_sec && shield && typeof shield.decryptPayload === 'function') {
          return await shield.decryptPayload(jsonPayload, shieldNonce, shieldTs);
        }
        return jsonPayload;
      } catch (err) {
        console.error(`[BankAuctionAPI] Request to ${url} failed:`, err.message);
        throw err;
      }
    }

    // 1. Health check
    async checkHealth() {
      return this._request('/api/v1/health');
    }

    // 2. Fetch metadata (banks, categories, localities count)
    async getMetadata() {
      return this._request('/api/v1/meta');
    }

    // 3. Fetch properties list with pagination & filters
    async getProperties(params = {}) {
      const query = new URLSearchParams();
      if (params.page) query.append('page', params.page);
      if (params.limit) query.append('limit', params.limit);
      if (params.q) query.append('q', params.q);
      if (params.category && params.category !== 'all') query.append('category', params.category);
      if (params.possession && params.possession !== 'all') query.append('possession', params.possession);
      if (params.bank && params.bank !== 'all') query.append('bank', params.bank);
      if (params.locality && params.locality !== 'all') query.append('locality', params.locality);
      if (params.minPrice) query.append('minPrice', params.minPrice);
      if (params.maxPrice) query.append('maxPrice', params.maxPrice);
      if (params.reauction) query.append('reauction', params.reauction);
      if (params.loanAvailable) query.append('loanAvailable', params.loanAvailable);
      if (params.hasPdf) query.append('hasPdf', params.hasPdf);
      if (params.tenure && params.tenure !== 'all') query.append('tenure', params.tenure);
      if (params.actionType && params.actionType !== 'all') query.append('actionType', params.actionType);
      if (params.minDiscount) query.append('minDiscount', params.minDiscount);
      if (params.sort) query.append('sort', params.sort);

      const qs = query.toString();
      return this._request(`/api/v1/properties${qs ? `?${qs}` : ''}`);
    }

    // 4. Fetch single property detail
    async getPropertyById(id) {
      return this._request(`/api/v1/properties/${encodeURIComponent(id)}`);
    }

    // 5. Send AI Chat message
    async sendChat(message, history = []) {
      return this._request('/api/v1/chat', {
        method: 'POST',
        body: JSON.stringify({ message, history })
      });
    }

    // 5b. Dedicated compare-page AI briefing (per-property + overall)
    async compareProperties(ids = []) {
      return this._request('/api/v1/compare', {
        method: 'POST',
        body: JSON.stringify({ ids })
      });
    }

    // 6. Auth & Per-User Portfolio ('My Properties') + Admin Management
    async signup(payload) {
      return this._request('/api/v1/auth/signup', {
        method: 'POST',
        body: JSON.stringify(payload)
      });
    }

    async login(mobile, otp = '') {
      return this._request('/api/v1/auth/login', {
        method: 'POST',
        body: JSON.stringify({ mobile, otp })
      });
    }

    async sendEmailOtp(email) {
      return this._request('/api/v1/auth/email/send-otp', {
        method: 'POST',
        body: JSON.stringify({ email })
      });
    }

    async verifyEmailOtp(email, otp) {
      return this._request('/api/v1/auth/email/verify-otp', {
        method: 'POST',
        body: JSON.stringify({ email, otp })
      });
    }

    async adminLogin(mobile = '9999999999', passcode = '') {
      return this._request('/api/v1/auth/admin-login', {
        method: 'POST',
        body: JSON.stringify({ mobile, passcode, password: passcode })
      });
    }

    async getMe() {
      return this._request('/api/v1/auth/me');
    }

    async updateMe(payload) {
      return this._request('/api/v1/auth/me', {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
    }

    async getUserProperties() {
      return this._request('/api/v1/user/properties');
    }

    async toggleUserProperty(auctionId, action = 'toggle', relationshipType = 'SHORTLISTED', notes = '') {
      return this._request('/api/v1/user/properties/toggle', {
        method: 'POST',
        body: JSON.stringify({ auctionId, action, relationshipType, notes })
      });
    }

    async trackActivity(payload) {
      return this._request('/api/v1/user/activity', {
        method: 'POST',
        body: JSON.stringify(payload || {})
      });
    }

    async getAdminUsers() {
      return this._request('/api/v1/admin/users');
    }

    async getAdminAutomationReport(runs = 50) {
      return this._request(`/api/v1/admin/automation?runs=${encodeURIComponent(runs)}`);
    }

    async getAdminBankCoverage() {
      return this._request('/api/v1/admin/bank-coverage');
    }

    async getAdminUserDetail(userId) {
      return this._request(`/api/v1/admin/users/${encodeURIComponent(userId)}`);
    }

    async adminAssignProperty(userId, auctionId, action = 'add', relationshipType = 'ASSIGNED', notes = '') {
      return this._request(`/api/v1/admin/users/${encodeURIComponent(userId)}/assign-property`, {
        method: 'POST',
        body: JSON.stringify({ auctionId, action, relationshipType, notes })
      });
    }

    // 7. Helper: Compute full static asset URL (Notice / Cadastral map / Blueprint)
    resolveAssetUrl(relativePath) {
      if (!relativePath) return '';
      if (relativePath.startsWith('http://') || relativePath.startsWith('https://')) {
        return relativePath;
      }
      const cleanPath = relativePath.startsWith('/') ? relativePath : `/${relativePath}`;
      return `${this.baseUrl}${cleanPath}`;
    }
  }

  // Export default singleton instance as well
  const defaultClient = new BankAuctionAPIClient();
  defaultClient.BankAuctionAPIClient = BankAuctionAPIClient;

  return defaultClient;
}));
