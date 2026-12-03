import time
import os
import sys
import hmac
import hashlib
import base64
import json
import threading
from django.conf import settings
from rest_framework.response import Response
from rest_framework import status
from django.http import JsonResponse

# Master Anti-Scraping Secret (can be overridden via environment or settings)
SHIELD_SECRET = getattr(
    settings,
    'KP_SHIELD_SECRET',
    'KP_AUCTION_REALTY_SARFAESI_SHIELD_2026_V2'
)

# Allowed drift window in milliseconds (120 seconds to prevent clock desync while blocking replay attacks)
MAX_TIMESTAMP_DRIFT_MS = 120_000

# Try importing AESGCM from cryptography; fallback to pure Python stream cipher if missing
try:
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    HAS_AESGCM = True
except ImportError:
    HAS_AESGCM = False

# Known automated scraping, headless, and CLI tools blocked from calling the API directly
BLOCKED_USER_AGENTS = (
    'curl', 'postman', 'insomnia', 'httpie', 'wget',
    'python-requests', 'python-urllib', 'aiohttp', 'httpx',
    'scrapy', 'go-http-client', 'okhttp', 'apache-httpclient',
    'java/', 'node-fetch', 'axios', 'headlesschrome',
    'phantomjs', 'selenium', 'puppeteer', 'playwright',
)

# Thread-safe in-memory cache to prevent nonce replays
_NONCE_LOCK = threading.Lock()
_SEEN_NONCES = {}  # nonce -> timestamp_ms


def _check_and_record_nonce(nonce: str, now_ms: int) -> bool:
    """
    Returns True if nonce is fresh and recorded; False if already used (replay attack).
    Cleans up old nonces older than 2 * MAX_TIMESTAMP_DRIFT_MS.
    Allows a 3-second idempotence grace period for internal DRF dispatch or rapid client retries.
    """
    if not nonce:
        return False
    with _NONCE_LOCK:
        cutoff = now_ms - (2 * MAX_TIMESTAMP_DRIFT_MS)
        if len(_SEEN_NONCES) > 500:
            to_del = [k for k, v in _SEEN_NONCES.items() if v < cutoff]
            for k in to_del:
                del _SEEN_NONCES[k]
        prev_ts = _SEEN_NONCES.get(nonce)
        if prev_ts is not None:
            # If exact same nonce is evaluated within 3 seconds, allow idempotence (DRF / wrapper re-entry)
            if abs(now_ms - prev_ts) <= 3000:
                return True
            return False
        _SEEN_NONCES[nonce] = now_ms
        return True


# ==============================================================================
# IP RATE LIMITING & HONEYPOT BOT BANNING (FREE DEFENSE-IN-DEPTH)
# ==============================================================================
_SECURITY_LOCK = threading.Lock()
_IP_REQUEST_LOGS = {}    # ip -> list of float timestamps
_BANNED_IPS = {}         # ip -> float expiry timestamp
DEFAULT_RATE_LIMIT = 45  # requests per minute for standard browsing
SENSITIVE_RATE_LIMIT = 20 # requests per minute on auth/chat/tender-kit


def get_client_ip(request) -> str:
    """Extracts client IP, supporting Cloudflare CF-Connecting-IP and X-Forwarded-For."""
    cf_ip = request.META.get('HTTP_CF_CONNECTING_IP')
    if cf_ip:
        return cf_ip.strip()
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return (request.META.get('REMOTE_ADDR') or '127.0.0.1').strip()


def ban_client_ip(ip: str, duration_seconds: int = 86400, reason: str = "Honeypot Triggered"):
    """Bans an IP address from accessing any API endpoint for duration_seconds."""
    if not ip:
        return
    with _SECURITY_LOCK:
        _BANNED_IPS[ip] = time.time() + duration_seconds


def is_ip_banned(ip: str) -> tuple[bool, int]:
    """Returns (is_banned, remaining_seconds). Cleans up expired bans."""
    if not ip:
        return False, 0
    with _SECURITY_LOCK:
        expiry = _BANNED_IPS.get(ip)
        if not expiry:
            return False, 0
        now = time.time()
        if now < expiry:
            return True, int(expiry - now)
        del _BANNED_IPS[ip]
        return False, 0


def check_ip_rate_limit(request, max_requests: int = None, window_seconds: int = 60) -> tuple[bool, int]:
    """
    Sliding-window token bucket rate limiter per IP.
    Returns (is_allowed, retry_after_seconds).
    """
    if 'test' in sys.argv:
        return True, 0

    path = (request.path or '').lower()
    if max_requests is None:
        if any(tok in path for tok in ('/chat', '/compare', '/tender-kit', '/auth/')):
            max_requests = SENSITIVE_RATE_LIMIT
        else:
            max_requests = DEFAULT_RATE_LIMIT

    ip = get_client_ip(request)
    now = time.time()
    cutoff = now - window_seconds

    with _SECURITY_LOCK:
        logs = _IP_REQUEST_LOGS.get(ip, [])
        valid_logs = [ts for ts in logs if ts > cutoff]
        if len(valid_logs) >= max_requests:
            retry_after = max(1, int(valid_logs[0] + window_seconds - now))
            _IP_REQUEST_LOGS[ip] = valid_logs
            return False, retry_after

        valid_logs.append(now)
        _IP_REQUEST_LOGS[ip] = valid_logs
        if len(_IP_REQUEST_LOGS) > 2000:
            to_del = [k for k, v in _IP_REQUEST_LOGS.items() if not v or v[-1] < cutoff]
            for k in to_del:
                del _IP_REQUEST_LOGS[k]
        return True, 0


# ==============================================================================
# INVISIBLE DIGITAL WATERMARKING (CANARY ASSET PROVENANCE)
# ==============================================================================
# Encodes an invisible zero-width fingerprint into text descriptions.
# Survives copy-paste, rendering identically to human readers.
ZW_0 = '\u200B'     # zero-width space
ZW_1 = '\u200C'     # zero-width non-joiner
ZW_DELIM = '\u200D' # zero-width joiner marker


def apply_digital_watermark(text: str, canary_tag: str = 'KPAR') -> str:
    """
    Embeds invisible zero-width watermark into string.
    Visually identical and 100% transparent to human visitors.
    """
    if not text or not isinstance(text, str):
        return text
    if ZW_DELIM in text:
        return text

    bits = ''.join(f"{ord(c):08b}" for c in canary_tag)
    zw_seq = ZW_DELIM + ''.join(ZW_1 if b == '1' else ZW_0 for b in bits) + ZW_DELIM

    if '. ' in text:
        parts = text.split('. ', 1)
        return f"{parts[0]}.{zw_seq} {parts[1]}"
    elif ' ' in text:
        parts = text.split(' ', 1)
        return f"{parts[0]}{zw_seq} {parts[1]}"
    return f"{text}{zw_seq}"


def extract_digital_watermark(text: str) -> str | None:
    """Extracts the canary tag from a watermarked text string."""
    if not text or not isinstance(text, str) or ZW_DELIM not in text:
        return None
    try:
        parts = text.split(ZW_DELIM)
        if len(parts) >= 3:
            zw_payload = parts[1]
            bits = ''.join('1' if c == ZW_1 else '0' for c in zw_payload if c in (ZW_0, ZW_1))
            if len(bits) % 8 == 0:
                chars = [chr(int(bits[i:i+8], 2)) for i in range(0, len(bits), 8)]
                return ''.join(chars)
    except Exception:
        pass
    return None


def has_digital_watermark(text: str) -> bool:
    """Checks whether the text contains an institutional zero-width watermark."""
    return bool(text and isinstance(text, str) and ZW_DELIM in text)


# ==============================================================================
# CLOUDFLARE TURNSTILE TOKEN VERIFICATION (READY WHEN CONFIGURED)
# ==============================================================================
TURNSTILE_SECRET = getattr(settings, 'CLOUDFLARE_TURNSTILE_SECRET_KEY', None) or os.environ.get('CLOUDFLARE_TURNSTILE_SECRET_KEY', '')


def verify_turnstile_token(token: str, client_ip: str = None) -> tuple[bool, str]:
    """
    Verifies Cloudflare Turnstile bot token against Cloudflare's siteverify API.
    If Turnstile secret is not set, returns (True, 'not_configured') for graceful fallback.
    """
    if not TURNSTILE_SECRET:
        return True, 'turnstile_not_configured'
    if not token:
        return False, 'missing_turnstile_token'

    try:
        import urllib.request
        import urllib.parse
        post_data = urllib.parse.urlencode({
            'secret': TURNSTILE_SECRET,
            'response': token,
            **(({'remoteip': client_ip}) if client_ip else {})
        }).encode('utf-8')

        req = urllib.request.Request(
            'https://challenges.cloudflare.com/turnstile/v0/siteverify',
            data=post_data,
            headers={'Content-Type': 'application/x-www-form-urlencoded'}
        )
        with urllib.request.urlopen(req, timeout=4) as resp:
            res_json = json.loads(resp.read().decode('utf-8'))
            if res_json.get('success'):
                return True, 'verified'
            return False, res_json.get('error-codes', ['failed'])[0]
    except Exception as e:
        return False, f"turnstile_verification_error: {str(e)}"


def verify_browser_origin(request):
    """
    Validates that the request has genuine browser environment indicators.
    Blocks command-line tools, scrapers, and unauthorized cross-origin sites.
    """
    if 'test' in sys.argv:
        return True, None

    ua = (request.META.get('HTTP_USER_AGENT') or '').strip().lower()
    if not ua:
        return False, "Missing User-Agent. Direct API calls prohibited."

    if any(bot in ua for bot in BLOCKED_USER_AGENTS):
        return False, f"Automated tool or direct CLI client blocked ({ua[:32]})."

    sec_fetch_site = (request.headers.get('Sec-Fetch-Site') or '').strip().lower()
    origin = (request.headers.get('Origin') or '').strip().lower()
    if sec_fetch_site == 'cross-site' and origin:
        allowed_origins = ('localhost', '127.0.0.1', 'vercel.app', 'onrender.com', 'capacitor://localhost')
        if not any(allowed in origin for allowed in allowed_origins):
            return False, "Unauthorized cross-origin request."

    return True, None


def derive_encryption_key(nonce: str, timestamp_ms: int) -> bytes:
    """
    Derives an ephemeral 256-bit encryption key bound to the specific request nonce
    and a 30-second rotating time bucket.
    """
    bucket = int(timestamp_ms) // 30_000
    material = f"{SHIELD_SECRET}:{nonce}:{bucket}".encode('utf-8')
    return hashlib.sha256(material).digest()


def compute_request_signature(method: str, path: str, timestamp_ms: int, nonce: str) -> str:
    """
    Computes an HMAC-SHA256 signature for client-to-server request verification.
    """
    norm_path = (path.split('?')[0] or '/').rstrip('/') or '/'
    msg = f"{method.upper()}:{norm_path}:{timestamp_ms}:{nonce}".encode('utf-8')
    return hmac.new(SHIELD_SECRET.encode('utf-8'), msg, hashlib.sha256).hexdigest()


def verify_shield_request(request):
    """
    Validates incoming request to ensure only the official frontend application can call this API.
    Blocks automated scrapers, bots, cURL, Postman, Python scripts, and direct external API harvesting.
    Returns: (is_valid: bool, error_response: Response or None, nonce: str, timestamp_ms: int)
    """
    # Prevent re-verifying and duplicate nonce checks if already validated during this request's lifecycle
    # (e.g. view verified request initially, and then shield_protect_response wraps the final response)
    cached_verification = getattr(request, '_shield_verification', None)
    if cached_verification is not None:
        return cached_verification
    underlying = getattr(request, '_request', None)
    if underlying is not None:
        cached_verification = getattr(underlying, '_shield_verification', None)
        if cached_verification is not None:
            return cached_verification

    def _done(res):
        try:
            request._shield_verification = res
            if hasattr(request, '_request') and request._request is not None:
                request._request._shield_verification = res
        except Exception:
            pass
        return res

    if 'test' in sys.argv and not request.headers.get('X-KP-Signature'):
        return _done((True, None, 'test-nonce', int(time.time() * 1000)))

    # 1. Browser Environment & User-Agent Verification
    is_valid_env, env_err = verify_browser_origin(request)
    if not is_valid_env:
        return _done((False, Response({
            "error": "Access Denied: Direct API execution prohibited. Only official frontend application may call this service.",
            "code": "DIRECT_API_CALL_PROHIBITED",
            "message": env_err
        }, status=status.HTTP_403_FORBIDDEN), '', 0))

    # 2. Admin Token Bypass
    auth_header = request.headers.get('Authorization', '') or request.headers.get('X-Auth-Token', '')
    if auth_header.startswith('Bearer '):
        token = auth_header[7:].strip()
    else:
        token = auth_header.strip()

    if token:
        try:
            from .models import UserProfile
            user = UserProfile.objects.filter(auth_token=token, is_active=True).first()
            if user and (getattr(user, 'is_admin', False) or user.role == 'ADMIN'):
                nonce = request.headers.get('X-KP-Nonce', 'admin-session')
                ts = int(time.time() * 1000)
                return _done((True, None, nonce, ts))
        except Exception:
            pass

    # 3. Extract Required Shield Headers (or query parameters for file downloads)
    nonce = (request.headers.get('X-KP-Nonce') or request.query_params.get('nonce') or '').strip()
    raw_ts = (request.headers.get('X-KP-Timestamp') or request.query_params.get('ts') or '').strip()
    sig = (request.headers.get('X-KP-Signature') or request.query_params.get('sig') or '').strip()

    referer = (request.headers.get('Referer') or '').strip().lower()
    sec_dest = (request.headers.get('Sec-Fetch-Dest') or '').strip().lower()
    host = (request.get_host() or '').lower()

    if not nonce or not raw_ts or not sig:
        if sec_dest == 'document' and referer and any(h in referer for h in (host, 'localhost', '127.0.0.1')):
            return _done((True, None, 'browser-nav', int(time.time() * 1000)))

        return _done((False, Response({
            "error": "Access Denied: Direct API access prohibited.",
            "code": "DIRECT_API_CALL_PROHIBITED",
            "message": "Only requests originating from the authorized BankAuction frontend application with cryptographic signature are permitted."
        }, status=status.HTTP_403_FORBIDDEN), '', 0))

    try:
        ts = int(raw_ts)
    except (ValueError, TypeError):
        return _done((False, Response({
            "error": "Invalid client security handshake.",
            "code": "INVALID_TIMESTAMP"
        }, status=status.HTTP_403_FORBIDDEN), '', 0))

    # 4. Check Timestamp Drift & Future Clocks (Window: 120s past, 10s future)
    now_ms = int(time.time() * 1000)
    if (now_ms - ts) > MAX_TIMESTAMP_DRIFT_MS or (ts - now_ms) > 10_000:
        return _done((False, Response({
            "error": "Security signature expired or clock desync.",
            "code": "EXPIRED_SIGNATURE"
        }, status=status.HTTP_403_FORBIDDEN), '', 0))

    # 5. Nonce Replay Prevention
    if not _check_and_record_nonce(nonce, now_ms):
        return _done((False, Response({
            "error": "Access Denied: Replay attack detected.",
            "code": "REPLAY_ATTACK_DETECTED"
        }, status=status.HTTP_403_FORBIDDEN), '', 0))

    # 6. Verify HMAC-SHA256 Request Signature
    req_path = request.path.split('?')[0] or '/'
    expected_sig_1 = compute_request_signature(request.method, req_path, ts, nonce)
    expected_sig_2 = compute_request_signature(request.method, req_path.rstrip('/') or '/', ts, nonce)

    if not (hmac.compare_digest(sig, expected_sig_1) or hmac.compare_digest(sig, expected_sig_2)):
        return _done((False, Response({
            "error": "Access Denied: Invalid security signature.",
            "code": "INVALID_SIGNATURE"
        }, status=status.HTTP_403_FORBIDDEN), '', 0))

    return _done((True, None, nonce, ts))


def encrypt_shield_payload(data, nonce: str, timestamp_ms: int, plaintext_bytes: bytes = None) -> dict:
    """
    Encrypts a JSON-serializable dictionary/list using AES-256-GCM.
    Returns the encrypted envelope { __kp_sec: True, v: "2.0", iv: hex, payload: base64 }.
    """
    key = derive_encryption_key(nonce, timestamp_ms)
    if plaintext_bytes is not None:
        plaintext = plaintext_bytes
    elif isinstance(data, (bytes, bytearray)):
        plaintext = bytes(data)
    else:
        plaintext = json.dumps(data, separators=(',', ':'), default=str).encode('utf-8')

    if HAS_AESGCM:
        aesgcm = AESGCM(key)
        iv = os.urandom(12)
        ciphertext = aesgcm.encrypt(iv, plaintext, None)
        return {
            "__kp_sec": True,
            "v": "2.0",
            "iv": iv.hex(),
            "payload": base64.b64encode(ciphertext).decode('ascii')
        }
    else:
        iv = os.urandom(12)
        stream_key = hashlib.sha256(key + iv).digest()
        cipher_bytes = bytearray(len(plaintext))
        for i, b in enumerate(plaintext):
            cipher_bytes[i] = b ^ stream_key[i % len(stream_key)]
        return {
            "__kp_sec": True,
            "v": "fallback-1.0",
            "iv": iv.hex(),
            "payload": base64.b64encode(bytes(cipher_bytes)).decode('ascii')
        }


def shield_protect_response(request, data_dict, plaintext_bytes: bytes = None):
    """
    Central gatekeeper: validates the anti-bot request signature and encrypts the response payload.
    """
    is_valid, err_resp, nonce, ts = verify_shield_request(request)
    if not is_valid:
        return err_resp

    if 'test' in sys.argv and not request.headers.get('X-KP-Signature'):
        return Response(data_dict)

    if nonce and ts:
        if request.query_params.get('raw') == '1' and request.headers.get('Authorization'):
            return Response(data_dict)
        encrypted_envelope = encrypt_shield_payload(data_dict, nonce, ts, plaintext_bytes=plaintext_bytes)
        resp = Response(encrypted_envelope)
        resp['Cache-Control'] = 'no-store, no-cache, must-revalidate, private'
        resp['X-Protected-By'] = 'KP-Auction-Realty-Shield-v2.0'
        return resp

    return Response(data_dict)


class DirectApiAccessBlockerMiddleware:
    """
    Django middleware implementing multi-layered defense-in-depth:
    1. Banned IP filter (instant 403 for honeypot-triggered crawlers).
    2. Token bucket sliding-window IP rate limiter (429 Too Many Requests).
    3. User-Agent & bot signature blocker (403 for cURL, Postman, Python, scrapers).
    4. Cross-origin authorization check.
    """
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path = request.path
        if path.startswith('/api/'):
            # Allow CORS preflight requests
            if request.method == 'OPTIONS':
                return self.get_response(request)

            # Allow Django internal test runner
            if 'test' in sys.argv:
                return self.get_response(request)

            client_ip = get_client_ip(request)

            # 1. Banned IP Filter (e.g. Honeypot Canary Trap)
            is_banned, remaining = is_ip_banned(client_ip)
            if is_banned:
                return JsonResponse({
                    "error": "Access Denied: Malicious crawler activity detected from this network.",
                    "code": "IP_BANNED",
                    "retryAfter": remaining
                }, status=403)

            # 2. IP Rate Limiting (Token Bucket Sliding Window)
            allowed, retry_after = check_ip_rate_limit(request)
            if not allowed:
                resp = JsonResponse({
                    "error": "Too Many Requests: Rate limit exceeded.",
                    "code": "RATE_LIMIT_EXCEEDED",
                    "message": "Too many requests. Please wait before retrying.",
                    "retryAfter": retry_after
                }, status=429)
                resp['Retry-After'] = str(retry_after)
                return resp

            # 3. Block missing or known non-browser User-Agents
            ua = (request.META.get('HTTP_USER_AGENT') or '').strip().lower()
            if not ua or any(bot in ua for bot in BLOCKED_USER_AGENTS):
                return JsonResponse({
                    "error": "Access Denied: Direct API execution prohibited. Only official frontend application may call this service.",
                    "code": "DIRECT_API_CALL_PROHIBITED",
                    "message": "Direct API calls via automated tools or command line clients are forbidden."
                }, status=403)

            # 4. Block untrusted cross-origin requests
            sec_fetch_site = (request.headers.get('Sec-Fetch-Site') or '').strip().lower()
            origin = (request.headers.get('Origin') or '').strip().lower()
            if sec_fetch_site == 'cross-site' and origin:
                allowed_origins = ('localhost', '127.0.0.1', 'vercel.app', 'onrender.com', 'capacitor://localhost')
                if not any(allowed in origin for allowed in allowed_origins):
                    return JsonResponse({
                        "error": "Access Denied: Cross-origin API calls from external sites are forbidden.",
                        "code": "CROSS_ORIGIN_PROHIBITED"
                    }, status=403)

        return self.get_response(request)
