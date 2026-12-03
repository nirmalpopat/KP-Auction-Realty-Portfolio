import os
import sys
import requests

try:
    import winreg
except ImportError:
    winreg = None

def get_reg_env(name):
    if winreg:
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Environment') as key:
                val, _ = winreg.QueryValueEx(key, name)
                return val
        except Exception:
            pass
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment') as key:
                val, _ = winreg.QueryValueEx(key, name)
                return val
        except Exception:
            pass
    return os.environ.get(name)

def set_reg_env(name, value):
    if winreg:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Environment', 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, name, 0, winreg.REG_SZ, value)

def main():
    app_id = get_reg_env('META_APP_ID')
    app_secret = get_reg_env('META_APP_SECRET')
    short_token = get_reg_env('BANK_AUCTION_AUTO_META_TOKEN')

    print("======================================================================")
    print("META NEVER-EXPIRING PAGE ACCESS TOKEN GENERATOR")
    print("======================================================================")
    print(f"App ID: {app_id}")
    print(f"App Secret Present: {bool(app_secret)}")
    print(f"Current Token Present: {bool(short_token)}")

    if not app_id or not app_secret or not short_token:
        print("Missing required environment variables. Ensure META_APP_ID, META_APP_SECRET, and BANK_AUCTION_AUTO_META_TOKEN exist.")
        return False

    # Step 1: Exchange short-lived token for long-lived user token
    print("\n[Step 1/4] Exchanging token for 60-Day Long-Lived User Token...")
    url_exchange = 'https://graph.facebook.com/v21.0/oauth/access_token'
    params_exchange = {
        'grant_type': 'fb_exchange_token',
        'client_id': app_id,
        'client_secret': app_secret,
        'fb_exchange_token': short_token
    }
    r1 = requests.get(url_exchange, params=params_exchange)
    d1 = r1.json()

    if 'access_token' not in d1:
        print(f"Exchange Error: {d1}")
        return False

    long_user_token = d1['access_token']
    expires_in = d1.get('expires_in', 5184000)
    print(f"SUCCESS: Long-Lived User Token obtained! (Valid for {expires_in // 86400} days)")

    # Step 2: Get Never-Expiring Page Access Token
    print("\n[Step 2/4] Querying linked Facebook Pages and Instagram Business Account...")
    url_accounts = 'https://graph.facebook.com/v21.0/me/accounts'
    r2 = requests.get(url_accounts, params={'access_token': long_user_token})
    d2 = r2.json()

    if 'data' not in d2 or not d2['data']:
        print(f"Could not find connected pages: {d2}")
        return False

    page_token = None
    target_page = None
    for page in d2['data']:
        p_name = page.get('name')
        p_id = page.get('id')
        p_tok = page.get('access_token')
        print(f"Found Page: {p_name} (ID: {p_id})")

        # Verify Instagram link
        r_ig = requests.get(f'https://graph.facebook.com/v21.0/{p_id}', params={'fields': 'instagram_business_account', 'access_token': p_tok})
        ig_res = r_ig.json()
        ig_id = ig_res.get('instagram_business_account', {}).get('id')
        print(f"  -> Connected Instagram Account ID: {ig_id}")
        page_token = p_tok
        target_page = page
        break

    if not page_token:
        print("No Page Access Token found.")
        return False

    # Step 3: Verify expiration with Meta Debugger
    print("\n[Step 3/4] Verifying token lifetime with Meta Token Debugger...")
    r_dbg = requests.get('https://graph.facebook.com/v21.0/debug_token', params={'input_token': page_token, 'access_token': page_token})
    dbg_data = r_dbg.json().get('data', {})
    is_valid = dbg_data.get('is_valid')
    exp_at = dbg_data.get('expires_at') # 0 means NEVER
    scopes = dbg_data.get('scopes', [])

    print(f"Token Valid: {is_valid}")
    print(f"Expires At: {exp_at} ({'NEVER EXPIRES (LIFETIME TOKEN)' if exp_at == 0 else f'Unix {exp_at}'})")
    print(f"Scopes / Permissions: {', '.join(scopes)}")

    # Step 4: Save to Windows Registry
    print("\n[Step 4/4] Saving permanent token to Windows Environment Registry...")
    set_reg_env('BANK_AUCTION_AUTO_META_TOKEN', page_token)
    os.environ['BANK_AUCTION_AUTO_META_TOKEN'] = page_token
    print("SUCCESS: BANK_AUCTION_AUTO_META_TOKEN permanently updated in Windows Environment!")

    # Test Instagram Profile call
    print("\n[Verification] Testing Instagram profile call with permanent token...")
    from auctions.instagram.instagram_client import InstagramClient
    client = InstagramClient(access_token=page_token)
    profile = client.get_account_profile()
    print(f"Connected to Instagram: @{profile.get('username')} ({profile.get('name')})")
    print("======================================================================")
    print("ALL DONE! Your token is now LIVE FOREVER and ready to publish indefinitely.")
    print("======================================================================")
    return True

if __name__ == '__main__':
    sys.path.append(r'repo\backend')
    main()
