import sys
from pathlib import Path

# Add backend directory to path
backend_dir = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(backend_dir))

from auctions.instagram.chrome_master_renderer import render_html_story, render_with_chrome
from auctions.instagram.story_pro_generator import STORIES_DATA

def main():
    series_to_render = ['02_learn', '03_documents']

    for s_key in series_to_render:
        s_info = STORIES_DATA[s_key]
        out_dir = Path('branding/highlights/full_series') / s_key
        out_dir.mkdir(parents=True, exist_ok=True)
        
        stories = s_info['stories']
        tot = len(stories)
        print(f"\nRendering branded stories for {s_info['name']} ({tot} stories)...")
        for idx, s in enumerate(stories, 1):
            out_file = out_dir / f'story_{idx:02d}.jpg'
            html = render_html_story(s, s_info['name'], idx, tot)
            render_with_chrome(html, out_file, width=1080, height=1920)
            print(f"  ✓ Branded with KP Logo: story_{idx:02d}.jpg - {s['title'][:40]}")

    print("\n[SUCCESS] All 15 stories in 02_learn and 03_documents branded with KP Auction Reality logo!")

if __name__ == '__main__':
    main()
