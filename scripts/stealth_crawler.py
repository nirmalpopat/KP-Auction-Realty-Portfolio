"""
BankAuction.AI - High-Performance Stealth Scraping, Per-Domain Pacer & Parallel Asset Engine
============================================================================================
Provides:
1. Per-Domain Adaptive Rate Limiter (`DomainPacer`) with human jitter so independent domains
   can be queried concurrently while strictly pacing requests to any single host.
2. Persistent 24-hour CDN Verification Ledger (`repo/data/cdn_verification_cache.json`) so
   verified HTTPS image URLs do not trigger redundant network round-trips across delta syncs.
3. Realistic browser fingerprint rotation (`Sec-Ch-Ua` dynamically matched to `User-Agent`).
4. Integration with `auctions.accuracy_engine` for Hard Veto Gates (`VETO_1..VETO_4`).
"""

import json
import os
import re
import sys
import time
import random
import threading
from pathlib import Path
from urllib.parse import urlparse
from typing import List, Dict, Tuple, Optional, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT_DIR = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from auctions.accuracy_engine import validate_photo_provenance

# Realistic modern desktop browser User-Agents with matching Sec-Ch-Ua metadata
REALISTIC_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/155.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/123.0.0.0 Safari/537.36 Edg/123.0.0.0",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:125.0) Gecko/20100101 Firefox/125.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
]

_thread_local = threading.local()


class DomainPacer:
    """
    Thread-safe per-domain token-bucket pacer with human jitter.
    Ensures requests to the same hostname respect polite delays while allowing
    requests to different hostnames to proceed without global blocking.
    """
    def __init__(self):
        self._locks: Dict[str, threading.Lock] = {}
        self._last_ts: Dict[str, float] = {}
        self._global_lock = threading.Lock()

    def wait_for_domain(self, url_or_host: str, min_s: float = 1.1, max_s: float = 2.2) -> float:
        host = urlparse(url_or_host).netloc.lower() if "://" in str(url_or_host) else str(url_or_host).lower()
        host = host or "default"
        with self._global_lock:
            if host not in self._locks:
                self._locks[host] = threading.Lock()
                self._last_ts[host] = 0.0
            dom_lock = self._locks[host]

        with dom_lock:
            now = time.time()
            target_gap = random.uniform(min_s, max_s)
            elapsed = now - self._last_ts[host]
            slept = 0.0
            if self._last_ts[host] > 0 and elapsed < target_gap:
                slept = target_gap - elapsed
                time.sleep(slept)
            self._last_ts[host] = time.time()
            return slept


DOMAIN_PACER = DomainPacer()

# Persistent 24-hour CDN Verification Ledger
CDN_CACHE_PATH = ROOT_DIR / "data" / "cdn_verification_cache.json"
_CDN_CACHE_LOCK = threading.Lock()
_CDN_CACHE_MEM: Optional[Dict[str, Dict[str, object]]] = None
CDN_CACHE_TTL_SECONDS = 86400  # 24 hours


def _load_cdn_cache() -> Dict[str, Dict[str, object]]:
    global _CDN_CACHE_MEM
    with _CDN_CACHE_LOCK:
        if _CDN_CACHE_MEM is not None:
            return _CDN_CACHE_MEM
        if CDN_CACHE_PATH.exists():
            try:
                _CDN_CACHE_MEM = json.loads(CDN_CACHE_PATH.read_text(encoding="utf-8"))
                return _CDN_CACHE_MEM
            except Exception:
                pass
        _CDN_CACHE_MEM = {}
        return _CDN_CACHE_MEM


def save_cdn_verification_cache() -> None:
    with _CDN_CACHE_LOCK:
        if _CDN_CACHE_MEM is not None:
            CDN_CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
            CDN_CACHE_PATH.write_text(json.dumps(_CDN_CACHE_MEM, indent=2), encoding="utf-8")


def get_thread_session() -> requests.Session:
    """Returns or creates a thread-local requests.Session with connection pooling and retry adapter."""
    if not hasattr(_thread_local, "session"):
        session = requests.Session()
        retries = Retry(
            total=3,
            backoff_factor=1.5,
            status_forcelist=[429, 500, 502, 503, 504],
            raise_on_status=False,
        )
        adapter = HTTPAdapter(max_retries=retries, pool_connections=15, pool_maxsize=30)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        _thread_local.session = session
    return _thread_local.session


def get_stealth_headers(referer: Optional[str] = None, is_image: bool = False) -> Dict[str, str]:
    """Generates authentic browser headers with dynamically matched Sec-Ch-Ua client hints."""
    ua = random.choice(REALISTIC_USER_AGENTS)
    headers = {
        "User-Agent": ua,
        "Accept-Language": "en-US,en;q=0.9,hi;q=0.8,gu;q=0.7",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"Macintosh"' if "Macintosh" in ua else '"Windows"',
    }

    ver_m = re.search(r"Chrome/(\d+)", ua)
    if ver_m:
        v = ver_m.group(1)
        headers["Sec-Ch-Ua"] = f'"Google Chrome";v="{v}", "Chromium";v="{v}", "Not(A:Brand";v="24"'

    if is_image:
        headers["Accept"] = "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8"
        headers["Sec-Fetch-Dest"] = "image"
        headers["Sec-Fetch-Mode"] = "no-cors"
        headers["Sec-Fetch-Site"] = "cross-site"
    else:
        headers["Accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8"
        headers["Sec-Fetch-Dest"] = "document"
        headers["Sec-Fetch-Mode"] = "navigate"
        headers["Sec-Fetch-Site"] = "same-origin" if referer else "none"
        headers["Sec-Fetch-User"] = "?1"
        headers["Upgrade-Insecure-Requests"] = "1"

    if referer:
        headers["Referer"] = referer

    return headers


def polite_sleep(min_s: float = 1.2, max_s: float = 3.0, url_or_domain: Optional[str] = None) -> float:
    """Executes a per-domain or global randomized jitter sleep to mimic natural human pacing."""
    if url_or_domain:
        return DOMAIN_PACER.wait_for_domain(url_or_domain, min_s=min_s, max_s=max_s)
    sleep_duration = random.uniform(min_s, max_s)
    time.sleep(sleep_duration)
    return sleep_duration


def download_single_asset(
    url: str,
    dest_path: Path,
    min_size_bytes: int = 1000,
    referer: Optional[str] = None,
    jitter_range: Tuple[float, float] = (0.2, 0.6),
    timeout: int = 15,
) -> Tuple[bool, str, int]:
    """
    Downloads a single asset (photo, PDF, document) using thread-pooled session
    with per-domain jitter, size validation, and atomic writing.
    """
    dest_path = Path(dest_path)
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    if dest_path.exists() and dest_path.stat().st_size >= min_size_bytes:
        return True, "ALREADY_CACHED", dest_path.stat().st_size

    if jitter_range and jitter_range[1] > 0:
        DOMAIN_PACER.wait_for_domain(url, min_s=jitter_range[0], max_s=jitter_range[1])

    session = get_thread_session()
    headers = get_stealth_headers(referer=referer, is_image=True)

    temp_path = dest_path.with_suffix(dest_path.suffix + f".tmp_{os.getpid()}_{random.randint(1000, 9999)}")
    try:
        r = session.get(url, headers=headers, timeout=timeout, stream=True)
        if r.status_code == 200:
            bytes_written = 0
            with open(temp_path, "wb") as f:
                for chunk in r.iter_content(chunk_size=16384):
                    if chunk:
                        f.write(chunk)
                        bytes_written += len(chunk)

            if bytes_written >= min_size_bytes:
                if temp_path.exists():
                    if dest_path.exists():
                        dest_path.unlink()
                    temp_path.rename(dest_path)
                return True, "DOWNLOADED", bytes_written
            else:
                if temp_path.exists():
                    temp_path.unlink()
                return False, f"TOO_SMALL ({bytes_written} bytes)", 0
        elif r.status_code in (429, 503):
            backoff = random.uniform(2.5, 5.0)
            time.sleep(backoff)
            r2 = session.get(url, headers=headers, timeout=timeout)
            if r2.status_code == 200 and len(r2.content) >= min_size_bytes:
                dest_path.write_bytes(r2.content)
                return True, "DOWNLOADED_AFTER_BACKOFF", len(r2.content)
            return False, f"HTTP_{r.status_code}_RATE_LIMITED", 0
        else:
            return False, f"HTTP_{r.status_code}", 0
    except Exception as e:
        if temp_path.exists():
            try:
                temp_path.unlink()
            except Exception:
                pass
        return False, f"ERROR: {str(e)[:60]}", 0


def parallel_download_assets(
    download_tasks: List[Tuple[str, Path, Optional[str]]],
    max_workers: int = 5,
    min_size_bytes: int = 1000,
    jitter_range: Tuple[float, float] = (0.2, 0.6),
    on_progress: Optional[Callable[[int, int, str, bool], None]] = None,
) -> Dict[str, int]:
    total = len(download_tasks)
    stats = {"cached": 0, "downloaded": 0, "failed": 0, "total_bytes": 0}
    completed = 0

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_map = {
            executor.submit(download_single_asset, url, dest, min_size_bytes, ref, jitter_range): (url, dest)
            for url, dest, ref in download_tasks
        }

        for future in as_completed(future_map):
            completed += 1
            url, dest = future_map[future]
            try:
                success, status, size = future.result()
                if success:
                    if status == "ALREADY_CACHED":
                        stats["cached"] += 1
                    else:
                        stats["downloaded"] += 1
                    stats["total_bytes"] += size
                else:
                    stats["failed"] += 1

                if on_progress:
                    on_progress(completed, total, dest.name, success)
            except Exception:
                stats["failed"] += 1

    return stats


def fetch_page_stealth(
    url: str,
    referer: Optional[str] = None,
    min_delay: float = 1.2,
    max_delay: float = 2.5,
    timeout: int = 15,
) -> Optional[requests.Response]:
    """Performs an anti-bot per-domain paced HTTP GET with realistic headers."""
    session = get_thread_session()
    headers = get_stealth_headers(referer=referer, is_image=False)
    DOMAIN_PACER.wait_for_domain(url, min_s=min_delay, max_s=max_delay)

    try:
        r = session.get(url, headers=headers, timeout=timeout, verify=False)
        if r.status_code == 429:
            backoff_sec = random.uniform(4.0, 7.0)
            time.sleep(backoff_sec)
            headers = get_stealth_headers(referer=referer, is_image=False)
            r = session.get(url, headers=headers, timeout=timeout, verify=False)
        return r
    except Exception:
        return None


def verify_cdn_image_link_stealth(
    url: str,
    referer: Optional[str] = None,
    jitter_range: Tuple[float, float] = (0.25, 0.55),
    timeout: int = 12,
    use_cache: bool = True,
) -> Dict[str, object]:
    """
    Polite, human-like CDN image link verifier (Zero Local Storage + 24h Ledger Cache).
    - Checks `cdn_verification_cache.json` first (<0.1ms cache hit).
    - On cache miss, uses standard browser GET with stream=True, reads only the first 2 KB
      into RAM to verify HTTP 200 + authentic image magic bytes (JPEG/PNG/WebP/GIF),
      then closes the stream without saving any image file to disk.
    """
    if not url or not str(url).startswith("https://"):
        return {"ok": False, "url": url, "status": 0, "reason": "NON_HTTPS_URL", "format": None, "content_length": 0}

    cache = _load_cdn_cache()
    now_ts = time.time()
    if use_cache and url in cache:
        entry = cache[url]
        if entry.get("ok") and (now_ts - float(entry.get("verified_at") or 0) < CDN_CACHE_TTL_SECONDS):
            return dict(entry)

    if jitter_range and jitter_range[1] > 0:
        DOMAIN_PACER.wait_for_domain(url, min_s=jitter_range[0], max_s=jitter_range[1])

    if not referer:
        if "baanknet.com" in url:
            referer = "https://baanknet.com/"
        elif "findauction.in" in url:
            referer = "https://findauction.in/"
        elif "hecta.blob.core.windows.net" in url:
            referer = "https://hecta.co/"
        elif "staticmb.com" in url:
            referer = "https://www.magicbricks.com/"
        elif "amdproperty.in" in url:
            referer = "https://amdproperty.in/"
        else:
            referer = "https://www.google.com/"

    session = get_thread_session()
    headers = get_stealth_headers(referer=referer, is_image=True)

    try:
        r = session.get(url, headers=headers, timeout=timeout, stream=True, verify=False)
        status_code = r.status_code

        if status_code in (429, 503):
            r.close()
            time.sleep(random.uniform(3.0, 5.5))
            headers = get_stealth_headers(referer=referer, is_image=True)
            r = session.get(url, headers=headers, timeout=timeout, stream=True, verify=False)
            status_code = r.status_code

        if status_code not in (200, 206):
            r.close()
            return {"ok": False, "url": url, "status": status_code, "reason": f"HTTP_{status_code}", "format": None, "content_length": 0}

        ctype = (r.headers.get("Content-Type") or "").lower()
        clen_header = int(r.headers.get("Content-Length") or 0)

        first_chunk = b""
        for chunk in r.iter_content(chunk_size=2048):
            if chunk:
                first_chunk = chunk
                break
        r.close()

        if len(first_chunk) < 64:
            return {"ok": False, "url": url, "status": status_code, "reason": "EMPTY_OR_TINY_BODY", "format": None, "content_length": len(first_chunk)}

        img_format = None
        if first_chunk[:3] == b"\xff\xd8\xff":
            img_format = "JPEG"
        elif first_chunk[:8] == b"\x89PNG\r\n\x1a\n":
            img_format = "PNG"
        elif first_chunk[:4] == b"RIFF" and first_chunk[8:12] == b"WEBP":
            img_format = "WEBP"
        elif first_chunk[:4] in (b"GIF8", b"<svg"):
            img_format = "GIF/SVG"
        elif "image/" in ctype:
            img_format = ctype.split("/")[-1].upper()[:10]

        if not img_format:
            return {"ok": False, "url": url, "status": status_code, "reason": f"NOT_IMAGE ({ctype})", "format": None, "content_length": clen_header}

        effective_size = clen_header if clen_header > 0 else len(first_chunk)
        result = {
            "ok": True,
            "url": url,
            "status": status_code,
            "reason": "LIVE_CDN_IMAGE",
            "format": img_format,
            "content_length": effective_size,
            "verified_at": now_ts,
        }
        with _CDN_CACHE_LOCK:
            cache[url] = result
        return result
    except Exception as e:
        return {"ok": False, "url": url, "status": 0, "reason": f"ERR:{str(e)[:45]}", "format": None, "content_length": 0}


def validate_photo_belongs_to_property(
    photo_url: str,
    auction_id: str = "",
    title: str = "",
    description: str = "",
    scheme_name: str = "",
) -> Tuple[bool, str]:
    """
    Delegates to the unified 4-Gate Hard Veto Engine in `auctions.accuracy_engine`.
    Ensures a photo of one property is NEVER attached to another property.
    """
    ok, code, _ = validate_photo_provenance(
        photo_url=photo_url,
        auction_id=auction_id,
        title=title,
        description=description,
        scheme_name=scheme_name,
    )
    return ok, code
