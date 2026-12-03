import os
import sys
import django

sys.path.insert(0, r'e:\Projects\Bank Auction\repo\backend')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bankauction_backend.settings')
django.setup()

from rest_framework.test import APIClient
from auctions.models import Property, UserProfile, UserProperty


def main():
    client = APIClient()
    props = list(Property.objects.filter(is_website_ready=True)[:3])
    assert len(props) >= 2, 'Need at least 2 properties'
    p1, p2, p3 = props[0].auction_id, props[1].auction_id, props[2].auction_id

    # 1. Test User 1 Sign Up (Mobile, First Name, Last Name, Email, DOB - No OTP required)
    res1 = client.post('/api/v1/auth/signup', {
        'mobile': '9876543210',
        'firstName': 'Rajesh',
        'lastName': 'Patel',
        'email': 'rajesh.patel@example.com',
        'dob': '1988-05-14'
    }, format='json')
    assert res1.status_code == 200, res1.content
    data1 = res1.json()
    assert data1['success'] is True
    token1 = data1['token']
    user1_id = data1['user']['id']
    print('1. User 1 Sign Up OK:', data1['user']['fullName'], data1['user']['mobile'], data1['user']['dob'])

    # 2. Test User 2 Sign Up
    res2 = client.post('/api/v1/auth/signup', {
        'mobile': '9123456780',
        'firstName': 'Priya',
        'lastName': 'Shah',
        'email': 'priya.shah@example.com',
        'dob': '1992-11-22'
    }, format='json')
    assert res2.status_code == 200, res2.content
    data2 = res2.json()
    token2 = data2['token']
    user2_id = data2['user']['id']
    print('2. User 2 Sign Up OK:', data2['user']['fullName'], data2['user']['mobile'], data2['user']['dob'])

    # 3. User 1 saves Property 1; User 2 saves Property 2
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token1}')
    t1 = client.post('/api/v1/user/properties/toggle', {'auctionId': p1, 'action': 'add'}, format='json').json()
    assert p1 in t1['myPropertyIds']

    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token2}')
    t2 = client.post('/api/v1/user/properties/toggle', {'auctionId': p2, 'action': 'add'}, format='json').json()
    assert p2 in t2['myPropertyIds']

    # 4. Verify strict per-user property isolation
    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token1}')
    u1_props = client.get('/api/v1/user/properties').json()
    u1_ids = [item['auctionId'] for item in u1_props['data']]
    assert p1 in u1_ids and p2 not in u1_ids, f'Isolation failed for User 1: {u1_ids}'

    client.credentials(HTTP_AUTHORIZATION=f'Bearer {token2}')
    u2_props = client.get('/api/v1/user/properties').json()
    u2_ids = [item['auctionId'] for item in u2_props['data']]
    assert p2 in u2_ids and p1 not in u2_ids, f'Isolation failed for User 2: {u2_ids}'
    print(f'3. Strict Per-User Property Isolation Verified: User 1 sees {u1_ids}, User 2 sees {u2_ids}')

    # 5. Test User Login (No OTP code required)
    client.credentials()
    login_res = client.post('/api/v1/auth/login', {'mobile': '9876543210', 'otp': ''}, format='json').json()
    assert login_res['success'] is True
    assert login_res['otpVerification'] == 'BYPASSED_DEV_MODE'
    print('4. User Login (OTP Bypassed) Verified:', login_res['message'])

    # 6. Test Admin Login & Admin Users Inspection + Property Assignment
    admin_res = client.post('/api/v1/auth/admin-login', {'mobile': '9999999999', 'password': 'Kp@11111'}, format='json').json()
    assert admin_res['success'] is True
    admin_token = admin_res['token']

    client.credentials(HTTP_AUTHORIZATION=f'Bearer {admin_token}')
    assign_res = client.post(
        f'/api/v1/admin/users/{user1_id}/assign-property',
        {'auctionId': p3, 'action': 'add', 'relationshipType': 'ASSIGNED'},
        format='json'
    ).json()
    assert assign_res['success'] is True
    assert p3 in assign_res['user']['myPropertyIds']

    users_res = client.get('/api/v1/admin/users').json()
    assert users_res['success'] is True
    print('5. Admin Dashboard Summary:', users_res['summary'])
    for u in users_res['users']:
        print(f"   -> User: {u['fullName']} | Mobile: {u['mobile']} | Email: {u['email']} | DOB: {u['dob']} | Role: {u['role']} | Properties: {u['myPropertyIds']}")

    print('ALL AUTH, PER-USER PORTFOLIO & ADMIN E2E TESTS PASSED!')


if __name__ == '__main__':
    main()
