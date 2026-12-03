"""
eAuctionsIndia.com client and HTML parsers (no Django dependency).

The site has no JSON API for properties; listings and details are server-rendered
(Laravel) behind Cloudflare. The only JSON endpoints are lookups:
    GET /citiesbystate?state=<state-slug>   -> cities for a state
    GET /areasbycity?city=<city-slug>       -> areas for a city
    GET /autocompletebanks?term=<text>      -> bank name suggestions

Property data comes from:
    GET /search[/<page>]?keyword=&category=&state=&city=&area=&bank=&from=&to=&min_price=&max_price=
    GET /properties/<id>

Cloudflare requires a `cf_clearance` cookie bound to the User-Agent and IP that earned it.
Two ways to get one:
  * a browser cookie (Chrome DevTools -> "Copy as cURL"), or
  * a FlareSolverr-compatible solver (`solver_url`), which also loads pages Cloudflare
    refuses to serve to reused cookies (e.g. /search) inside its real browser.

Used by `scripts/eauctionsindia_scraper.py` (CLI) and `auctions.daily_scraper` (daily job).
"""

import json
import os
import random
import re
import shlex
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple
from urllib.parse import urlencode

from bs4 import BeautifulSoup, Tag
from curl_cffi import requests

BASE_URL = "https://www.eauctionsindia.com"
DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/156.0.0.0 Safari/537.36"
)
# Cloudflare intermittently rejects a given TLS fingerprint, so retries rotate through these.
IMPERSONATE_PROFILES = ["chrome", "chrome131", "chrome136", "chrome124"]

FIELD_ALIASES = {
    "bank_name": "bank_name",
    "reserve_price": "reserve_price_text",
    "emd": "emd_text",
    "branch_name": "branch_name",
    "service_provider": "service_provider",
    "contact_details": "contact_details",
    "province_state": "state",
    "city_town": "city",
    "area_town": "area",
    "borrower_name": "borrower_name",
    "asset_category": "asset_category",
    "auction_type": "auction_type",
    "property_type": "property_type",
    "auction_start_date": "auction_start_text",
    "auction_end_time": "auction_end_text",
    "application_subbmision_date": "application_submission_text",
    "application_submission_date": "application_submission_text",
}


class CloudflareBlocked(RuntimeError):
    pass


# --------------------------------------------------------------------------- auth


def parse_curl_command(text: str) -> Tuple[Optional[str], Optional[str], Optional[str]]:
    """Extract (cookie, user_agent, csrf_token) from a Chrome 'Copy as cURL' command (cmd or bash)."""
    if re.search(r"\^\s*$", text, re.M) or '^"' in text:
        text = text.replace("^^", "\x00").replace("^\n", " ").replace("^\r\n", " ")
        text = text.replace("^", "").replace("\x00", "^")
    text = text.replace("\\\r\n", " ").replace("\\\n", " ")
    tokens = shlex.split(text, posix=True)

    cookie = ua = csrf = None
    it = iter(tokens)
    for tok in it:
        if tok in ("-b", "--cookie"):
            cookie = next(it, None)
        elif tok in ("-H", "--header"):
            header = next(it, "") or ""
            name, _, value = header.partition(":")
            name, value = name.strip().lower(), value.strip()
            if name == "cookie":
                cookie = value
            elif name == "user-agent":
                ua = value
            elif name == "x-csrf-token":
                csrf = value
        elif tok in ("-A", "--user-agent"):
            ua = next(it, None)
    return cookie, ua, csrf


class EAuctionsClient:
    def __init__(self, cookie: str, user_agent: str, delay: Tuple[float, float] = (1.5, 3.0),
                 retries: int = 4, timeout: int = 30, solver_url: Optional[str] = None):
        self.cookie = cookie
        self.user_agent = user_agent
        self.delay = delay
        self.retries = retries
        self.timeout = timeout
        self.solver_url = solver_url.rstrip("/") if solver_url else None
        self.session = requests.Session()
        self._last_request = 0.0
        # Path sections (e.g. "/search") where Cloudflare rejects reused clearance cookies,
        # so they must be loaded inside the solver's real browser.
        self._solver_only_sections: set = set()
        self._solver_session: Optional[str] = None

    @property
    def has_clearance(self) -> bool:
        return "cf_clearance" in (self.cookie or "")

    def _solver_post(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        return requests.post(f"{self.solver_url}/v1", json=payload, timeout=180).json()

    def close(self) -> None:
        if self._solver_session:
            try:
                self._solver_post({"cmd": "sessions.destroy", "session": self._solver_session})
            except Exception:
                pass
            self._solver_session = None

    def solver_fetch(self, url: str) -> str:
        """Load a URL in a FlareSolverr-compatible /v1 browser; also adopts its fresh cf_clearance + UA."""
        started = time.time()
        if not self._solver_session:
            # A persistent browser session cuts each load from ~17s to ~5s.
            self._solver_session = self._solver_post({"cmd": "sessions.create"}).get("session")
        data = self._solver_post({"cmd": "request.get", "url": url, "maxTimeout": 120000,
                                  "session": self._solver_session})
        if data.get("status") != "ok" and self._solver_session:
            self.close()
            self._solver_session = self._solver_post({"cmd": "sessions.create"}).get("session")
            data = self._solver_post({"cmd": "request.get", "url": url, "maxTimeout": 120000,
                                      "session": self._solver_session})
        solution = data.get("solution") or {}
        cookies = [c for c in solution.get("cookies", []) if "eauctionsindia" in c.get("domain", "")]
        if data.get("status") != "ok" or solution.get("status") != 200:
            raise CloudflareBlocked(f"Solver could not load {url}: {data.get('message')} "
                                    f"(site status {solution.get('status')})")
        if any(c["name"] == "cf_clearance" for c in cookies):
            self.cookie = "; ".join(f"{c['name']}={c['value']}" for c in cookies)
            self.user_agent = solution["userAgent"]
        print(f"[solver] loaded {url[len(BASE_URL):] or '/'} in {time.time() - started:.1f}s")
        return solution.get("response") or ""

    def refresh_clearance(self) -> None:
        self.solver_fetch(BASE_URL + "/")

    def _sleep(self) -> None:
        wait = random.uniform(*self.delay) - (time.time() - self._last_request)
        if wait > 0:
            time.sleep(wait)

    def get(self, path_or_url: str, params: Optional[Dict[str, Any]] = None, xhr: bool = False) -> str:
        url = path_or_url if path_or_url.startswith("http") else BASE_URL + path_or_url
        section = "/" + url[len(BASE_URL):].lstrip("/").split("/", 1)[0].split("?", 1)[0]
        full_url = f"{url}?{urlencode(params)}" if params else url
        if self.solver_url and not xhr and section in self._solver_only_sections:
            return self.solver_fetch(full_url)
        try:
            return self._get(url, params, xhr).text
        except CloudflareBlocked:
            if not self.solver_url or xhr:
                raise
        self._solver_only_sections.add(section)
        return self.solver_fetch(full_url)

    def _get(self, url: str, params: Optional[Dict[str, Any]], xhr: bool) -> requests.Response:
        headers = {
            "user-agent": self.user_agent,
            "cookie": self.cookie,
            "referer": BASE_URL + "/",
            "accept-language": "en-US,en;q=0.9",
        }
        if xhr:
            headers["accept"] = "application/json, text/javascript, */*; q=0.01"
            headers["x-requested-with"] = "XMLHttpRequest"
        else:
            headers["accept"] = "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"

        last_status = None
        for attempt in range(self.retries):
            self._sleep()
            profile = IMPERSONATE_PROFILES[attempt % len(IMPERSONATE_PROFILES)]
            try:
                resp = self.session.get(url, params=params, headers=headers, impersonate=profile,
                                        timeout=self.timeout)
            except Exception as exc:
                last_status = f"network error: {exc}"
                self._last_request = time.time()
                time.sleep(2 * (attempt + 1))
                continue
            self._last_request = time.time()
            last_status = resp.status_code
            if resp.status_code == 200:
                return resp
            if resp.status_code == 404:
                resp.raise_for_status()
            if resp.status_code in (429, 503):
                time.sleep(int(resp.headers.get("retry-after") or 10 * (attempt + 1)))
        if last_status == 403:
            raise CloudflareBlocked(
                f"Cloudflare blocked {url} after {self.retries} attempts. "
                "Re-copy the cURL from Chrome or use a FlareSolverr solver (cf_clearance expired or UA/IP changed)."
            )
        raise RuntimeError(f"GET {url} failed: {last_status}")

    def get_json(self, path: str, params: Dict[str, Any]) -> Any:
        return json.loads(self.get(path, params=params, xhr=True))


def build_client(cookie: Optional[str] = None, user_agent: Optional[str] = None,
                 curl_file: Optional[str] = None, solver_url: Optional[str] = None,
                 **client_kwargs: Any) -> Optional[EAuctionsClient]:
    """
    Build a client from explicit values, falling back to EAUCTIONS_COOKIE / EAUCTIONS_UA /
    EAUCTIONS_CURL_FILE / FLARESOLVERR_URL. Returns None when no clearance source is configured.
    """
    cookie = cookie or os.environ.get("EAUCTIONS_COOKIE")
    user_agent = user_agent or os.environ.get("EAUCTIONS_UA")
    curl_file = curl_file or os.environ.get("EAUCTIONS_CURL_FILE")
    solver_url = solver_url or os.environ.get("FLARESOLVERR_URL")
    if curl_file and Path(curl_file).exists():
        c_cookie, c_ua, _ = parse_curl_command(Path(curl_file).read_text(encoding="utf-8"))
        cookie, user_agent = cookie or c_cookie, user_agent or c_ua
    has_clearance = bool(cookie and "cf_clearance" in cookie)
    if not has_clearance and not solver_url:
        return None
    client = EAuctionsClient(cookie=cookie or "", user_agent=user_agent or DEFAULT_UA,
                             solver_url=solver_url, **client_kwargs)
    if not has_clearance:
        client.refresh_clearance()
    return client


# --------------------------------------------------------------------------- parsing


def clean(text: Optional[str]) -> str:
    return re.sub(r"\s+", " ", (text or "").replace("\xa0", " ")).strip()


def snake(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


def parse_money(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    m = re.search(r"[\d,]+(?:\.\d+)?", text.replace("₹", ""))
    if not m:
        return None
    try:
        return float(m.group(0).replace(",", ""))
    except ValueError:
        return None


def parse_datetime(text: Optional[str]) -> Optional[str]:
    text = clean(text)
    for fmt in ("%d-%m-%Y %I:%M %p", "%d-%m-%Y"):
        try:
            return datetime.strptime(text, fmt).isoformat()
        except ValueError:
            continue
    return None


def absolute(url: Optional[str]) -> Optional[str]:
    if not url:
        return None
    if url.startswith("//"):
        return "https:" + url
    if url.startswith("/"):
        return BASE_URL + url
    return url


def parse_listing_page(html: str) -> Tuple[List[Dict[str, Any]], bool]:
    """Return (cards, has_next_page) from a /search or /city listing page."""
    soup = BeautifulSoup(html, "html.parser")
    cards: Dict[int, Dict[str, Any]] = {}

    for link in soup.select('a.text-dark[href*="/properties/"]'):
        m = re.search(r"/properties/(\d+)", link["href"])
        if not m or not link.find("p"):
            continue
        pid = int(m.group(1))
        container = link.find_parent("div", class_="mb-3") or link.find_parent("div", class_="row")
        card: Dict[str, Any] = {
            "id": pid,
            "url": f"{BASE_URL}/properties/{pid}",
            "title": clean(link.get_text()),
        }
        if container:
            snippet = link.find_next_sibling("p")
            card["snippet"] = clean(snippet.get_text()) if snippet else None
            bank_img = container.select_one("img.sbl")
            card["bank_name"] = bank_img.get("title") if bank_img else None
            cover = container.select_one("img.cover-image")
            card["thumbnail"] = absolute(cover.get("src")) if cover else None
            tag = container.select_one("i.fa-tag")
            card["property_type"] = clean(tag.parent.get_text()) if tag else None
            cal = container.select_one("i.fa-calendar-o")
            card["auction_date"] = parse_datetime(cal.parent.get_text()) if cal else None
            price = container.find(string=re.compile(r"Reserve Price"))
            card["reserve_price"] = parse_money(price) if price else None
        cards[pid] = card

    has_next = any(
        a.get("rel") == ["next"] or clean(a.get_text()) in ("»", "Next »", "›")
        for a in soup.select("ul.pagination a.page-link")
    )
    return list(cards.values()), has_next


def _value_after_label(label_tag: Tag) -> Tuple[str, List[str]]:
    sib = label_tag.find_next_sibling()
    if sib is not None:
        text = clean(sib.get_text(" "))
        links = [a["href"] for a in sib.find_all("a", href=True) if not a["href"].startswith("javascript")]
        return text, links
    parent_text = clean(label_tag.parent.get_text(" "))
    return clean(parent_text.replace(clean(label_tag.get_text()), "", 1)), []


def _card_by_header(soup: BeautifulSoup, header: str) -> Optional[Tag]:
    for h in soup.select("div.card-header"):
        if clean(h.get_text()).lower() == header.lower():
            return h.find_parent("div", class_="card")
    return None


def parse_property_page(html: str, pid: int) -> Dict[str, Any]:
    soup = BeautifulSoup(html, "html.parser")
    data: Dict[str, Any] = {"id": pid, "url": f"{BASE_URL}/properties/{pid}"}

    h1 = soup.find("h1")
    data["title"] = clean(h1.get_text()) if h1 else None

    downloads: List[Dict[str, str]] = []
    extra: Dict[str, str] = {}
    for strong in soup.find_all("strong"):
        label = clean(strong.get_text())
        if not label.endswith(":") or len(label) > 60:
            continue
        label = label.rstrip(":").strip()
        value, links = _value_after_label(strong)
        key = snake(label)
        if re.match(r"(sale_)?notice|download|document|annexure", key):
            downloads.extend({"label": label, "url": absolute(u)} for u in links)
            continue
        target = FIELD_ALIASES.get(key)
        if target:
            data.setdefault(target, value or None)
        elif value:
            extra[key] = value

    desc_card = _card_by_header(soup, "Description")
    if desc_card:
        p = desc_card.select_one("div.card-body div.mb-4")
        data["description"] = clean(p.get_text(" ")) if p else None

    data["reserve_price"] = parse_money(data.get("reserve_price_text"))
    data["emd"] = parse_money(data.get("emd_text"))
    data["auction_start"] = parse_datetime(data.get("auction_start_text"))
    data["auction_end"] = parse_datetime(data.get("auction_end_text"))
    data["application_submission_deadline"] = parse_datetime(data.get("application_submission_text"))

    desc = (data.get("description") or "").lower()
    if "physical possession" in desc:
        data["possession_type"] = "Physical"
    elif "symbolic possession" in desc:
        data["possession_type"] = "Symbolic"

    data["downloads"] = downloads
    if extra:
        data["extra_fields"] = extra
    data["scraped_at"] = datetime.now().isoformat(timespec="seconds")
    return data


# --------------------------------------------------------------------------- crawl


def iter_listing(client: EAuctionsClient, filters: Dict[str, str], max_pages: Optional[int] = None) -> Iterator[Dict[str, Any]]:
    page = 1
    seen: set = set()
    while True:
        path = "/search" if page == 1 else f"/search/{page}"
        html = client.get(path, params=filters)
        cards, has_next = parse_listing_page(html)
        fresh = [c for c in cards if c["id"] not in seen]
        print(f"[listing] page {page}: {len(cards)} cards ({len(fresh)} new)")
        for c in fresh:
            seen.add(c["id"])
            yield c
        if not fresh or not has_next or (max_pages and page >= max_pages):
            return
        page += 1
