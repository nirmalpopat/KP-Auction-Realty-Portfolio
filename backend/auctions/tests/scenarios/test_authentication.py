"""Sign up, login, admin login and profile (TC-AUTH-*, API-03-*, NEG-VAL-001..004, SEC-API-001/002)."""
from auctions.models import UserProfile
from auctions.tests.helpers import ADMIN_MOBILE, ApiTestCase, bearer


class AuthenticationScenarioTests(ApiTestCase):

    def test_api_03_001_tc_auth_002_signup_new_user(self):
        data = self.signup('+91 98765 43210', 'Test', lastName='User', email='test@test.com', dob='1990-01-01')
        self.assertTrue(data['success'])
        self.assertTrue(data['isNewUser'])
        self.assertTrue(data['token'])
        user = data['user']
        self.assertEqual(user['mobile'], '9876543210', 'Mobile must be normalised to 10 digits')
        self.assertEqual(user['fullName'], 'Test User')
        self.assertEqual(user['dob'], '1990-01-01')
        self.assertEqual(user['role'], UserProfile.Role.USER)
        self.assertFalse(user['isAdmin'])
        self.assertEqual(user['propertiesCount'], 0)

    def test_signup_again_with_same_mobile_updates_profile_and_keeps_token(self):
        first = self.signup('9876543210', 'Test')
        second = self.signup('09876543210', 'Renamed', email='new@test.com')
        self.assertFalse(second['isNewUser'])
        self.assertEqual(second['token'], first['token'])
        self.assertEqual(second['user']['firstName'], 'Renamed')
        self.assertEqual(UserProfile.objects.filter(mobile='9876543210').count(), 1)

    def test_neg_val_001_002_003_signup_validation(self):
        for payload, error in (
            ({'mobile': '123456789', 'firstName': 'Test'}, '10-digit'),
            ({'mobile': 'abcdefghij', 'firstName': 'Test'}, '10-digit'),
            ({'mobile': '9876543210', 'firstName': '   '}, 'First Name'),
        ):
            data = self.post_json('/api/v1/auth/signup', payload, expected_status=400)
            self.assertFalse(data['success'])
            self.assertIn(error, data['error'])
        self.assertFalse(UserProfile.objects.filter(role=UserProfile.Role.USER).exists())

    def test_api_03_002_tc_auth_003_login_existing_user(self):
        token = self.signup('9876543210', 'Test')['token']
        data = self.post_json('/api/v1/auth/login', {'mobile': '9876543210'})
        self.assertTrue(data['success'])
        self.assertEqual(data['token'], token)
        self.assertIn('Welcome back', data['message'])

    def test_api_03_003_tc_auth_004_login_unregistered_mobile(self):
        data = self.post_json('/api/v1/auth/login', {'mobile': '1111111111'}, expected_status=404)
        self.assertFalse(data['success'])
        self.assertTrue(data['requiresSignup'])

    def test_neg_val_004_tc_auth_005_login_with_invalid_mobile(self):
        for mobile in ('', '12345', 'abcdefghij'):
            data = self.post_json('/api/v1/auth/login', {'mobile': mobile}, expected_status=400)
            self.assertFalse(data['success'])

    def test_deactivated_user_cannot_login_or_use_token(self):
        token = self.signup('9876543210', 'Test')['token']
        UserProfile.objects.filter(mobile='9876543210').update(is_active=False)
        self.post_json('/api/v1/auth/login', {'mobile': '9876543210'}, expected_status=404)
        self.get_json('/api/v1/auth/me', expected_status=401, **bearer(token))

    def test_api_03_004_tc_auth_006_default_admin_login(self):
        # Admin login without password fails
        data_empty = self.post_json('/api/v1/auth/admin-login', {'mobile': ADMIN_MOBILE}, expected_status=401)
        self.assertFalse(data_empty['success'])
        self.assertIn('Invalid Admin password', data_empty['error'])

        # Admin login with wrong password fails
        data_wrong = self.post_json('/api/v1/auth/admin-login', {'mobile': ADMIN_MOBILE, 'password': 'WrongPassword'}, expected_status=401)
        self.assertFalse(data_wrong['success'])
        self.assertIn('Invalid Admin password', data_wrong['error'])

        # Admin login with correct password succeeds
        data = self.post_json('/api/v1/auth/admin-login', {'mobile': ADMIN_MOBILE, 'password': 'Kp@11111'})
        self.assertTrue(data['success'])
        self.assertEqual(data['user']['role'], UserProfile.Role.ADMIN)
        self.assertTrue(data['user']['isAdmin'])

    def test_api_03_005_tc_auth_007_regular_user_cannot_use_admin_login(self):
        self.signup('9876543210', 'Test')
        data = self.post_json('/api/v1/auth/admin-login', {'mobile': '9876543210', 'password': 'Kp@11111'}, expected_status=403)
        self.assertFalse(data['success'])
        self.assertIn('not authorized', data['error'])

    def test_api_03_006_tc_auth_008_me_with_bearer_and_alternate_token_transports(self):
        token = self.signup('9876543210', 'Test')['token']
        self.assertEqual(self.get_json('/api/v1/auth/me', **bearer(token))['user']['mobile'], '9876543210')
        self.assertTrue(self.get_json('/api/v1/auth/me', HTTP_X_AUTH_TOKEN=token)['success'])
        self.assertTrue(self.get_json(f'/api/v1/auth/me?token={token}')['success'])

    def test_api_03_007_sec_api_001_002_me_requires_valid_token(self):
        self.assertFalse(self.get_json('/api/v1/auth/me', expected_status=401)['success'])
        self.get_json('/api/v1/auth/me', expected_status=401, **bearer('not-a-real-token'))

    def test_api_03_008_tc_auth_009_update_profile(self):
        token = self.signup('9876543210', 'Test', lastName='User')['token']
        data = self.put_json(
            '/api/v1/auth/me',
            {'firstName': 'Updated', 'email': 'updated@test.com', 'dob': '15-08-1992'},
            **bearer(token),
        )
        self.assertEqual(data['user']['firstName'], 'Updated')
        self.assertEqual(data['user']['lastName'], 'User', 'Omitted fields must be left unchanged')
        self.assertEqual(data['user']['email'], 'updated@test.com')
        self.assertEqual(data['user']['dob'], '1992-08-15')
        self.put_json('/api/v1/auth/me', {'firstName': 'X'}, expected_status=401)

    def test_email_otp_send_and_verify_success(self):
        # 1. Send OTP
        res = self.post_json('/api/v1/auth/email/send-otp', {'email': 'investor.unit@test.com'})
        self.assertTrue(res['success'])
        dev_otp = res.get('devOtp')
        self.assertTrue(bool(dev_otp))

        # 2. Verify with valid OTP
        verify_res = self.post_json('/api/v1/auth/email/verify-otp', {'email': 'investor.unit@test.com', 'otp': dev_otp})
        self.assertTrue(verify_res['success'])
        self.assertTrue(verify_res['isNewUser'])
        self.assertTrue(bool(verify_res['token']))
        self.assertEqual(verify_res['user']['email'], 'investor.unit@test.com')

    def test_email_otp_throttling_cooldown(self):
        # Send first OTP
        res1 = self.post_json('/api/v1/auth/email/send-otp', {'email': 'throttle.user@test.com'})
        self.assertTrue(res1['success'])

        # Immediate resend should return 429
        res2 = self.post_json('/api/v1/auth/email/send-otp', {'email': 'throttle.user@test.com'}, expected_status=429)
        self.assertTrue(res2['throttled'])
        self.assertIn('Please wait', res2['error'])

    def test_email_otp_failed_attempts_lockout(self):
        res = self.post_json('/api/v1/auth/email/send-otp', {'email': 'lockout.user@test.com'})
        self.assertTrue(res['success'])

        # Attempt 1 wrong
        r1 = self.post_json('/api/v1/auth/email/verify-otp', {'email': 'lockout.user@test.com', 'otp': '000000'}, expected_status=400)
        self.assertIn('2 attempt(s) remaining', r1['error'])

        # Attempt 2 wrong
        r2 = self.post_json('/api/v1/auth/email/verify-otp', {'email': 'lockout.user@test.com', 'otp': '000000'}, expected_status=400)
        self.assertIn('1 attempt(s) remaining', r2['error'])

        # Attempt 3 wrong -> locked
        r3 = self.post_json('/api/v1/auth/email/verify-otp', {'email': 'lockout.user@test.com', 'otp': '000000'}, expected_status=400)
        self.assertIn('Too many failed attempts', r3['error'])

    def test_signup_with_email_otp_verification(self):
        email = 'signup.otp.user@test.com'
        mobile = '9876500001'
        send_res = self.post_json('/api/v1/auth/email/send-otp', {'email': email})
        self.assertTrue(send_res['success'])
        dev_otp = send_res.get('devOtp')
        self.assertTrue(bool(dev_otp))

        # Test signup with invalid OTP
        bad_signup = self.post_json('/api/v1/auth/signup', {
            'mobile': mobile,
            'firstName': 'Suresh',
            'lastName': 'Sharma',
            'email': email,
            'otp': '999999'
        }, expected_status=400)
        self.assertFalse(bad_signup['success'])
        self.assertIn('Incorrect email verification code', bad_signup['error'])

        # Test signup with valid OTP
        good_signup = self.post_json('/api/v1/auth/signup', {
            'mobile': mobile,
            'firstName': 'Suresh',
            'lastName': 'Sharma',
            'email': email,
            'otp': dev_otp
        })
        self.assertTrue(good_signup['success'])
        self.assertTrue(good_signup['isNewUser'])
        self.assertEqual(good_signup['user']['email'], email)
        self.assertEqual(good_signup['user']['mobile'], mobile)
        self.assertEqual(good_signup['user']['fullName'], 'Suresh Sharma')
