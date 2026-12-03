import os
import sys
import time
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(backend_dir))

from auctions.instagram.instagram_client import InstagramClient
from auctions.instagram.highlight_generator import HIGHLIGHT_SPECS

def publish_all_highlight_stories():
    """
    Publishes all 9 generated highlight stories to the Instagram account
    via Meta Graph API using BANK_AUCTION_AUTO_META_TOKEN.
    """
    client = InstagramClient()
    if not client.access_token:
        print("[ERROR] Meta Access Token not found! Ensure BANK_AUCTION_AUTO_META_TOKEN is set in your Windows environment.")
        return False

    print("Checking Instagram Account Access...")
    profile = client.get_account_profile()
    if "error" in profile:
        err = profile["error"]
        print(f"[ERROR] Meta API Error: {err.get('message')}")
        print(f"Error Code: {err.get('code')}, Subcode: {err.get('error_subcode')}")
        print("\nNOTE: If your token expired, refresh BANK_AUCTION_AUTO_META_TOKEN in your Windows environment.")
        return False

    print(f"[OK] Connected as: @{profile.get('username')} (ID: {profile.get('id')})")
    
    stories_dir = Path("branding/highlights/stories")
    if not stories_dir.exists():
        print(f"[ERROR] Stories directory '{stories_dir}' not found. Run highlight_generator.py first.")
        return False

    print(f"\nPublishing {len(HIGHLIGHT_SPECS)} Highlight Stories to Instagram...")
    published = []
    
    for i, spec in enumerate(HIGHLIGHT_SPECS, 1):
        filename = f"{spec['id']}_story.jpg"
        story_path = stories_dir / filename
        if not story_path.exists():
            print(f"  [SKIP] File not found: {story_path}")
            continue
        
        print(f"[{i}/{len(HIGHLIGHT_SPECS)}] Uploading Story for Highlight: {spec['title']} ({spec['subtitle']})...")
        try:
            story_id = client.publish_story(str(story_path))
            print(f"  -> Successfully Published! Story ID: {story_id}")
            published.append((spec["title"], story_id))
            # 8-second interval between stories to comply with Meta rate limits
            if i < len(HIGHLIGHT_SPECS):
                time.sleep(8)
        except Exception as e:
            print(f"  [FAIL] Failed to publish {spec['title']}: {e}")

    print(f"\n[DONE] Successfully published {len(published)} stories to @{profile.get('username')}!")
    print("\nNext Steps inside the Instagram App:")
    print("1. Open Instagram on your phone.")
    print("2. View each newly posted story and tap 'Highlight' at the bottom.")
    print("3. Add each story to its corresponding Highlight (e.g., 'PROPERTIES', 'LEARN', 'DOCUMENTS', etc.).")
    print("4. Set the matching cover photo from 'branding/highlights/covers/' for each highlight.")
    return True

if __name__ == "__main__":
    publish_all_highlight_stories()
