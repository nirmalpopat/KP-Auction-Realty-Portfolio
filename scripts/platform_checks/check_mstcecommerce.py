"""
MSTC E-Commerce (mstcecommerce.com) availability check.

Feed: the public "Live/Upcoming Property Auctions" table of MSTC's bank-property (IBAPI) portal,
https://www.mstcecommerce.com/auctionhome/ibapi/upcoming_auctions.jsp. The table has no location column, so
it is counted for all of India. MSTC's general auction search (aucsearch/search.jsp) needs a captcha and
is not used.

    python scripts/platform_checks/check_mstcecommerce.py [--city ahmedabad] [--limit 5] [--json]
"""
from datetime import date, datetime

from bs4 import BeautifulSoup

from _common import NO_LISTINGS, OK, Listing, PoliteClient, CheckResult, main, parse_price

PLATFORM = "MSTC E-Commerce"
WEBSITE = "mstcecommerce.com"
URL = "https://www.mstcecommerce.com/auctionhome/ibapi/upcoming_auctions.jsp"


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    result.feed = f"GET {URL}"
    resp = client.get(URL)
    resp.raise_for_status()
    rows = []
    for tr in BeautifulSoup(resp.text, "html.parser").select("table tbody tr"):
        cells = [" ".join(td.get_text(" ", strip=True).split()) for td in tr.find_all("td")]
        if len(cells) >= 7:
            rows.append(cells)

    upcoming = []
    for cells in rows:
        try:
            end = datetime.strptime(cells[6], "%d-%m-%Y %H:%M")
        except ValueError:
            end = None
        if end is None or end.date() >= date.today():
            upcoming.append(cells)

    result.notes.append("table has no location column; counts are for all of India, not only "
                        f"{result.city}. MSTC's general search needs a captcha and is not used")
    result.notes.append(f"{len(upcoming)} live/upcoming bank property auctions listed")
    result.total_found = None
    result.status = OK if upcoming else NO_LISTINGS
    for cells in upcoming[:limit]:
        result.listings.append(Listing(
            title=f"Property {cells[1]}",
            url=URL,
            reserve_price=parse_price(cells[3]),
            auction_date=cells[5],
            bank=cells[2],
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
