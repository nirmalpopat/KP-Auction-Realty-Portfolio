from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = ROOT / 'frontend' / 'public' / 'index.html'

text = HTML_PATH.read_text(encoding='utf-8').replace('\r\n', '\n')

# 1. Harden global isPhoto helper
old_is_photo = """    function isPhoto(src) {
      if (!src) return false;
      const s = src.toLowerCase();
      return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint') && !s.includes('/maps/');
    }"""

new_is_photo = """    function isPhoto(src) {
      if (!src) return false;
      const s = src.toLowerCase();
      return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint') && !s.includes('/maps/') && !s.includes('hecta');
    }"""

if old_is_photo in text:
    text = text.replace(old_is_photo, new_is_photo)

# 2. Harden loadProperties() so allProperties strictly contains only VERIFIED_PHOTO_FOUND properties with real camera photos
old_load = """        if (data.success && Array.isArray(data.data)) {
          allProperties = data.data;
          updateStats(allProperties);"""

new_load = """        if (data.success && Array.isArray(data.data)) {
          allProperties = data.data
            .map(p => {
              const cleanPhotos = (p.photos || []).filter(isPhoto);
              return {
                ...p,
                photos: cleanPhotos,
                imageUrl: cleanPhotos[0] || '',
                realPhotoUrl: cleanPhotos[0] || ''
              };
            })
            .filter(p =>
              p.photos.length > 0 &&
              p.imageStatus === 'VERIFIED_PHOTO_FOUND' &&
              !(p.bank || '').toLowerCase().includes('scheduled commercial bank')
            );
          updateStats(allProperties);"""

assert old_load in text, "old_load not found in index.html"
text = text.replace(old_load, new_load)

# 3. Harden renderCards() so zero notice/blueprint/cadastral templates can ever be rendered
old_render = """        const photos = (p.photos && p.photos.length > 0) ? p.photos : (p.imageUrl ? [p.imageUrl] : [`/notices/notice_${p.auctionId}.jpg`]);
        const mainPhoto = photos[0];
        const badgeInfo = getAssetBadgeInfo(mainPhoto);

        const isPhoto = (src) => {
          if (!src) return false;
          const s = src.toLowerCase();
          return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint') && !s.includes('/maps/');
        };
        const hasCameraPhotos = photos.some(isPhoto);"""

new_render = """        const isPhoto = (src) => {
          if (!src) return false;
          const s = src.toLowerCase();
          return !s.includes('notice') && !s.includes('cadastral') && !s.includes('blueprint') && !s.includes('/maps/') && !s.includes('hecta');
        };
        const photos = (p.photos || []).filter(isPhoto);
        if (photos.length === 0 || (p.bank || '').toLowerCase().includes('scheduled commercial bank')) {
          return '';
        }
        const mainPhoto = photos[0];
        const badgeInfo = getAssetBadgeInfo(mainPhoto);
        const hasCameraPhotos = true;"""

assert old_render in text, "old_render not found in index.html"
text = text.replace(old_render, new_render)

# 4. Also harden AI chat matchedProperties card renderer so it never shows notice_*.jpg cards
old_chat_cards = """        if (msg.matchedProperties && msg.matchedProperties.length > 0) {"""
new_chat_cards = """        if (msg.matchedProperties && msg.matchedProperties.length > 0) {
          msg.matchedProperties = msg.matchedProperties.filter(p => (p.photos || []).some(isPhoto) && !(p.bank || '').toLowerCase().includes('scheduled commercial bank'));
        }
        if (msg.matchedProperties && msg.matchedProperties.length > 0) {"""

if old_chat_cards in text and "msg.matchedProperties = msg.matchedProperties.filter" not in text:
    text = text.replace(old_chat_cards, new_chat_cards, 1)

HTML_PATH.write_text(text, encoding='utf-8')
for target in [ROOT / 'public' / 'index.html', ROOT / 'index.html']:
    if target.parent.exists():
        shutil.copyfile(HTML_PATH, target)

print("Successfully hardened frontend/public/index.html, public/index.html, and index.html!")
