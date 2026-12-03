"""
Shared plumbing for the per-platform availability checks in this folder.

Each `check_<platform>.py` answers one question: can we read upcoming bank-auction listings for a city
from this platform with plain, polite HTTP? It reports reachability, robots.txt permission, bot
protection and a few sample listings. Checks never solve captchas or Cloudflare challenges; a challenged
site is reported as BLOCKED.
"""
import argparse
import json
import random
import re
import sys
import time
from dataclasses import asdict, dataclass, field
from typing import Any, Callable, Dict, List, Optional
from urllib import robotparser
from urllib.parse import urlparse

import requests

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"
)

OK = "OK"
NO_LISTINGS = "NO_LISTINGS"
BLOCKED = "BLOCKED"
ROBOTS_DISALLOWED = "ROBOTS_DISALLOWED"
LOGIN_REQUIRED = "LOGIN_REQUIRED"
NOT_A_LISTING_SITE = "NOT_A_LISTING_SITE"
UNREACHABLE = "UNREACHABLE"
ERROR = "ERROR"

CHALLENGE_MARKERS = (
    "cf-chl-", "challenge-platform/h/", "<title>Just a moment", "Attention Required! | Cloudflare",
    "g-recaptcha", "hcaptcha.com/1/api.js", "Access denied | ", "Request unsuccessful. Incapsula",
)

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)


class Blocked(Exception):
    pass


class RobotsDisallowed(Exception):
    pass


@dataclass
class Listing:
    title: str
    url: str = ""
    reserve_price: Optional[float] = None
    auction_date: str = ""
    location: str = ""
    bank: str = ""


@dataclass
class CheckResult:
    platform: str
    website: str
    status: str = ERROR
    feed: str = ""
    city: str = ""
    total_found: Optional[int] = None
    listings: List[Listing] = field(default_factory=list)
    in_daily_job: bool = False
    notes: List[str] = field(default_factory=list)
    duration_seconds: float = 0.0

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class PoliteClient:
    """requests.Session with a fixed browser UA, per-host spacing, robots.txt and block detection."""

    def __init__(self, min_delay: float = 1.0, max_delay: float = 2.0, timeout: float = 25.0):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": USER_AGENT,
            "Accept-Language": "en-IN,en;q=0.9",
        })
        self.delay = (min_delay, max_delay)
        self.timeout = timeout
        self._last_hit: Dict[str, float] = {}
        self._robots: Dict[str, Optional[robotparser.RobotFileParser]] = {}

    def allowed(self, url: str) -> bool:
        parts = urlparse(url)
        origin = f"{parts.scheme}://{parts.netloc}"
        if origin not in self._robots:
            rp = robotparser.RobotFileParser()
            try:
                resp = self.session.get(origin + "/robots.txt", timeout=self.timeout)
                if resp.status_code == 200 and "html" not in resp.headers.get("content-type", ""):
                    rp.parse(resp.text.splitlines())
                else:
                    rp = None
            except requests.RequestException:
                rp = None
            self._robots[origin] = rp
        rp = self._robots[origin]
        return rp is None or rp.can_fetch(USER_AGENT, url)

    def _wait(self, host: str) -> None:
        last = self._last_hit.get(host)
        if last is not None:
            gap = random.uniform(*self.delay) - (time.monotonic() - last)
            if gap > 0:
                time.sleep(gap)
        self._last_hit[host] = time.monotonic()

    def request(self, method: str, url: str, **kwargs) -> requests.Response:
        if not self.allowed(url):
            raise RobotsDisallowed(url)
        self._wait(urlparse(url).netloc)
        kwargs.setdefault("timeout", self.timeout)
        resp = self.session.request(method, url, **kwargs)
        head = resp.text[:20000] if "text" in resp.headers.get("content-type", "") else ""
        if any(m in head for m in CHALLENGE_MARKERS) and resp.status_code in (403, 429, 503):
            raise Blocked(f"{urlparse(url).netloc} served a bot challenge (HTTP {resp.status_code})")
        if resp.status_code in (401, 403, 429):
            raise Blocked(f"{urlparse(url).netloc} refused the request (HTTP {resp.status_code})")
        return resp

    def get(self, url: str, **kwargs) -> requests.Response:
        return self.request("GET", url, **kwargs)

    def post(self, url: str, **kwargs) -> requests.Response:
        return self.request("POST", url, **kwargs)


def parse_price(text: Any) -> Optional[float]:
    """'Rs. 45,00,000.00' / '4500000' / 4500000 -> 4500000.0"""
    if text is None:
        return None
    if isinstance(text, (int, float)):
        return float(text) or None
    digits = re.sub(r"[^\d.]", "", str(text).replace(",", ""))
    try:
        return float(digits) or None
    except ValueError:
        return None


def run_check(platform: str, website: str, check: Callable[[PoliteClient, CheckResult, int], None],
              city: str = "ahmedabad", limit: int = 5, in_daily_job: bool = False) -> CheckResult:
    result = CheckResult(platform=platform, website=website, city=city, in_daily_job=in_daily_job)
    client = PoliteClient()
    start = time.monotonic()
    try:
        check(client, result, limit)
        if result.status == ERROR:
            result.status = OK if result.listings else NO_LISTINGS
    except Blocked as exc:
        result.status = BLOCKED
        result.notes.append(str(exc))
    except RobotsDisallowed as exc:
        result.status = ROBOTS_DISALLOWED
        result.notes.append(f"robots.txt disallows {exc}")
    except requests.RequestException as exc:
        result.status = UNREACHABLE
        result.notes.append(f"{type(exc).__name__}: {str(exc)[:200]}")
    except Exception as exc:
        result.status = ERROR
        result.notes.append(f"{type(exc).__name__}: {str(exc)[:200]}")
    result.duration_seconds = round(time.monotonic() - start, 1)
    return result


def print_result(result: CheckResult) -> None:
    print(f"\n{result.platform} ({result.website})")
    print(f"  status      : {result.status}")
    print(f"  feed        : {result.feed or '-'}")
    total = "unknown" if result.total_found is None else result.total_found
    print(f"  {result.city} listings found: {total}")
    print(f"  in daily job: {'yes' if result.in_daily_job else 'no'}")
    for note in result.notes:
        print(f"  note        : {note}")
    for item in result.listings:
        price = f"Rs {item.reserve_price:,.0f}" if item.reserve_price else "price n/a"
        print(f"   - {item.title[:80]} | {price} | {item.auction_date or 'date n/a'} | {item.url}")
    print(f"  took {result.duration_seconds}s")


def main(platform: str, website: str, check: Callable[[PoliteClient, CheckResult, int], None],
         in_daily_job: bool = False) -> None:
    ap = argparse.ArgumentParser(description=f"Check whether {website} listings can be read")
    ap.add_argument("--city", default="ahmedabad")
    ap.add_argument("--limit", type=int, default=5, help="Sample listings to show")
    ap.add_argument("--json", action="store_true", help="Print the result as JSON")
    args = ap.parse_args()
    result = run_check(platform, website, check, city=args.city.lower(), limit=args.limit,
                       in_daily_job=in_daily_job)
    if args.json:
        print(json.dumps(result.to_dict(), ensure_ascii=False, indent=2))
    else:
        print_result(result)
    sys.exit(0 if result.status == OK else 1)
