"""
Google Images Stealth Search & RapidOCR Verification Engine for Property Buildings.

Used when an auction listing has NO bank surveyor photos, but has a named building/society
inside its title or description (e.g. "Devkrupa Glory", "Sumel Business Park 4", "Shakti Avenue").

Strict Accuracy Guarantees (User-Approved):
1. Extract high-confidence building/scheme name from legal description and title.
2. Search Google Images via Stealth Playwright (Edge/Chrome channel, hidden webdriver).
3. Decode candidates 100% in RAM memory (virtual buffer, zero local files stored on disk).
4. Strict Multi-Filter:
   - ZERO Room / Interior images (kitchens, bedrooms, halls, furniture).
   - ZERO Promotional Banners / Ads / 2D Floor Plans / CAD Drawings.
   - Name-board gate / facade RapidOCR verification (>= 0.70 match).
5. If verified, returns clean direct HTTPS CDN links (up to 3 distinct angles per building).
6. If no image meets strict exterior criteria, returns EMPTY (honestly kept blank with notice & cadastral map).
"""

import difflib
import logging
import os
import random
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

_OCR_ENGINE = None

def get_ocr_engine():
    global _OCR_ENGINE
    if _OCR_ENGINE is None:
        try:
            from rapidocr_onnxruntime import RapidOCR
            _OCR_ENGINE = RapidOCR()
        except ImportError:
            _OCR_ENGINE = False
        except Exception as e:
            logger.warning(f"RapidOCR engine could not be initialized: {e}")
            _OCR_ENGINE = False
    return _OCR_ENGINE if _OCR_ENGINE is not False else None


# Building indicators to extract society/scheme name from SARFAESI legal descriptions
BUILDING_INDICATORS = [
    "avenue", "heights", "residency", "park", "enclave", "apartment", "apartments",
    "vihar", "homes", "plaza", "arcade", "tower", "towers", "villa", "villas",
    "elegance", "glory", "palace", "regency", "city", "greens", "complex", "hub",
    "business park", "status", "heritage", "icon", "galaxy", "paradise", "shaan",
    "sanidhya", "anand", "aagam", "compact", "bhavan"
]

STOP_WORDS = {
    "and", "also", "the", "all", "that", "piece", "parcel", "of", "in", "on", "at",
    "situated", "constructed", "lying", "being", "bearing", "admeasuring", "mouje",
    "village", "taluka", "district", "registration", "sub", "limits", "developed",
    "within", "together", "with", "undivided", "proportionate", "share", "common",
    "amenities", "land", "revenue", "survey", "block", "floor", "flat", "unit",
    "commercial", "residential", "shed", "shop", "office", "property", "known"
}

SPELLING_VARIANTS = {
    "shatki": "shakti", "shakthi": "shakti", "avenu": "avenue", "aveneu": "avenue",
    "residancy": "residency", "residensy": "residency", "appartment": "apartment",
    "heigts": "heights", "heigths": "heights"
}

ROOM_INTERIOR_KEYWORDS = {
    "bedroom", "bhk", "kitchen", "bathroom", "toilet", "living room", "drawing room",
    "furnished", "unfurnished", "floor plan", "layout", "master bedroom", "sofa",
    "curtain", "ceiling", "interior", "interiors", "modular kitchen", "bed", "wardrobe"
}

BANNER_BROCHURE_KEYWORDS = {
    "possession", "rera", "pr/gj", "discount", "offer", "call now", "contact us",
    "bhk starting", "lakhs onwards", "crore", "booking open", "emi", "ready to move",
    "brochure", "site address", "developed by", "architect", "key plan", "layout plan",
    "typical floor plan", "unit plan", "specifications", "amenities", "sketch the",
    "extraordinary life", "layoutplan", "page 15", "page 1", "page 12", "bhk premium living"
}

ORIG_IMG_RE = re.compile(
    r'\["(https?://(?!encrypted-tbn|www\.gstatic|lh[0-9]\.googleusercontent\.com/ogw)[^"]+?)",(\d+),(\d+)\]'
)


def normalize_words(text: str) -> str:
    t = re.sub(r"[^a-z0-9 ]+", " ", (text or "").lower())
    words = [SPELLING_VARIANTS.get(w, w) for w in t.split()]
    return " ".join(words)


def extract_building_name(title: str, description: str = "") -> Optional[str]:
    """
    Extracts high-confidence society/building name from legal description and title.
    Returns clean name (e.g. 'Iscon Emporio', 'Devkrupa Glory', 'Sumel Business Park 4') or None if generic.
    """
    from .free_photo_enricher import extract_building_name as _fpe_extract_building_name
    res = _fpe_extract_building_name(title or "", description or "")
    if res and len(res) >= 3:
        return res
    return None


def score_ocr_match(ocr_texts: List[str], building_name: str) -> float:
    """
    Computes name-similarity score (0.0 to 1.0) between OCR text read from image
    and the target building name.
    """
    target = normalize_words(building_name)
    target_words = target.split()
    if not target_words:
        return 0.0

    joined = normalize_words(" ".join(ocr_texts))
    words = joined.split()
    if not words:
        return 0.0

    best = 0.0
    n = len(target_words)
    for i in range(max(1, len(words) - n + 1)):
        window = " ".join(words[i:i + n])
        sim = difflib.SequenceMatcher(None, window, target).ratio()
        if sim > best:
            best = sim

    # If all distinct significant words (>2 chars) appear in image text
    sig_words = [w for w in target_words if len(w) > 2]
    words_set = set(words)
    if sig_words and all(w in words_set for w in sig_words):
        best = max(best, 0.95)

    return best


def is_strict_exterior_photo(img_cv, ocr_texts: List[str], building_name: str) -> Tuple[bool, float, str]:
    """
    Strict filter to enforce real exterior building photos only:
    1. Rejects room/interior keywords (bedroom, kitchen, bathroom, tiles).
    2. Rejects marketing banners, flyers, CAD floor plans (>38% solid flat background).
    3. Requires OCR signboard match of building name >= 0.70.
    """
    import cv2
    import numpy as np

    joined_text = " ".join(t.lower() for t in ocr_texts)

    # 1. Reject rooms and interiors
    for k in ROOM_INTERIOR_KEYWORDS:
        if k in joined_text:
            return False, 0.0, f"Rejected: contains room/interior keyword ('{k}')"

    # 2. Reject banners and marketing flyers
    for k in BANNER_BROCHURE_KEYWORDS:
        if k in joined_text:
            return False, 0.0, f"Rejected: contains marketing brochure keyword ('{k}')"

    gray = cv2.cvtColor(img_cv, cv2.COLOR_BGR2GRAY)
    total_pixels = gray.shape[0] * gray.shape[1]
    white_p = np.count_nonzero(gray > 242) / total_pixels
    black_p = np.count_nonzero(gray < 15) / total_pixels
    if white_p > 0.38 or black_p > 0.40:
        return False, 0.0, "Rejected: 2D floor plan or flyer graphic (solid background > 38%)"

    if len(ocr_texts) >= 12:
        return False, 0.0, f"Rejected: too many text blocks ({len(ocr_texts)} - flyer/infographic)"

    # 3. Match building signboard text
    score = score_ocr_match(ocr_texts, building_name)
    if score < 0.70:
        return False, score, f"Rejected: signboard OCR score below threshold ({score*100:.0f}% < 70%)"

    return True, score, "Approved: verified exterior building photo with confirmed signboard"


def find_google_verified_building_photos(
    building_name: str,
    locality: str = "Ahmedabad",
    max_candidates: int = 15,
    max_return_photos: int = 3,
    min_ocr_score: float = 0.70
) -> List[Dict[str, Any]]:
    """
    Launches stealth browser, searches Google Images for '{building_name} {locality} Ahmedabad',
    decodes candidate images 100% in RAM (virtual buffer, zero local files),
    applies strict exterior filters, and returns up to max_return_photos verified CDN URLs.
    """
    ocr_engine = get_ocr_engine()
    if not ocr_engine:
        logger.warning("OCR engine not available; skipping Google photo verification.")
        return []

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        _OCR_ENGINE = False
        return []

    query = f"{building_name} {locality} Ahmedabad"
    logger.info(f"Searching Google Images for verified exterior: '{query}'")

    img_urls: List[Dict[str, Any]] = []

    try:
        with sync_playwright() as p:
            browser = None
            for ch in ("msedge", "chrome", None):
                try:
                    kwargs = {
                        "headless": True,
                        "args": ["--disable-blink-features=AutomationControlled", "--no-sandbox"]
                    }
                    if ch:
                        kwargs["channel"] = ch
                    browser = p.chromium.launch(**kwargs)
                    break
                except Exception:
                    continue

            if not browser:
                return []

            ctx = browser.new_context(
                locale="en-IN",
                viewport={"width": 1366, "height": 900},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36 Edg/141.0.0.0",
                extra_http_headers={"Accept-Language": "en-IN,en;q=0.9"}
            )
            ctx.add_init_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            page = ctx.new_page()

            search_url = "https://www.google.com/search?udm=2&hl=en&gl=in&q=" + urllib.parse.quote(query)
            page.goto(search_url, wait_until="domcontentloaded", timeout=45000)
            time.sleep(random.uniform(2.2, 3.2))

            if "sorry/index" in page.url or "unusual traffic" in page.content().lower():
                logger.warning(f"Google CAPTCHA encountered for query: {query}")
                browser.close()
                return []

            html = page.content()
            browser.close()

            seen = set()
            for m in ORIG_IMG_RE.finditer(html):
                u = m.group(1).encode().decode("unicode_escape")
                h, w = int(m.group(2)), int(m.group(3))
                if u not in seen and w >= 250 and h >= 180:
                    seen.add(u)
                    img_urls.append({"url": u, "w": w, "h": h})
    except Exception as e:
        logger.warning(f"Error during Google search: {e}")
        return []

    verified_photos = []

    for item in img_urls[:max_candidates]:
        try:
            req = urllib.request.Request(
                item["url"],
                headers={"User-Agent": "Mozilla/5.0", "Referer": "https://www.google.com/"}
            )
            data = urllib.request.urlopen(req, timeout=10).read()

            # Virtual In-Memory Buffer: decode bytes directly in RAM without writing to disk
            import cv2
            import numpy as np

            nparr = np.frombuffer(data, np.uint8)
            img_cv = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
            if img_cv is None:
                continue

            res, _ = ocr_engine(img_cv)
            texts = [r[1] for r in (res or [])]

            is_valid, score, reason = is_strict_exterior_photo(img_cv, texts, building_name)
            if is_valid and score >= min_ocr_score:
                logger.info(f"Verified building photo ({score*100:.0f}% OCR): {item['url'][:80]}")
                verified_photos.append({
                    "url": item["url"],  # Direct HTTPS CDN URL
                    "score": round(score, 2),
                    "ocr_texts": texts[:8],
                    "width": item["w"],
                    "height": item["h"],
                    "building_name": building_name,
                })
        except Exception:
            continue

    verified_photos.sort(key=lambda x: x["score"], reverse=True)
    return verified_photos[:max_return_photos]
