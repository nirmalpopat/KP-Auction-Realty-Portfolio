"""
IBAPI (ibapi.in) availability check. Indian Banks Auctions Properties Information, hosted by MSTC.

Feed: ASP.NET page methods behind https://ibapi.in/sale_info_home.aspx
(`fill_DropDownList_State`, `fill_DropDownList_District`, `Button_search_Click`), JSON in and out.
Dated ("notified") auctions are searched month by month, as the site's own month picker does (current
month to +3). Properties listed without an auction date are counted separately.

    python scripts/platform_checks/check_ibapi.py [--city ahmedabad] [--limit 5] [--json]
"""
import json
import re
from datetime import date, datetime

from _common import Listing, PoliteClient, CheckResult, main, parse_price

PLATFORM = "IBAPI"
WEBSITE = "ibapi.in"
BASE = "https://ibapi.in/Sale_Info_Home.aspx/"
CITY_STATES = {"ahmedabad": "GJ", "gandhinagar": "GJ", "vadodara": "GJ", "surat": "GJ", "rajkot": "GJ"}
MONTHS_AHEAD = 3


def call(client: PoliteClient, method: str, payload: dict):
    resp = client.post(BASE + method, json=payload, headers={"Referer": "https://ibapi.in/sale_info_home.aspx"})
    resp.raise_for_status()
    return resp.json().get("d")


def search(client: PoliteClient, key_val: list) -> list:
    data = call(client, "Button_search_Click", {"key_val": key_val})
    if not data or str(data).startswith("error"):
        return []
    return json.loads(data)


def upcoming_months() -> list:
    today = date.today()
    return [f"{today.year + (today.month - 1 + i) // 12}{(today.month - 1 + i) % 12 + 1:02d}" for i in range(MONTHS_AHEAD + 1)]


def check(client: PoliteClient, result: CheckResult, limit: int) -> None:
    result.feed = f"POST {BASE}Button_search_Click (State, District, period=YYYYMM)"
    state = CITY_STATES.get(result.city)
    if state is None:
        raise ValueError(f"no IBAPI state code known for '{result.city}' (known: {', '.join(CITY_STATES)})")

    districts = call(client, "fill_DropDownList_District", {"state": state, "property": "", "bidding_month": ""}) or []
    district = next((d["id"] for d in districts if d["name"].strip().lower() == result.city), None)
    if district is None:
        raise ValueError(f"IBAPI has no district named '{result.city}' in state {state}")
    where = [["State", f"'{state}'"], ["District", f"'{district}'"]]

    rows = []
    for period in upcoming_months():
        states = call(client, "fill_DropDownList_State", {"key_val_state": [["period", f"'{period}'"]]}) or []
        if any(s["id"] == state for s in states):
            rows.extend(search(client, where + [["period", f"'{period}'"]]))

    upcoming = []
    for row in rows:
        try:
            start = datetime.strptime(str(row.get("Auction Start Date & Time")).strip(), "%d/%b/%Y %I:%M:%S %p")
        except ValueError:
            continue
        if start.date() >= date.today():
            upcoming.append((start, row))

    undated = search(client, where)
    result.total_found = len(upcoming)
    result.notes.append(f"{len(upcoming)} dated auctions in {result.city} for months {', '.join(upcoming_months())}")
    result.notes.append(f"{len(undated)} more {result.city} properties listed for sale without an auction date")
    if not upcoming:
        result.notes.append("IBAPI currently has almost no dated auctions; public-sector bank e-auctions now run on BAANKNET")

    for start, row in sorted(upcoming, key=lambda x: x[0])[:limit]:
        prop_id = re.sub(r"<[^>]+>", "", str(row.get("Property ID"))).strip()
        result.listings.append(Listing(
            title=f"{str(row.get('Property') or 'Property').title()} property - {row.get('City')}",
            url=f"https://ibapi.in/sale_info_home.aspx?prop={prop_id}",
            reserve_price=parse_price(row.get("Reserve Price (Rs)")),
            auction_date=start.strftime("%d-%m-%Y %I:%M %p"),
            location=f"{row.get('City')}, {row.get('District')}",
            bank=str(row.get("Bank Name") or "").strip(),
        ))


if __name__ == "__main__":
    main(PLATFORM, WEBSITE, check)
