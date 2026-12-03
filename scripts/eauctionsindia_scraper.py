"""
eAuctionsIndia.com property scraper (standalone CLI -> JSON + CSV).

Client and parsers live in `backend/auctions/eauctionsindia_client.py`, shared with the
daily job (`auctions.daily_scraper`), which writes the same data into the Property table.

Cloudflare clearance comes from either a browser cookie (Chrome DevTools -> any
eauctionsindia.com request -> Copy -> "Copy as cURL", saved to a file for --curl-file),
or a FlareSolverr container for unattended/server runs:
    docker run -d --name flaresolverr -p 8191:8191 ghcr.io/flaresolverr/flaresolverr:latest
    python scripts/eauctionsindia_scraper.py --solver-url http://localhost:8191 --city ahmedabad --upcoming

Examples:
    python scripts/eauctionsindia_scraper.py --curl-file eauctions_curl.txt --city ahmedabad --upcoming
    python scripts/eauctionsindia_scraper.py --curl-file eauctions_curl.txt --city ahmedabad --max-pages 2 --limit 10
    python scripts/eauctionsindia_scraper.py --curl-file eauctions_curl.txt --ids 911954 911558
    python scripts/eauctionsindia_scraper.py --curl-file eauctions_curl.txt --list-cities gujarat
"""

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any, Dict, List

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from auctions.eauctionsindia_client import (  # noqa: E402
    CloudflareBlocked,
    build_client,
    iter_listing,
    parse_property_page,
)

sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)


def load_existing(path: Path) -> Dict[int, Dict[str, Any]]:
    if not path.exists():
        return {}
    try:
        return {int(p["id"]): p for p in json.loads(path.read_text(encoding="utf-8"))}
    except (ValueError, KeyError, TypeError):
        return {}


def write_outputs(records: List[Dict[str, Any]], json_path: Path) -> None:
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")

    csv_path = json_path.with_suffix(".csv")
    columns: List[str] = []
    for r in records:
        for k in r:
            if k not in columns:
                columns.append(k)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as fh:
        writer = csv.DictWriter(fh, fieldnames=columns)
        writer.writeheader()
        for r in records:
            row = dict(r)
            if "downloads" in row:
                row["downloads"] = " | ".join(d["url"] for d in row["downloads"])
            if "extra_fields" in row:
                row["extra_fields"] = json.dumps(row["extra_fields"], ensure_ascii=False)
            writer.writerow(row)


def main() -> None:
    ap = argparse.ArgumentParser(description="Scrape property auctions from eauctionsindia.com")
    auth = ap.add_argument_group("auth")
    auth.add_argument("--curl-file", help="File containing a Chrome 'Copy as cURL' command for eauctionsindia.com")
    auth.add_argument("--cookie", help="Raw Cookie header (must include cf_clearance)")
    auth.add_argument("--user-agent", help="User-Agent of the browser that produced cf_clearance")
    auth.add_argument("--solver-url", help="FlareSolverr base URL (e.g. http://localhost:8191) to obtain and "
                                           "auto-refresh cf_clearance; also read from FLARESOLVERR_URL")

    flt = ap.add_argument_group("search filters (mirror the site's /search form)")
    flt.add_argument("--state", default="gujarat")
    flt.add_argument("--city", default="ahmedabad")
    flt.add_argument("--area", default="")
    flt.add_argument("--category", default="", help="commercial, residential, industrials, others, ...")
    flt.add_argument("--bank", default="")
    flt.add_argument("--keyword", default="")
    flt.add_argument("--from-date", default="", help="YYYY-MM-DD, auction date from")
    flt.add_argument("--to-date", default="", help="YYYY-MM-DD, auction date to")
    flt.add_argument("--min-price", default="")
    flt.add_argument("--max-price", default="")
    flt.add_argument("--upcoming", action="store_true", help="Shortcut for --from-date <today>")

    ap.add_argument("--ids", nargs="+", type=int, help="Fetch only these property IDs (skips listing)")
    ap.add_argument("--list-cities", metavar="STATE", help="Print cities for a state slug and exit")
    ap.add_argument("--list-only", action="store_true", help="Only collect listing cards, skip detail pages")
    ap.add_argument("--max-pages", type=int, help="Stop after N listing pages (12 cards per page)")
    ap.add_argument("--limit", type=int, help="Stop after N properties")
    ap.add_argument("--refresh", action="store_true", help="Re-fetch details already present in the output file")
    ap.add_argument("--out", default="data/eauctionsindia_properties.json", help="Output JSON path (CSV written alongside)")
    ap.add_argument("--min-delay", type=float, default=1.5)
    ap.add_argument("--max-delay", type=float, default=3.0)
    ap.add_argument("--retries", type=int, default=4)
    args = ap.parse_args()

    client = build_client(cookie=args.cookie, user_agent=args.user_agent, curl_file=args.curl_file,
                          solver_url=args.solver_url, delay=(args.min_delay, args.max_delay),
                          retries=args.retries)
    if client is None:
        sys.exit("No cf_clearance cookie. Pass --solver-url, --curl-file (Chrome 'Copy as cURL'), "
                 "--cookie, or set EAUCTIONS_COOKIE / EAUCTIONS_CURL_FILE / FLARESOLVERR_URL.")

    if args.list_cities:
        data = client.get_json("/citiesbystate", {"state": args.list_cities})
        for c in data.get("data", []):
            print(f"{c.get('slug'):30} {c.get('name')} (id={c.get('id')})")
        client.close()
        return

    out_path = Path(args.out)
    existing = {} if args.refresh else load_existing(out_path)
    results: Dict[int, Dict[str, Any]] = dict(existing)

    if args.ids:
        cards = [{"id": i} for i in args.ids]
    else:
        filters = {
            "keyword": args.keyword, "category": args.category, "state": args.state, "city": args.city,
            "area": args.area, "bank": args.bank,
            "from": args.from_date or (date.today().isoformat() if args.upcoming else ""),
            "to": args.to_date, "min_price": args.min_price, "max_price": args.max_price,
        }
        cards = iter_listing(client, filters, args.max_pages)

    def save() -> List[Dict[str, Any]]:
        records = sorted(results.values(), key=lambda r: r.get("auction_start") or r.get("auction_date") or "")
        write_outputs(records, out_path)
        return records

    processed = 0
    try:
        for card in cards:
            if args.limit and processed >= args.limit:
                break
            pid = card["id"]
            processed += 1
            if args.list_only:
                results[pid] = {**results.get(pid, {}), **card}
                continue
            if pid in existing and existing[pid].get("title") and not args.refresh:
                print(f"[skip] {pid} already scraped")
                continue
            try:
                detail = parse_property_page(client.get(f"/properties/{pid}"), pid)
            except CloudflareBlocked:
                raise
            except Exception as exc:
                print(f"[error] {pid}: {exc}")
                continue
            listing_only = {k: v for k, v in card.items() if k in ("thumbnail", "snippet") and v}
            results[pid] = {**detail, **listing_only}
            print(f"[detail] {pid} | {detail.get('title')} | reserve={detail.get('reserve_price')} "
                  f"| auction={detail.get('auction_start')}")
            if processed % 10 == 0:
                save()
    except CloudflareBlocked as exc:
        print(f"[blocked] {exc}")
    except KeyboardInterrupt:
        print("[interrupted] saving partial results")
    finally:
        client.close()
        records = save()
        print(f"[done] {len(records)} properties -> {out_path} and {out_path.with_suffix('.csv')}")


if __name__ == "__main__":
    main()
