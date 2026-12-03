"""
BidBazaar (bidbazaar.co) availability check.

Feed: server-rendered city pages `https://bidbazaar.co/browse/<state>/<city>?page=N` (listed in its sitemap),
parsed from the listing cards. The page header states the city's total.

    python scripts/platform_checks/check_bidbazaar.py [--city ahmedabad] [--limit 5] [--json]
"""
import re
from datetime import date, datetime
from typing import Optional

from bs4 import BeautifulSoup

from _common import Listing, PoliteClient, CheckResult, main

PLATFORM = "BidBazaar"
WEBSITE = "bidbazaar.co"
PAGE = "https://bidbazaar.co/browse/{state}/{city}"
CITY_STATES = {"ahmedabad": "gujarat", "gandhinagar": "gujarat", "vadodara": "gujarat", "surat": "gujarat", "rajkot": "gujarat"}
MAX_PAGES = 15
NON_PROPERTY = ("vehicle", "machinery", "gold", "scrap", "shares", "movable")


def rupees(text: str) -> Optional[float]:
    """'₹18.50 L' -> 1850000.0, '₹1.91 Cr' -> 19100000.0"""
    m = re.search(r"([\d,.]+)\s*(L|Lakh|Cr|Crore)?", text.replace("\u20b9", ""), re.I)
    if not m:
        return None
    value = float(m.group(1).replace(",", ""))
    unit = (m.group(2) or "").lower()
    return value * (1e7 if unit.startswith("cr") else 1e5 if unit.startswith("l") else 1)


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    state = CITY_STATES.get(result.city)
    if state is None:
        raise ValueError(f"no state known for '{result.city}' (known: {', '.join(CITY_STATES)})")
    url = PAGE.format(state=state, city=result.city)
    result.feed = f"GET {url}?page=N"

    cards, stated_total = [], None
    for page in range(1, MAX_PAGES + 1):
        resp = client.get(url, params={"page": page} if page > 1 else None)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        if stated_total is None:
            lede = soup.select_one("p.lede")
            m = re.match(r"\s*([\d,]+)\s", lede.get_text() if lede else "")
            stated_total = int(m.group(1).replace(",", "")) if m else None
        batch = soup.select("a.bcard")
        cards.extend(batch)
        if not batch or not soup.select_one(f'a[href*="page={page + 1}"]'):
            break

    matches = []
    for card in cards:
        text = lambda cls: card.select_one(cls).get_text(" ", strip=True) if card.select_one(cls) else ""
        title = text(".bcard-title")
        if any(w in title.lower() for w in NON_PROPERTY):
            continue
        try:
            auction_day = datetime.strptime(text(".bcard-when"), "%d %b %Y").date()
        except ValueError:
            continue
        if auction_day >= date.today():
            matches.append(Listing(
                title=title,
                url="https://bidbazaar.co" + card.get("href", ""),
                reserve_price=rupees(text(".bcard-rp")),
                auction_date=auction_day.strftime("%d-%m-%Y"),
                location=text(".bcard-loc"),
            ))

    result.total_found = len(matches)
    result.notes.append(f"page header states {stated_total} properties; read {len(cards)} cards, "
                        f"{len(matches)} upcoming properties")
    result.notes.append("cards do not name the bank; it is on each /p/<id> detail page")
    result.listings.extend(matches[:limit])


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
