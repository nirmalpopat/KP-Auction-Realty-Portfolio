import time
import sys
import hmac
import hashlib
from django.test import TestCase, Client
from django.test.client import RequestFactory
from auctions.security_shield import (
    SHIELD_SECRET,
    compute_request_signature,
    BLOCKED_USER_AGENTS,
    DirectApiAccessBlockerMiddleware,
)


class DirectApiAccessBlockerTest(TestCase):
    def setUp(self):
        self.client = Client()

    def test_direct_cli_user_agents_blocked(self):
        """Verify direct CLI tools (curl, postman, python, etc.) are strictly blocked with 403."""
        for agent in ['curl/8.4.0', 'PostmanRuntime/7.32.3', 'python-requests/2.31.0', 'Wget/1.21']:
            rf = RequestFactory()
            req = rf.get('/api/v1/properties', HTTP_USER_AGENT=agent)
            
            orig_argv = sys.argv
            try:
                sys.argv = ['manage.py', 'runserver']
                middleware = DirectApiAccessBlockerMiddleware(lambda r: None)
                response = middleware(req)
                self.assertIsNotNone(response)
                self.assertEqual(response.status_code, 403)
                self.assertIn(b'DIRECT_API_CALL_PROHIBITED', response.content)
            finally:
                sys.argv = orig_argv

    def test_direct_call_without_shield_signature_rejected(self):
        """Verify requests without valid frontend cryptographic shield signatures are blocked in live mode."""
        orig_argv = sys.argv
        try:
            sys.argv = ['manage.py', 'runserver']
            res = self.client.get(
                '/api/v1/properties',
                HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
            )
            self.assertEqual(res.status_code, 403)
            data = res.json()
            self.assertEqual(data.get('code'), 'DIRECT_API_CALL_PROHIBITED')
        finally:
            sys.argv = orig_argv

    def test_meta_endpoint_requires_shield_protection(self):
        """Verify /api/v1/meta rejects direct calls lacking cryptographic signature in live mode."""
        orig_argv = sys.argv
        try:
            sys.argv = ['manage.py', 'runserver']
            res = self.client.get(
                '/api/v1/meta',
                HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
            )
            self.assertEqual(res.status_code, 403)
            data = res.json()
            self.assertEqual(data.get('code'), 'DIRECT_API_CALL_PROHIBITED')
        finally:
            sys.argv = orig_argv

    def test_valid_frontend_shield_request_succeeds(self):
        """Verify legitimate frontend calls with HMAC signature succeed and receive encrypted response."""
        nonce = f"test_frontend_nonce_{int(time.time() * 1000)}"
        ts = int(time.time() * 1000)
        path = '/api/v1/properties'
        sig = compute_request_signature('GET', path, ts, nonce)

        orig_argv = sys.argv
        try:
            sys.argv = ['manage.py', 'runserver']
            res = self.client.get(
                path,
                HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
                HTTP_X_KP_NONCE=nonce,
                HTTP_X_KP_TIMESTAMP=str(ts),
                HTTP_X_KP_SIGNATURE=sig,
                HTTP_X_CLIENT_PLATFORM='web',
            )
            self.assertEqual(res.status_code, 200)
            data = res.json()
            self.assertTrue(data.get('__kp_sec'))
            self.assertEqual(data.get('v'), '2.0')
        finally:
            sys.argv = orig_argv

    def test_honeypot_trap_bans_scraper_ip(self):
        """Verify hitting invisible honeypot endpoint instantly bans scraper IP."""
        orig_argv = sys.argv
        try:
            sys.argv = ['manage.py', 'runserver']
            # Scraper spider follows invisible honeypot link
            res = self.client.get(
                '/api/v1/assets/internal-audit',
                HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
                REMOTE_ADDR='198.51.100.99',
            )
            self.assertEqual(res.status_code, 403)
            self.assertEqual(res.json().get('code'), 'HONEYPOT_TRIGGERED')

            # Subsequent request to normal API from same IP is blocked with IP_BANNED
            res2 = self.client.get(
                '/api/v1/properties',
                HTTP_USER_AGENT='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36',
                REMOTE_ADDR='198.51.100.99',
            )
            self.assertEqual(res2.status_code, 403)
            self.assertEqual(res2.json().get('code'), 'IP_BANNED')
        finally:
            sys.argv = orig_argv

    def test_ip_rate_limiting_enforcement(self):
        """Verify high frequency requests from single IP trigger 429 Too Many Requests."""
        from auctions.security_shield import check_ip_rate_limit, _IP_REQUEST_LOGS
        rf = RequestFactory()
        req = rf.get('/api/v1/properties', REMOTE_ADDR='203.0.113.55')

        orig_argv = sys.argv
        try:
            sys.argv = ['manage.py', 'runserver']
            # Clear logs for this test IP
            _IP_REQUEST_LOGS.pop('203.0.113.55', None)

            # Fire up to limit (45 requests)
            for _ in range(45):
                allowed, _ = check_ip_rate_limit(req, max_requests=45, window_seconds=60)
                self.assertTrue(allowed)

            # 46th request must be rejected with retry_after > 0
            allowed, retry_after = check_ip_rate_limit(req, max_requests=45, window_seconds=60)
            self.assertFalse(allowed)
            self.assertGreater(retry_after, 0)
        finally:
            sys.argv = orig_argv

    def test_digital_watermarking_embedding_and_extraction(self):
        """Verify zero-width invisible digital watermark survives and is extractable."""
        from auctions.security_shield import apply_digital_watermark, extract_digital_watermark, has_digital_watermark
        raw_text = "Prime 3 BHK Residential Penthouse in Bodakdev, Ahmedabad with clear title."
        watermarked = apply_digital_watermark(raw_text, canary_tag="KPAR-TEST-9988")

        # Watermark detected and extracts original canary tag
        self.assertTrue(has_digital_watermark(watermarked))
        extracted = extract_digital_watermark(watermarked)
        self.assertEqual(extracted, "KPAR-TEST-9988")

        # Unwatermarked text returns None
        self.assertFalse(has_digital_watermark(raw_text))
        self.assertIsNone(extract_digital_watermark(raw_text))

