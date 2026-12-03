"""
Merge duplicate Property rows that are the same physical asset across portals,
and optionally attach known sibling portal URLs onto the survivor.

Examples:
  python manage.py merge_portal_siblings --auction-ids 1844248,911611 --dry-run
  python manage.py merge_portal_siblings --auction-ids 1844248,911611 ^
    --attach "banksauctions.com|240364|https://banksauctions.com/properties/240364-residential-in-ahmedabad" ^
    --attach "bidassist.com|d1e7579a-0ed7-47e6-b415-73f4b19824cc|https://bidassist.com/gujarat-tenders/muthoot-housing-finance-company-limited/detail-d1e7579a-0ed7-47e6-b415-73f4b19824cc" ^
    --attach "eauctioninfo.com|256623|https://www.eauctioninfo.com/property-details/256623"
"""
from __future__ import annotations

from typing import Any, Dict, List

from django.core.management.base import BaseCommand
from django.db.models import Q

from auctions.catalog_dedup import find_duplicate_groups, merge_group
from auctions.management.commands.load_properties import property_model_to_item_dict, upsert_property_item_to_db
from auctions.models import Property


REF_KEY_BY_SOURCE = {
    "banksauctions.com": "banksAuctionsId",
    "FindAuction.in": "findAuctionId",
    "eAuctionsIndia": "eauctionsIndiaId",
    "bidassist.com": "bidAssistId",
    "eauctioninfo.com": "eAuctionInfoId",
    "BidAssist": "bidAssistId",
    "eAuctionInfo": "eAuctionInfoId",
}


class Command(BaseCommand):
    help = "Merge cross-portal duplicate property rows and attach sibling source URLs"

    def add_arguments(self, parser):
        parser.add_argument(
            "--auction-ids",
            type=str,
            default="",
            help="Comma-separated auction ids to load and merge (e.g. 1844248,911611)",
        )
        parser.add_argument(
            "--scan-all",
            action="store_true",
            help="Scan entire catalog for duplicate groups and merge them",
        )
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument(
            "--attach",
            action="append",
            default=[],
            help="Sibling source as source|auctionId|detailUrl (repeatable)",
        )

    def handle(self, *args, **options):
        dry = bool(options["dry_run"])
        auction_ids = [x.strip() for x in str(options["auction_ids"] or "").split(",") if x.strip()]

        if options["scan_all"]:
            props = list(Property.objects.all())
        elif auction_ids:
            q = Q()
            for aid in auction_ids:
                q |= Q(auction_id=aid) | Q(property_id__icontains=aid) | Q(ai_due_diligence__icontains=aid)
            props = list(Property.objects.filter(q))
        else:
            self.stderr.write("Pass --auction-ids or --scan-all")
            return

        items = [property_model_to_item_dict(p) for p in props]
        id_to_prop = {it["id"]: p for it, p in zip(items, props)}
        groups = find_duplicate_groups(items)
        self.stdout.write(f"Loaded {len(items)} rows; found {len(groups)} duplicate group(s)")

        deleted_ids: List[str] = []
        survivors: List[Dict[str, Any]] = []
        for group, reasons in groups:
            primary, removed = merge_group(group, reasons)
            survivors.append(primary)
            self.stdout.write(
                f"  MERGE survivor={primary.get('auctionId')} ({primary.get('source')}) "
                f"<- {[r.get('auctionId') for r in removed]} reasons={reasons}"
            )
            if dry:
                continue
            upsert_property_item_to_db(primary)
            for r in removed:
                rp = id_to_prop.get(r["id"])
                if rp:
                    deleted_ids.append(str(rp.auction_id))
                    rp.delete()

        attach_specs = options.get("attach") or []
        target = survivors[0] if survivors else (items[0] if items else None)
        if attach_specs and target:
            dd = target.setdefault("aiDueDiligence", {})
            di = target.setdefault("deepIntelligence", {})
            # Keep deepIntelligence nested inside aiDueDiligence for API serializers.
            if "deepIntelligence" not in dd:
                dd["deepIntelligence"] = di
            else:
                di = dd["deepIntelligence"]
                target["deepIntelligence"] = di

            sources = list(dd.get("mergedPortalSources") or di.get("mergedPortalSources") or [])
            if not sources:
                sources = [{
                    "auctionId": str(target.get("auctionId") or ""),
                    "propertyId": target.get("id"),
                    "source": target.get("source"),
                    "detailUrl": target.get("detailUrl") or "",
                    "role": "PRIMARY",
                }]
            merged_ids = [str(x) for x in (
                dd.get("mergedAuctionIds") or di.get("mergedAuctionIds") or [target.get("auctionId")]
            )]
            for spec in attach_specs:
                parts = str(spec).split("|")
                if len(parts) < 3:
                    self.stderr.write(f"Bad --attach (want source|auctionId|url): {spec}")
                    continue
                src, aid, url = parts[0].strip(), parts[1].strip(), parts[2].strip()
                if not any(str(s.get("auctionId")) == aid and s.get("source") == src for s in sources):
                    sources.append({
                        "auctionId": aid,
                        "propertyId": "",
                        "source": src,
                        "detailUrl": url,
                        "role": "MERGED_SIBLING",
                        "matchReason": "MANUAL_ATTACH",
                    })
                if aid not in merged_ids:
                    merged_ids.append(aid)
                urls = di.setdefault("sourceUrls", [])
                if url and url not in urls:
                    urls.append(url)
                ref = REF_KEY_BY_SOURCE.get(src)
                if ref and aid:
                    di[ref] = aid
            dd["mergedPortalSources"] = sources
            di["mergedPortalSources"] = sources
            dd["mergedAuctionIds"] = merged_ids
            di["mergedAuctionIds"] = merged_ids
            dd["deepIntelligence"] = di
            target["aiDueDiligence"] = dd
            target["deepIntelligence"] = di
            target["mergedPortalSources"] = sources
            target["mergedAuctionIds"] = merged_ids
            self.stdout.write(f"  ATTACH → {len(sources)} portal sources on #{target.get('auctionId')}")
            if not dry:
                upsert_property_item_to_db(target)

        if dry:
            self.stdout.write(self.style.WARNING("Dry-run only — no DB writes"))
        else:
            self.stdout.write(self.style.SUCCESS(
                f"Done. Deleted sibling auction ids: {deleted_ids or 'none'}"
            ))
