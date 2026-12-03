"""
Bankeauctions (bankeauctions.com) availability check. Run by C1 India.

Feed: DataTables JSON `POST /home/liveAuctionDatatable//?state=<id>` (10 rows per page), filtered to the city client-side.

    python scripts/platform_checks/check_bankeauctions.py [--city ahmedabad] [--limit 5] [--json]
"""
import re
from datetime import date, datetime

from _common import Listing, PoliteClient, CheckResult, main, parse_price

PLATFORM = "Bankeauctions (C1 India)"
WEBSITE = "bankeauctions.com"
IN_DAILY_JOB = True
API = "https://www.bankeauctions.com/home/liveAuctionDatatable//?state={state}&tmpAct=0"
GUJARAT = 7
CITY_STATES = {"ahmedabad": GUJARAT, "gandhinagar": GUJARAT, "vadodara": GUJARAT, "surat": GUJARAT, "rajkot": GUJARAT}
CITY_ALIASES = {"ahmedabad": ("ahmedabad", "sabarmati district", "gandhi nagar")}
MAX_PAGES = 30


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    state = CITY_STATES.get(result.city)
    if state is None:
        raise ValueError(f"no bankeauctions state id known for '{result.city}' (known: {', '.join(CITY_STATES)})")
    url = API.format(state=state)
    result.feed = f"POST {url}"
    aliases = CITY_ALIASES.get(result.city, (result.city,))
    headers = {"X-Requested-With": "XMLHttpRequest", "Referer": "https://www.bankeauctions.com/"}

    rows, total = [], None
    for page in range(MAX_PAGES):
        resp = client.post(url, headers=headers, data={"iDisplayStart": str(page * 10), "sEcho": "1"})
        resp.raise_for_status()
        payload = resp.json()
        total = int(payload.get("iTotalRecords") or 0)
        batch = payload.get("aaData") or []
        rows.extend(batch)
        if not batch or len(rows) >= total:
            break
    if total and len(rows) < total:
        result.notes.append(f"read {len(rows)} of {total} state rows (page cap {MAX_PAGES})")

    matches = []
    for r in rows:
        city, desc = str(r[4] or "").strip().lower(), str(r[3] or "").lower()
        if city not in aliases and result.city not in desc:
            continue
        try:
            auction_day = datetime.strptime(str(r[5]).strip(), "%d %b %Y").date()
        except ValueError:
            continue
        if auction_day >= date.today():
            matches.append((auction_day, r))

    result.total_found = len(matches)
    result.notes.append(f"{total} live rows in the state, {len(matches)} upcoming in {result.city}")
    for auction_day, r in sorted(matches, key=lambda x: x[0])[:limit]:
        category, sub_type = str(r[12]).strip(), str(r[13]).strip()
        slug = "-".join([re.sub(r"\s+", "-", category.lower()), re.sub(r"\s+", "-", sub_type.lower()),
                         re.sub(r"[\s()]+", "-", str(r[4]).strip().lower())])
        result.listings.append(Listing(
            title=f"{sub_type} ({category}) - {str(r[4]).strip()}",
            url=f"https://www.bankeauctions.com/{slug}-{str(r[10]).strip()}",
            reserve_price=parse_price(r[6]),
            auction_date=auction_day.strftime("%d-%m-%Y"),
            location=re.sub(r"\s+", " ", str(r[3])).strip()[:120],
            bank=str(r[2]).strip(),
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check, in_daily_job=IN_DAILY_JOB)
