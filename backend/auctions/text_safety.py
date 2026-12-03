"""
Keeps user- and portal-supplied text from turning into HTML when a client inserts it into a page.

The web page builds most of its markup with template strings, so a `<` in a listing title or a `"` in a
chat message would otherwise become a tag or break out of an attribute. API payloads are therefore
neutralised before they leave the server; the page escapes again when rendering.
"""
import hashlib
import re
from typing import Any

# Look-alike characters keep the text readable while making it inert as markup.
_MARKUP_CHARS = str.maketrans({"<": "‹", ">": "›", '"': "”"})
_TAG_RE = re.compile(r"<[^>]*>?")
_SPACE_RE = re.compile(r"\s+")


def neutralize_markup(value: Any, keep_gt: bool = False) -> Any:
    """
    Replaces `<`, `>` and `"` in every string of a JSON-like value (dicts, lists, nested).
    `keep_gt` leaves `>` alone for markdown text that uses it for quote blocks.
    """
    if isinstance(value, str):
        if keep_gt:
            return value.replace("<", "‹").replace('"', "”")
        return value.translate(_MARKUP_CHARS)
    if isinstance(value, list):
        return [neutralize_markup(v, keep_gt) for v in value]
    if isinstance(value, tuple):
        return tuple(neutralize_markup(v, keep_gt) for v in value)
    if isinstance(value, dict):
        return {k: neutralize_markup(v, keep_gt) for k, v in value.items()}
    return value


def clean_user_text(value: Any, max_len: int = 120) -> str:
    """Plain single-line text for names and similar profile fields: tags and markup characters removed."""
    text = _TAG_RE.sub(" ", str(value or ""))
    text = re.sub(r"[<>\"`]", "", text)
    return _SPACE_RE.sub(" ", text).strip()[:max_len]


_BAANKNET_PHOTO_DETAIL_RE = re.compile(
    r'/Property/Images/\d{4}/\d{2}/\d{2}/(\d+)/',
    re.IGNORECASE,
)
_BAANKNET_DETAIL_PATH_RE = re.compile(
    r'^(https?://(?:www\.)?baanknet\.com)/property-detail/(\d+)(?:/[a-f0-9]{40})?/?(?:[?#].*)?$',
    re.IGNORECASE,
)
_BAANKNET_AUCTION_DETAIL_RE = re.compile(
    r'baanknet\.com/auction-detail/\d+',
    re.IGNORECASE,
)


def baanknet_property_detail_id_from_photos(photos: Any) -> str:
    """Extract Baanknet propertyDetailId from CDN photo paths when the API id was not stored."""
    for ph in photos or []:
        m = _BAANKNET_PHOTO_DETAIL_RE.search(str(ph or ''))
        if m:
            return m.group(1)
    return ''


def baanknet_property_detail_url(property_detail_id: Any) -> str:
    """
    Public Baanknet listing URL.
    Route is /property-detail/<id>/<sha1('/property-detail/<id>')>; bare /property-detail/<id> soft-404s.
    """
    detail_id = str(property_detail_id or '').strip()
    if not detail_id.isdigit():
        return ''
    path = f'/property-detail/{detail_id}'
    token = hashlib.sha1(path.encode('utf-8')).hexdigest()
    return f'https://baanknet.com{path}/{token}'


def is_valid_web_url(url: Any) -> bool:
    """Returns True if url is a valid HTTP/HTTPS URL conforming to standard web structure without spaces."""
    if not isinstance(url, str):
        return False
    s = url.strip()
    if not re.match(r'^https?://[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}(?::\d+)?(?:/[^\s]*)?$', s):
        return False
    if re.search(r'official(?:%20|\s+)bank(?:%20|\s+)portal', s, re.I):
        return False
    return True


def normalize_portal_detail_url(url: Any, photos: Any = None) -> str:
    """
    Rewrites stale portal listing URLs so scrape-source links open the property page, not the portal home.
    - Repairs corrupted 'official bank portal' URLs back to their legitimate portal domains.
    - Hecta: /properties/<slug> → /property/<slug>
    - Baanknet: /auction-detail/<auctionId> 404s; /property-detail/<id> soft-404s without the sha1 token.
    """
    text = str(url or '').strip()
    if not text:
        return ''
    # Repair corrupted "official bank portal" URLs
    if re.search(r'official(?:%20|\s+)bank(?:%20|\s+)portal', text, re.I):
        # 1. CDN
        if '/Production/' in text or '/Property/Images/' in text:
            text = re.sub(r'^https?://cdn\.official(?:\s+|%20)bank(?:\s+|%20)portal', 'https://cdn.baanknet.com', text, flags=re.I)
        else:
            text = re.sub(r'^https?://cdn\.official(?:\s+|%20)bank(?:\s+|%20)portal', 'https://cdn.eauctionsindia.com', text, flags=re.I)
        # 2. eauctionsindia.org
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal\.org/storage/', 'https://www.eauctionsindia.org/storage/', text, flags=re.I)
        # 3. auctiontiger details-page and .in
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/details-page/(\d+)', r'https://www.auctiontiger.in/details-page/\1', text, flags=re.I)
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal\.in', 'https://auctiontiger.in', text, flags=re.I)
        # 4. bankeauctions.com
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/public/uploads/', 'https://www.bankeauctions.com/public/uploads/', text, flags=re.I)
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/immovable-', 'https://www.bankeauctions.com/immovable-', text, flags=re.I)
        # 5. banksauctions.com
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/v1/media/', 'https://banksauctions.com/v1/media/', text, flags=re.I)
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/notice/', 'https://banksauctions.com/notice/', text, flags=re.I)
        # 6. eauctionsindia /properties/\d+
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/properties/(\d+)', r'https://www.eauctionsindia.com/properties/\1', text, flags=re.I)
        # 7. bankauctiondeals: /properties/.*-[0-9a-f]{6}
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/properties/([a-zA-Z0-9-]+-[0-9a-f]{6})', r'https://bankauctiondeals.com/properties/\1', text, flags=re.I)
        # 8. foreclosureindia
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/auction/ahmedabad/(\d+)', r'https://foreclosureindia.com/auction/ahmedabad/\1', text, flags=re.I)
        # 9. hecta
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/property/([a-zA-Z0-9-]+)', r'https://hecta.co/property/\1', text, flags=re.I)
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/properties/([a-zA-Z0-9-]+)', r'https://hecta.co/property/\1', text, flags=re.I)
        # 10. findauction
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/auction/([a-zA-Z0-9-]+/[a-zA-Z0-9-]+)', r'https://findauction.in/auction/\1', text, flags=re.I)
        # 11. baanknet
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/property-detail/', 'https://baanknet.com/property-detail/', text, flags=re.I)
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/auction-detail/', 'https://baanknet.com/auction-detail/', text, flags=re.I)
        text = re.sub(r'^https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/p/(\d+)', r'https://baanknet.com/p/\1', text, flags=re.I)

    text = re.sub(
        r'^(https?://(?:www\.)?hecta\.co)/properties/',
        r'\1/property/',
        text,
        flags=re.IGNORECASE,
    )
    m = _BAANKNET_DETAIL_PATH_RE.match(text)
    if m:
        return baanknet_property_detail_url(m.group(2)) or text
    if _BAANKNET_AUCTION_DETAIL_RE.search(text):
        detail_id = baanknet_property_detail_id_from_photos(photos)
        if detail_id:
            return baanknet_property_detail_url(detail_id)
    return text


def resolve_portal_name(source: Any = '', url: Any = '', pid: Any = '') -> str:
    """Accurately identify portal name from listing URL domain, ID prefix, and source label."""
    src = str(source or '').strip()
    u = str(url or '').strip().lower()
    p = str(pid or '').strip().lower()

    # 1. URL domain detection (highest confidence)
    if 'hecta.co' in u:
        return 'Hecta'
    if 'baanknet.com' in u:
        return 'Baanknet'
    if 'bankauctiondeals.com' in u:
        return 'BankAuctionDeals'
    if 'auctiontiger' in u:
        return 'AuctionTiger'
    if 'banksauctions.com' in u:
        return 'BanksAuctions'
    if 'findauction.in' in u:
        return 'FindAuction'
    if 'foreclosureindia.com' in u:
        return 'ForeclosureIndia'
    if 'bankeauctions.com' in u:
        return 'BankEAuction'
    if 'bidbazaar.co' in u:
        return 'BidBazaar'
    if 'xpertauction.com' in u:
        return 'XpertAuction'
    if 'eauctionsindia.com' in u:
        return 'eAuctionsIndia'

    # 2. ID prefix detection
    if '_hecta_' in p:
        return 'Hecta'
    if '_bnet_' in p or '_bn_' in p:
        return 'Baanknet'
    if '_bad_' in p:
        return 'BankAuctionDeals'
    if '_atg_' in p:
        return 'AuctionTiger'
    if '_ba_' in p or '_bauct_' in p:
        return 'BanksAuctions'
    if '_fa_' in p:
        return 'FindAuction'
    if '_fci_' in p:
        return 'ForeclosureIndia'
    if '_c1_' in p or '_bea_' in p:
        return 'BankEAuction'
    if '_bb_' in p:
        return 'BidBazaar'
    if '_xa_' in p:
        return 'XpertAuction'

    # 3. Source string matching (if already a recognized portal name)
    if src and not re.search(r'official\s+bank\s+portal', src, re.I):
        src_lower = src.lower()
        if 'hecta' in src_lower:
            return 'Hecta'
        if 'baanknet' in src_lower:
            return 'Baanknet'
        if 'bankauctiondeals' in src_lower:
            return 'BankAuctionDeals'
        if 'auctiontiger' in src_lower:
            return 'AuctionTiger'
        if 'banksauctions' in src_lower:
            return 'BanksAuctions'
        if 'findauction' in src_lower:
            return 'FindAuction'
        if 'bankeauction' in src_lower:
            return 'BankEAuction'
        if 'bidbazaar' in src_lower:
            return 'BidBazaar'
        if 'xpertauction' in src_lower:
            return 'XpertAuction'
        if 'eauction' in src_lower and 'india' in src_lower:
            return 'eAuctionsIndia'
        return src

    # 4. Fallback for pure eAuctionsIndia IDs (e.g. eauc_902119)
    if p.startswith('eauc_') and p.count('_') == 1 and p.replace('eauc_', '').isdigit():
        return 'eAuctionsIndia'

    return 'Official Bank Portal'


def normalize_merged_portal_sources(sources: Any, photos: Any = None) -> Any:
    """Apply normalize_portal_detail_url to every entry's detailUrl and restore authentic portal names."""
    if not isinstance(sources, list):
        return sources
    out = []
    for entry in sources:
        if not isinstance(entry, dict):
            out.append(entry)
            continue
        fixed = dict(entry)
        if 'detailUrl' in fixed:
            fixed['detailUrl'] = normalize_portal_detail_url(fixed.get('detailUrl'), photos=photos)

        fixed['source'] = resolve_portal_name(
            fixed.get('source') or fixed.get('portalName'),
            fixed.get('detailUrl'),
            fixed.get('propertyId')
        )

        out.append(fixed)
    return out


VENDOR_DOMAINS = [
    r'hecta(?:\.co)?',
    r'eauctions?india(?:\.com)?',
    r'banks?auctions?(?:\.com)?',
    r'bankeauctions?(?:\.com)?',
    r'bankauctiondeals(?:\.com)?',
    r'foreclosureindia(?:\.com)?',
    r'foreclosure(?:\.com)?',
    r'auctiontiger(?:\.in|\.net)?',
    r'c1india(?:\.com)?',
    r'matexnet(?:\.com)?',
    r'ibapi(?:\.in)?',
    r'findauction(?:\.in)?',
    r'baanknet(?:\.com)?',
    r'bidbazaar(?:\.co)?',
    r'xpertauction(?:\.com)?',
    r'magicbricks(?:\.com)?',
    r'99acres(?:\.com)?',
    r'housing\.com',
]
VENDOR_PATTERN = '|'.join(VENDOR_DOMAINS)
_VENDOR_RE = re.compile(VENDOR_PATTERN, re.IGNORECASE)


def scrub_vendor_text(text: Any) -> Any:
    """Removes third-party vendor names and portal domains, replacing with clean institutional terminology while preserving URLs."""
    if not isinstance(text, str) or not text.strip():
        return text

    trimmed = text.strip()
    if trimmed.startswith(('http://', 'https://')):
        return trimmed

    # Embedded URL shield: mask all URLs before regex replacement so URLs are never corrupted
    shielded_urls = []
    def mask_url(match):
        token = f"___URL_SHIELD_{len(shielded_urls)}___"
        shielded_urls.append(match.group(0))
        return token

    s = re.sub(r'https?://[^\s"\'<>]+', mask_url, text)

    # 1. Clean 'as listed on <vendor>'
    s = re.sub(
        rf'as\s+listed\s+on\s+(?:{VENDOR_PATTERN})[\s.]*',
        'under statutory SARFAESI notice. ',
        s,
        flags=re.IGNORECASE,
    )
    # 2. Clean 'auction listed on <vendor> (<#id>)'
    s = re.sub(
        rf'(?:(?:SARFAESI|e-auction|auction|foreclosure)\s+)*(?:auction\s+)?listed\s+on\s+(?:{VENDOR_PATTERN})\s*(\([^)]*\))?',
        r'statutory SARFAESI auction record \1',
        s,
        flags=re.IGNORECASE,
    )
    # 3. Clean caveat sentences like 'are not public on <vendor>; verify with the bank before bidding'
    s = re.sub(
        rf'are\s+not\s+public\s+on\s+(?:{VENDOR_PATTERN})[;,]?\s*verify\s+with\s+the\s+bank\s+(?:before|prior\s+to)\s+bidding\.?',
        'should be verified directly with the bank recovery branch before bidding.',
        s,
        flags=re.IGNORECASE,
    )
    s = re.sub(
        rf'\b(?:public|listed|available)\s+on\s+(?:{VENDOR_PATTERN})',
        'on official bank auction record',
        s,
        flags=re.IGNORECASE,
    )
    # 4. Clean 'foreclosure listing'
    s = re.sub(
        r'\bforeclosure\s+listing\b',
        'statutory recovery auction',
        s,
        flags=re.IGNORECASE,
    )
    # 5. Clean caveat sentences mentioning account requirements
    s = re.sub(
        rf'need\s+an\s+(?:{VENDOR_PATTERN})\s+account[;,]?',
        'are subject to statutory bank terms;',
        s,
        flags=re.IGNORECASE,
    )
    # 6. Any stray vendor names or domains
    s = re.sub(
        rf'\b(?:{VENDOR_PATTERN})\b',
        'official bank portal',
        s,
        flags=re.IGNORECASE,
    )
    # Normalize duplicate words / punctuation / whitespace
    s = re.sub(r'\bSARFAESI\s+SARFAESI\b', 'SARFAESI', s, flags=re.IGNORECASE)
    s = re.sub(r'\bauction\s+auction\b', 'auction', s, flags=re.IGNORECASE)
    s = re.sub(r'\s{2,}', ' ', s)
    s = re.sub(r'\s+\.', '.', s)

    # Restore shielded URLs intact
    for idx, u in enumerate(shielded_urls):
        s = s.replace(f"___URL_SHIELD_{idx}___", u)

    return s.strip()


def sanitize_vendor_mentions(value: Any, key: str = '') -> Any:
    """Recursively scrubs vendor names from strings, dicts, lists, and tuples, preserving raw media and portal URLs."""
    if isinstance(value, str):
        # Do not corrupt functional asset URLs or IDs
        if (
            key in (
                'photos', 'imageUrl', 'realPhotoUrl', 'photoUrl',
                'statutoryNoticePdf', 'walkthroughVideos', 'walkthrough_videos',
                'detailUrl', 'originalSourceUrl', 'officialBankUrl', 'serviceProviderSearchUrl',
                'auctionId', 'bankPropertyCode', 'loanCustomerId', 'url', 'href', 'noticeUrl',
                'source', 'portalName', 'portal_name', 'portalSource', 'portal',
                'webglTextureUrl', 'rawUrl', 'streetViewEmbedUrl', 'streetViewDirectUrl',
            )
            or value.strip().startswith(('http://', 'https://', '/media/', 'data:', '/api/v1/proxy-image'))
        ):
            return value
        return scrub_vendor_text(value)
    if isinstance(value, list):
        if key == 'mergedPortalSources':
            return normalize_merged_portal_sources(value)
        return [sanitize_vendor_mentions(v, key=key) for v in value]
    if isinstance(value, tuple):
        return tuple(sanitize_vendor_mentions(v, key=key) for v in value)
    if isinstance(value, dict):
        return {k: sanitize_vendor_mentions(v, key=k) for k, v in value.items()}
    return value
