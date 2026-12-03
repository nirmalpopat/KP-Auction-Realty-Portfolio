"""
Admin "Bank Coverage" report: which lending institutions our catalog covers and how many properties each has.

Raw `Property.bank` values are inconsistent across portals ("Bank of India / ARB AHMEDABAD",
"LIC HOUSING FINANCE LIMITED", "arcil", "Authum Investment& Infrastructure Limited" ...), so every
value is normalised to one institution before counting.
"""
import re
from collections import Counter, defaultdict
from datetime import date
from typing import Any, Dict, List, Tuple

from .models import Property

PSU = 'Public Sector Bank'
PRIVATE = 'Private Bank'
OTHER_BANK = 'Small Finance / Co-op / Foreign Bank'
HFC = 'Housing Finance'
NBFC = 'NBFC'
ARC = 'Asset Reconstruction (ARC)'
COURT = 'Tribunal / Court / Liquidator'
UNSPECIFIED = 'Not specified'

# Ordered: more specific names first ("central bank of india" before "bank of india", "pnb housing" before "pnb").
INSTITUTIONS: List[Tuple[str, str, str]] = [
    (r'^(?:bank|deb|scheduled(?: commercial)? bank|public sector bank|)$', 'Bank not specified', UNSPECIFIED),
    (r'debts? recovery tribunal|^drt\b', 'Debts Recovery Tribunal (DRT)', COURT),
    (r'liquidat|bankruptcy|\bnclt\b|insolvency', 'NCLT / Liquidator / Bankruptcy Trustee', COURT),

    (r'state bank of india|^sbi\b', 'State Bank of India', PSU),
    (r'central bank of india', 'Central Bank of India', PSU),
    (r'bank of india|^boi\b', 'Bank of India', PSU),
    (r'bank of baroda|^bob\b', 'Bank of Baroda', PSU),
    (r'bank of maharashtra', 'Bank of Maharashtra', PSU),
    (r'punjab (?:and|&) sind', 'Punjab & Sind Bank', PSU),
    (r'pnb housing', 'PNB Housing Finance', HFC),
    (r'punjab national bank|^pnb\b', 'Punjab National Bank', PSU),
    (r'canara bank', 'Canara Bank', PSU),
    (r'union bank', 'Union Bank of India', PSU),
    (r'indian overseas bank', 'Indian Overseas Bank', PSU),
    (r'indian bank', 'Indian Bank', PSU),
    (r'uco bank', 'UCO Bank', PSU),

    (r'hdfc bank', 'HDFC Bank', PRIVATE),
    (r'icici home finance', 'ICICI Home Finance', HFC),
    (r'icici bank', 'ICICI Bank', PRIVATE),
    (r'axis finance', 'Axis Finance', NBFC),
    (r'axis bank', 'Axis Bank', PRIVATE),
    (r'kotak', 'Kotak Mahindra Bank', PRIVATE),
    (r'indusind', 'IndusInd Bank', PRIVATE),
    (r'karur vysya', 'Karur Vysya Bank', PRIVATE),
    (r'jammu (?:and|&) kashmir bank', 'Jammu & Kashmir Bank', PRIVATE),
    (r'federal bank', 'Federal Bank', PRIVATE),
    (r'\bidbi\b', 'IDBI Bank', PRIVATE),
    (r'yes bank', 'Yes Bank', PRIVATE),
    (r'dcb bank', 'DCB Bank', PRIVATE),

    (r'au small finance', 'AU Small Finance Bank', OTHER_BANK),
    (r'equitas', 'Equitas Small Finance Bank', OTHER_BANK),
    (r'ujjivan', 'Ujjivan Small Finance Bank', OTHER_BANK),
    (r'cosmos', 'Cosmos Co-operative Bank', OTHER_BANK),
    (r'deutsche bank', 'Deutsche Bank', OTHER_BANK),

    (r'lic housing', 'LIC Housing Finance', HFC),
    (r'gic housing|gichfl', 'GIC Housing Finance', HFC),
    (r'bajaj housing', 'Bajaj Housing Finance', HFC),
    (r'tata capital housing', 'Tata Capital Housing Finance', HFC),
    (r'aditya birla housing', 'Aditya Birla Housing Finance', HFC),
    (r'home ?first', 'Home First Finance', HFC),
    (r'iifl home|india infoline housing', 'IIFL Home Finance', HFC),
    (r'repco', 'Repco Home Finance', HFC),
    (r'aavas', 'Aavas Financiers', HFC),
    (r'mas rural housing', 'MAS Rural Housing & Mortgage Finance', HFC),
    (r'muthoot homefin', 'Muthoot Homefin (India)', HFC),
    (r'muthoot housing', 'Muthoot Housing Finance', HFC),
    (r'sitaa?ra housing', 'Sitaara Housing Finance', HFC),
    (r'indiabulls housing|sammaan capital', 'Sammaan Capital (formerly Indiabulls Housing Finance)', HFC),
    (r'aadhar housing', 'Aadhar Housing Finance', HFC),
    (r'capri global', 'Capri Global Housing Finance', HFC),
    (r'grihum', 'Grihum Housing Finance', HFC),
    (r'india shelter', 'India Shelter Finance', HFC),
    (r'svatantra', 'Svatantra Micro Housing Finance', HFC),
    (r'truhome', 'TruHome Finance', HFC),
    (r'nido home', 'Nido Home Finance', HFC),
    (r'piramal', 'Piramal Finance', HFC),

    (r'tata capital', 'Tata Capital', NBFC),
    (r'aditya birla', 'Aditya Birla Capital', NBFC),
    (r'cholamandalam', 'Cholamandalam Investment & Finance', NBFC),
    (r'hdb financial', 'HDB Financial Services', NBFC),
    (r'kisetsu saison', 'Kisetsu Saison Finance', NBFC),
    (r'protium', 'Protium Finance', NBFC),
    (r'ecl finance|edelweiss', 'ECL Finance (Edelweiss)', NBFC),
    (r'authum', 'Authum Investment & Infrastructure', NBFC),

    (r'arcil|asset reconstruction company \(?india', 'ARCIL (Asset Reconstruction Co. India)', ARC),
    (r'isarc|india sme asset reconstruction', 'ISARC (India SME Asset Reconstruction)', ARC),
    (r'assets? care (?:and|&) reconstruction|acre india', 'ACRE (Assets Care & Reconstruction)', ARC),
    (r'pegasus asset', 'Pegasus Assets Reconstruction', ARC),
    (r'phoenix arc', 'Phoenix ARC', ARC),
    (r'prudent arc', 'Prudent ARC', ARC),
    (r'rare asset reconstruction', 'Rare Asset Reconstruction', ARC),
    (r'omkara', 'Omkara Assets Reconstruction', ARC),
]
_COMPILED = [(re.compile(p), name, kind) for p, name, kind in INSTITUTIONS]

_SUFFIXES = re.compile(r'\b(?:limited|ltd|pvt|private|company|co(?!-)|corporation|corp|ag|the)\b')


def _clean(raw: str) -> str:
    head = (raw or '').split(' / ')[0]
    s = head.lower().replace('&', ' & ')
    s = re.sub(r'[.,]', ' ', s)
    return re.sub(r'\s+', ' ', s).strip()


def _guess_type(cleaned: str) -> str:
    if 'reconstruction' in cleaned or re.search(r'\barc\b', cleaned):
        return ARC
    if 'housing' in cleaned or 'home fin' in cleaned:
        return HFC
    if 'small finance bank' in cleaned or 'co-operative' in cleaned or 'cooperative' in cleaned or 'sahakari' in cleaned:
        return OTHER_BANK
    if 'bank' in cleaned:
        return PRIVATE
    return NBFC


def normalise_institution(raw_bank: str) -> Tuple[str, str]:
    """Returns (institution display name, institution type) for a raw Property.bank value."""
    cleaned = _clean(raw_bank)
    for pattern, name, kind in _COMPILED:
        if pattern.search(cleaned):
            return name, kind
    head = re.sub(r'[.,]', ' ', (raw_bank or '').split(' / ')[0])
    fallback = re.sub(r'\s+', ' ', re.sub(_SUFFIXES.pattern, ' ', head, flags=re.IGNORECASE)).strip()
    if fallback.isupper() or fallback.islower():
        fallback = fallback.title()
    return (fallback or 'Bank not specified'), (_guess_type(cleaned) if fallback else UNSPECIFIED)


def _officer_contacts():
    """
    Groups the permanent BankContact directory by institution. Numbers listed under many institutions are portal
    helplines rather than officers and are left out; numbers under a few institutions are flagged on each row.
    """
    from .bank_contacts import SHARED_NUMBER_INSTITUTIONS, shared_numbers
    from .models import BankContact

    rows = list(BankContact.objects.all())
    shared = shared_numbers(rows)
    helplines = {p: insts for p, insts in shared.items() if len(insts) >= SHARED_NUMBER_INSTITUTIONS}
    by_inst: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for c in rows:
        if c.phone in helplines:
            continue
        by_inst[c.institution].append({
            'id': c.id,
            'name': c.name,
            'otherNames': [n for n in c.names if n != c.name],
            'phone': c.phone,
            'designation': c.designation,
            'emails': c.emails,
            'sources': c.sources,
            'auctionCount': len(c.auction_ids),
            'recentAuctionIds': c.auction_ids[-5:],
            'alsoListedUnder': [i for i in shared.get(c.phone, []) if i != c.institution],
            'institutionType': c.institution_type,
            'firstSeenAt': c.first_seen_at.isoformat() if c.first_seen_at else None,
            'lastSeenAt': c.last_seen_at.isoformat() if c.last_seen_at else None,
        })
    for contacts in by_inst.values():
        contacts.sort(key=lambda c: (not c['name'], -c['auctionCount'], c['name'], c['phone']))
    excluded = [{'phone': p, 'institutions': len(insts)} for p, insts in sorted(helplines.items(), key=lambda kv: -len(kv[1]))]
    return by_inst, {p: i for p, i in shared.items() if p not in helplines}, excluded


def build_bank_coverage_report() -> Dict[str, Any]:
    from .automation_report import _portal_for_label
    from .serializers import PropertySerializer
    from .views import get_website_ready_queryset

    today = date.today()
    ready_ids = set(get_website_ready_queryset().values_list('id', flat=True))
    rows = Property.objects.order_by().values_list(
        'id', 'bank', 'source', 'possession_type', 'has_verified_photo', 'reserve_price', 'auction_date', 'auction_start_date',
    )

    groups: Dict[str, Dict[str, Any]] = {}
    variants: Dict[str, Counter] = defaultdict(Counter)
    portals: Dict[str, Counter] = defaultdict(Counter)
    for pk, bank, source, possession, has_photo, reserve, a_date, s_date in rows:
        name, kind = normalise_institution(bank)
        g = groups.setdefault(name, {
            'name': name, 'type': kind, 'properties': 0, 'liveOnSite': 0, 'upcomingAuctions': 0,
            'physicalPossession': 0, 'noPhoto': 0, 'reserveTotal': 0.0, 'reserveMin': None, 'reserveMax': None,
        })
        g['properties'] += 1
        g['liveOnSite'] += pk in ready_ids
        g['physicalPossession'] += 'physical' in (possession or '').lower()
        g['noPhoto'] += not has_photo
        dt = PropertySerializer.parse_auction_datetime(a_date or s_date)
        g['upcomingAuctions'] += bool(dt and dt.date() >= today)
        price = float(reserve or 0)
        if price > 0:
            g['reserveTotal'] += price
            g['reserveMin'] = price if g['reserveMin'] is None else min(g['reserveMin'], price)
            g['reserveMax'] = price if g['reserveMax'] is None else max(g['reserveMax'], price)
        variants[name][bank or '(blank)'] += 1
        portal = _portal_for_label(source)
        portals[name][portal['name'] if portal else (source or 'Unknown')] += 1

    contacts_by_inst, shared, excluded_shared = _officer_contacts()
    for name, contacts in contacts_by_inst.items():
        if name not in groups:
            # Contacts outlive their properties, so keep lenders whose auctions have all expired.
            groups[name] = {
                'name': name, 'type': contacts[0]['institutionType'] or NBFC, 'properties': 0, 'liveOnSite': 0,
                'upcomingAuctions': 0, 'physicalPossession': 0, 'noPhoto': 0, 'reserveTotal': 0.0,
                'reserveMin': None, 'reserveMax': None,
            }

    institutions = []
    for name, g in groups.items():
        g['portals'] = [{'name': p, 'count': n} for p, n in portals[name].most_common()]
        g['nameVariants'] = [{'raw': r, 'count': n} for r, n in variants[name].most_common()]
        g['contacts'] = contacts_by_inst.get(name, [])
        institutions.append(g)
    institutions.sort(key=lambda g: (g['type'] == UNSPECIFIED, -g['properties'], g['name']))

    named = [g for g in institutions if g['type'] != UNSPECIFIED]
    by_type = Counter(g['type'] for g in named)
    properties_by_type = Counter()
    for g in named:
        properties_by_type[g['type']] += g['properties']

    return {
        'success': True,
        'summary': {
            # Tribunals / liquidators sell on behalf of lenders, so they are not counted as institutions covered.
            'institutionsCovered': sum(1 for g in named if g['type'] != COURT),
            'banksCovered': sum(by_type[t] for t in (PSU, PRIVATE, OTHER_BANK)),
            'tribunalSellers': by_type[COURT],
            'totalProperties': sum(g['properties'] for g in institutions),
            'propertiesWithUnspecifiedBank': sum(g['properties'] for g in institutions if g['type'] == UNSPECIFIED),
            'rawNameVariants': sum(len(g['nameVariants']) for g in institutions),
            'officerContacts': sum(len(g['contacts']) for g in institutions),
            'namedOfficerContacts': sum(1 for g in institutions for c in g['contacts'] if c['name']),
            'institutionsWithContacts': sum(1 for g in named if g['contacts']),
            'lendersWithoutContacts': [g['name'] for g in named if not g['contacts'] and g['type'] != COURT],
            'sharedNumbers': len(shared),
            'excludedHelplineNumbers': excluded_shared,
            'byType': [
                {'type': t, 'institutions': by_type[t], 'properties': properties_by_type[t]}
                for t in (PSU, PRIVATE, OTHER_BANK, HFC, NBFC, ARC, COURT) if by_type[t]
            ],
        },
        'institutions': institutions,
    }
