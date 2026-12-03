import os
import sys
import time
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(backend_dir))

from auctions.instagram.instagram_client import InstagramClient

def publish_series(series_key):
    client = InstagramClient()
    if not client.access_token:
        print("[ERROR] Meta Access Token not found in BANK_AUCTION_AUTO_META_TOKEN!")
        return False

    profile = client.get_account_profile()
    if "error" in profile:
        print(f"[ERROR] Meta API error: {profile['error']}")
        return False

    username = profile.get("username", "bankauctions_deals")
    print(f"Connected to Instagram Account: @{username} (ID: {profile.get('id')})")

    series_dir = Path(f"branding/highlights/full_series/{series_key}")
    if not series_dir.exists():
        print(f"[ERROR] Series directory not found: {series_dir}")
        return False

    story_files = sorted(list(series_dir.glob("story_*.jpg")))
    print(f"\nPublishing {len(story_files)} stories for '{series_key}' to Instagram Stories...")

    published_ids = []
    for i, s_file in enumerate(story_files, 1):
        print(f"[{i}/{len(story_files)}] Uploading & Publishing: {s_file.name}...")
        try:
            story_id = client.publish_story(str(s_file))
            print(f"  ✓ Published Story ID: {story_id}")
            published_ids.append((s_file.name, story_id))
            if i < len(story_files):
                print("  Waiting 8s before next story to adhere to Meta rate limits...")
                time.sleep(8)
        except Exception as e:
            print(f"  ✗ Failed to publish {s_file.name}: {e}")

    print(f"\n[DONE] Successfully published {len(published_ids)} stories to @{username}!")
    print("\nNext Steps inside the Instagram App:")
    print("1. Open Instagram on your phone.")
    print("2. View your active stories.")
    print("3. Tap 'Highlight' (Heart icon) at the bottom.")
    print(f"4. Select 'New Highlight', name it 'LEARN', and add all {len(published_ids)} stories!")
    print("5. Tap 'Edit Cover' and set the matching gold emblem cover from 'branding/highlights/covers/02_learn_cover.jpg'.")
    return True

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "02_learn"
    publish_series(target)
