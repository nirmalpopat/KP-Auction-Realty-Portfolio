"""
Cross-portal catalog consolidation: one catalog record per physical property.

Each portal scraper already links a listing to an existing record when `compute_cross_portal_entity_match`
scores it >= 80, but duplicates still accumulate (records ingested before a sibling portal listed the same
property, or one portal listing a property twice). This pass groups every pair the matcher scores >= 80,
keeps the most trustworthy record of each group and folds the others into it using the existing
`mergedPortalSources` / `mergedAuctionIds` convention, so old property URLs keep resolving.
Siblings already recorded in `mergedPortalSources` by an earlier merge are folded in too when the
reserve price agrees, since the matcher can miss them (e.g. a sibling whose bank is just "Bank").
"""
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

from auctions.accuracy_engine import (
    GENUINE_AHMEDABAD_AUDA_TOKENS,
    canonical_bank,
    compute_cross_portal_entity_match,
    extract_primary_unit,
    extract_unit_and_block,
)

MATCH_THRESHOLD = 80

# Lower rank wins when choosing the record that survives a merge (after "has verified photos").
SOURCE_RANK = {
    'Baanknet (PSB Alliance)': 0,
    'baanknet.com': 0,
    'bankeauctions.com': 1,
    'banksauctions.com': 2,
    'foreclosureindia.com': 3,
    'eAuctionsIndia': 4,
    'FindAuction.in': 5,
    'Hecta / Multi-Bank SARFAESI': 6,
    'XpertAuction': 7,
    'AuctionTiger': 8,
    'BankAuctionDeals': 9,
    'BidBazaar': 10,
    'bidassist.com': 11,
    'BidAssist': 11,
    'eauctioninfo.com': 12,
    'eAuctionInfo': 12,
}
PLACEHOLDERS = {'', 'not disclosed', 'not available', 'n/a', 'none', 'scheduled commercial bank'}
FILLABLE_FIELDS = ('borrower', 'statutoryNoticePdf', 'noticeUrl', 'contactDetails', 'emdDeadline',
                   'branch', 'serviceProvider', 'description')
PORTAL_ID_KEYS = ('foreclosureIndiaId', 'banksAuctionsId', 'findAuctionId', 'baanknetId', 'hectaId', 'eauctionsIndiaId',
                  'bankAuctionDealsId', 'auctionTigerId', 'bidBazaarId', 'xpertAuctionId',
                  'bidAssistId', 'eAuctionInfoId')


# Taluka/district names must not be required for thin-match locality intersection
# (Asarwa taluka vs Hanspura village on the same Muthoot F/708).
GENERIC_LOCALITY_TOKENS = {'ahmedabad', 'gandhinagar', 'dascroi', 'daskroi', 'asarwa', 'asarva', 'ahmadabad', 'amdavad'}


def _auction_day(item: Dict[str, Any]) -> str:
    raw = str(item.get('auctionDate') or item.get('auctionStartDate') or '').strip()
    m = re.search(r'\b(\d{1,2})[-/](\d{1,2})[-/](\d{4})\b', raw)
    if m:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    for fmt in ('%d %b %Y', '%d-%b-%Y', '%Y-%m-%d'):
        try:
            return datetime.strptime(raw[:11].strip(), fmt).date().isoformat()
        except ValueError:
            continue
    return ''


def _thin_profile(item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Bank, price, auction day and named localities; None when any of them is unknown."""
    bank = canonical_bank(str(item.get('bank') or ''))
    price = _price(item)
    day = _auction_day(item)
    text = f"{item.get('title') or ''} {str(item.get('description') or '')[:300]}".lower()
    localities = {t for t in GENUINE_AHMEDABAD_AUDA_TOKENS
                  if t not in GENERIC_LOCALITY_TOKENS and re.search(rf"\b{re.escape(t)}\b", text)}
    if not (bank and price > 0 and day and localities):
        return None
    unit, block = extract_unit_and_block(str(item.get('title') or ''), str(item.get('description') or ''))
    if not unit:
        unit = str(item.get('unit_number') or item.get('unitNumber') or '')
    if not block:
        block = str(item.get('block_or_tower') or item.get('blockOrTower') or '')
    return {'bank': bank, 'price': price, 'day': day, 'localities': localities,
            'unit': unit, 'block': block}


def _thin_match(a: Dict[str, Any], b: Dict[str, Any]) -> bool:
    # Portals disagree by a day on the same auction (e.g. bankeauctions vs findauction), so allow ±1 day.
    day_gap = abs((datetime.fromisoformat(a['day']) - datetime.fromisoformat(b['day'])).days)
    return (a['bank'] == b['bank'] and abs(a['price'] - b['price']) <= 500 and day_gap <= 1
            and bool(a['localities'] & b['localities'])
            and not (a['unit'] and b['unit'] and a['unit'] != b['unit'])
            and not (a.get('block') and b.get('block') and a['block'].upper() != b['block'].upper()))


def thin_listing_candidates(item: Dict[str, Any], items: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    """
    Records from other portals that list the same bank, reserve price and auction day (±1) in a shared locality,
    grouped by source. Used for portals whose public listings omit borrower and unit (e.g. findauction.in),
    where the strict matcher has too little to anchor on. More than one candidate from a single source
    means the listing is one of several identical units and cannot be attributed safely.
    """
    profile = _thin_profile(item)
    out: Dict[str, List[Dict[str, Any]]] = {}
    if not profile:
        return out
    for other in items:
        if other is item or other.get('source') == item.get('source'):
            continue
        other_profile = _thin_profile(other)
        if other_profile and _thin_match(profile, other_profile):
            out.setdefault(other.get('source'), []).append(other)
    return out


INSOLVENCY_SELLER = re.compile(r'liquidat|bankrupt|nclt|insolvency|trustee|resolution professional|\bip\b', re.I)
AMBIGUOUS = 'AMBIGUOUS'


def _named_localities(item: Dict[str, Any]) -> set:
    text = f"{item.get('title') or ''} {str(item.get('description') or '')[:300]}".lower()
    return {t for t in GENUINE_AHMEDABAD_AUDA_TOKENS
            if t not in GENERIC_LOCALITY_TOKENS and re.search(rf"\b{re.escape(t)}\b", text)}


def aggregator_original(item: Dict[str, Any], items: List[Dict[str, Any]]):
    """
    The stored record an aggregator listing (bankauctiondeals, auctiontiger, ...) republishes, AMBIGUOUS when
    several stored records fit and none can be told apart, or None when it is a new property.

    Aggregators carry coarse localities (often the taluka), no unit number and lender names that differ from the
    bank portals ('Bankruptcy Trustee' vs 'Liquidation'), so the strict matcher misses many of their listings.
    Anchor on reserve price (±500) and auction day (±1); the lender, a shared named locality or a non-round price
    must then single out one record.
    """
    price, day = _price(item), _auction_day(item)
    if price <= 0 or not day:
        return None
    day_dt = datetime.fromisoformat(day)
    candidates = [
        other for other in items
        if other.get('id') != item.get('id') and abs(_price(other) - price) <= 500 and _auction_day(other)
        and abs((datetime.fromisoformat(_auction_day(other)) - day_dt).days) <= 1
    ]
    if not candidates:
        return None

    bank = canonical_bank(str(item.get('bank') or ''))
    insolvency = bool(INSOLVENCY_SELLER.search(str(item.get('bank') or '')))
    localities = _named_localities(item)
    item_unit = extract_primary_unit(str(item.get('title') or ''), str(item.get('description') or ''))

    def same_seller(other: Dict[str, Any]) -> bool:
        other_bank = canonical_bank(str(other.get('bank') or ''))
        return bool(bank and other_bank == bank) or (insolvency and bool(INSOLVENCY_SELLER.search(str(other.get('bank') or ''))))

    def unit_compatible(other: Dict[str, Any]) -> bool:
        other_unit = extract_primary_unit(str(other.get('title') or ''), str(other.get('description') or ''))
        if item_unit and other_unit and item_unit != other_unit:
            return False
        return True

    same = [c for c in candidates if same_seller(c) and unit_compatible(c)]
    if len(same) == 1:
        return same[0]
    if same:
        if item_unit:
            by_unit = [c for c in same if extract_primary_unit(str(c.get('title') or ''), str(c.get('description') or '')) == item_unit]
            if len(by_unit) == 1:
                return by_unit[0]
            return None
        by_place = [c for c in same if localities & _named_localities(c)]
        return by_place[0] if len(by_place) == 1 else AMBIGUOUS

    distinctive = price % 1000 != 0
    same_day = [c for c in candidates if _auction_day(c) == day]
    placeholder = [c for c in same_day if not canonical_bank(str(c.get('bank') or '')) or not bank]
    placeholder = [c for c in placeholder if distinctive or localities & _named_localities(c)]
    if len(placeholder) == 1:
        return placeholder[0]
    if distinctive and len(same_day) == 1:
        return same_day[0]
    return None


def _price(item: Dict[str, Any]) -> float:
    try:
        return float(item.get('reservePrice') or 0)
    except (TypeError, ValueError):
        return 0.0


def _is_blank(value: Any) -> bool:
    return value is None or str(value).strip().lower() in PLACEHOLDERS


def _source_entry(item: Dict[str, Any], role: str, reason: str = '') -> Dict[str, Any]:
    entry = {
        'auctionId': str(item.get('auctionId') or ''),
        'propertyId': item.get('id'),
        'source': item.get('source'),
        'detailUrl': item.get('detailUrl') or '',
        'reservePrice': item.get('reservePrice'),
        'auctionDate': item.get('auctionDate') or '',
        'role': role,
    }
    if reason:
        entry['matchReason'] = reason
    return entry


def find_duplicate_groups(items: List[Dict[str, Any]]) -> List[Tuple[List[Dict[str, Any]], Dict[str, str]]]:
    """Returns [(group_items, {property_id: match_reason})] for every group of 2+ records of one property."""
    parent = list(range(len(items)))
    reasons: Dict[str, str] = {}

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    index_by_id = {it['id']: idx for idx, it in enumerate(items)}
    for i, item in enumerate(items):
        # An earlier merge recorded this sibling but left its row behind; trust it when the price agrees.
        dd = item.get('aiDueDiligence') or {}
        for entry in dd.get('mergedPortalSources') or []:
            j = index_by_id.get(entry.get('propertyId'))
            if j is None or j == i or entry.get('role') != 'MERGED_SIBLING':
                continue
            if abs(_price(item) - _price(items[j])) <= 500 and _price(item) > 0:
                parent[find(j)] = find(i)
                reasons.setdefault(items[j]['id'], 'RECORDED_MERGED_SIBLING')

    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            a, b = items[i], items[j]
            score, info = compute_cross_portal_entity_match(a, b)
            if score < MATCH_THRESHOLD:
                continue
            reason = str(info.get('reason') or '')
            # Auction ids from different portals are unrelated numbers; equal ids alone prove nothing.
            if reason.startswith('EXACT_AUCTION_ID_MATCH') and a.get('source') != b.get('source'):
                continue
            parent[find(j)] = find(i)
            reasons.setdefault(a['id'], reason)
            reasons.setdefault(b['id'], reason)

    # Listings without borrower/unit: same bank + price + auction day + locality, accepted only when each
    # record is the other's single candidate from that portal.
    profiles = [_thin_profile(it) for it in items]
    buckets: Dict[str, List[int]] = {}
    for idx, prof in enumerate(profiles):
        if prof:
            buckets.setdefault(prof['bank'], []).append(idx)
    candidates: Dict[int, Dict[str, List[int]]] = {}
    for members in buckets.values():
        for i in members:
            for j in members:
                if i != j and items[i].get('source') != items[j].get('source') and _thin_match(profiles[i], profiles[j]):
                    candidates.setdefault(i, {}).setdefault(items[j].get('source'), []).append(j)
    for i, by_source in candidates.items():
        for source, js in by_source.items():
            if len(js) != 1:
                continue
            j = js[0]
            if len(candidates.get(j, {}).get(items[i].get('source'), [])) == 1:
                parent[find(j)] = find(i)
                reasons.setdefault(items[i]['id'], 'THIN_LISTING_MATCH')
                reasons.setdefault(items[j]['id'], 'THIN_LISTING_MATCH')

    groups: Dict[int, List[Dict[str, Any]]] = {}
    for idx, item in enumerate(items):
        groups.setdefault(find(idx), []).append(item)
    return [(g, {it['id']: reasons.get(it['id'], '') for it in g}) for g in groups.values() if len(g) > 1]


def _photo_rank(item: Dict[str, Any]) -> int:
    """Bank surveyor photos of the unit beat a Street View photo of the building, which beats no photo."""
    if not (item.get('has_verified_photo') or item.get('hasBankPhoto')):
        return 2
    return 0 if item.get('imageMatchType') == 'BANK_SURVEYOR_PHOTO' else 1


def _primary_sort_key(item: Dict[str, Any]) -> Tuple:
    return (
        _photo_rank(item),
        SOURCE_RANK.get(item.get('source'), 9),
        -float(item.get('recordAccuracyScore') or 0),
        str(item.get('id')),
    )


def merge_group(group: List[Dict[str, Any]], reasons: Dict[str, str]) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Folds the group into its best record (mutated in place); returns (primary, removed_records)."""
    primary = min(group, key=_primary_sort_key)
    removed = [it for it in group if it is not primary]
    dd = primary.setdefault('aiDueDiligence', {})
    di = primary.setdefault('deepIntelligence', {})

    sources = list(dd.get('mergedPortalSources') or di.get('mergedPortalSources') or [_source_entry(primary, 'PRIMARY')])
    merged_ids = [str(x) for x in (dd.get('mergedAuctionIds') or di.get('mergedAuctionIds') or [primary.get('auctionId')])]
    seen_props = {s.get('propertyId') for s in sources}

    for dup in removed:
        dup_dd = dup.get('aiDueDiligence') or {}
        dup_di = dup.get('deepIntelligence') or {}
        for entry in [_source_entry(dup, 'MERGED_SIBLING', reasons.get(dup['id'], ''))] + list(dup_dd.get('mergedPortalSources') or []):
            if entry.get('propertyId') not in seen_props:
                sources.append({**entry, 'role': 'MERGED_SIBLING'})
                seen_props.add(entry.get('propertyId'))
        for aid in [dup.get('auctionId')] + list(dup_dd.get('mergedAuctionIds') or []):
            if aid and str(aid) not in merged_ids:
                merged_ids.append(str(aid))

        for key in PORTAL_ID_KEYS:
            if dup_di.get(key) and not di.get(key):
                di[key] = dup_di[key]
            elif dup_di.get(key) and key == 'eauctionsIndiaId' and di.get(key) != dup_di[key]:
                alt = di.setdefault('eauctionsIndiaAltIds', [])
                if dup_di[key] not in alt:
                    alt.append(dup_di[key])
        for alt_id in dup_di.get('eauctionsIndiaAltIds') or []:
            alt = di.setdefault('eauctionsIndiaAltIds', [])
            if alt_id not in alt and alt_id != di.get('eauctionsIndiaId'):
                alt.append(alt_id)

        for field in FILLABLE_FIELDS:
            if _is_blank(primary.get(field)) and not _is_blank(dup.get(field)):
                primary[field] = dup[field]
        if not primary.get('photos') and dup.get('photos'):
            for field in ('photos', 'imageUrl', 'realPhotoUrl', 'hasBankPhoto', 'has_verified_photo'):
                primary[field] = dup.get(field)

    dd['mergedPortalSources'] = sources
    dd['mergedAuctionIds'] = merged_ids
    di['mergedPortalSources'] = sources
    di['mergedAuctionIds'] = merged_ids
    return primary, removed


def consolidate(items: List[Dict[str, Any]]) -> List[Tuple[Dict[str, Any], List[Dict[str, Any]]]]:
    return [merge_group(group, reasons) for group, reasons in find_duplicate_groups(items)]
