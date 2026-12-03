"""
Permanent bank / lender authorised-officer contact directory.

Every saved Property feeds `record_property_contacts()` (post_save signal), which upserts each
(institution, mobile) pair into `BankContact`. Contacts are never deleted with their properties.
"""
import re
from typing import Any, Dict, Iterable, List, Optional

# Portal helplines and scraper placeholder numbers that are not bank officers.
PORTAL_PLACEHOLDER_NUMBERS = {
    '9825012345',  # synthetic default used by several scrapers when no officer number is published
    '7291981124',  # C1 India / bankeauctions.com helpline
    '9667788399',  # banksauctions.com default contact
    '8142000062',  # foreclosureindia.com default inspection coordinator
}
# A number listed under this many different institutions is a portal/helpline, not an officer.
SHARED_NUMBER_INSTITUTIONS = 5
MAX_AUCTION_IDS = 200

_GENERIC_NAME = re.compile(
    r'authori[sz]ed\s+officer|\bsarfaesi\b|recovery|helpline|support|customer|\bofficer\b|\bbranch\b|'
    r'\bbank\b|\bdesk\b|\bteam\b|\bdepartment\b|\bnodal\b|\bmanager\b|not (?:available|disclosed)|\bc1 india\b',
    re.IGNORECASE,
)
_GENERIC_EMAIL_LOCAL = re.compile(r'^(?:support|nodal|recovery|info|helpdesk|help|care|noreply|no-reply)\b', re.IGNORECASE)
_GENERIC_EMAIL_DOMAINS = ('bankeauctions.com', 'psballiance.com', 'example.com', 'bank.in')

_MOBILE = r'(?:\+?91[\s\-]?|0)?([6-9]\d{4}[\s\-]?\d{5})'
_NAME_THEN_MOBILE = re.compile(
    r'(?P<name>(?:(?:Mr|Mrs|Ms|Shri|Smt|Dr|Sh)\.?\s+)?[A-Za-z][A-Za-z.]*(?:\s+[A-Za-z][A-Za-z.]*){0,4})'
    r'\s*[\(\-:,]?\s*(?:Mob(?:ile)?\.?\s*(?:No\.?)?\s*[:\-]?\s*)?'
    + _MOBILE + r'(?!\d)'
)
_ANY_MOBILE = re.compile(r'(?<!\d)' + _MOBILE + r'(?!\d)')
_EMAIL = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)+')


def normalise_mobile(raw: Any) -> str:
    text = str(raw or '')
    if re.match(r'^\s*\(?0\d{2,4}\)?[\s\-/]', text):  # STD-code landline such as 079-26580000
        return ''
    digits = re.sub(r'\D', '', text)
    if len(digits) == 12 and digits.startswith('91'):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith('0'):
        digits = digits[1:]
    return digits if len(digits) == 10 and digits[0] in '6789' else ''


_FILLER_WORDS = {
    'contact', 'contacts', 'mob', 'mobile', 'no', 'number', 'num', 'at', 'on', 'ph', 'phone', 'tel', 'call',
    'through', 'their', 'centralized', 'centralised', 'whatsapp', 'email', 'e-mail', 'and', 'or', 'details', 'person',
    'mo', 'cont', 'conta', 'contac', 'mobi', 'mobil',  # labels cut off mid-word by portal text limits
}
_TITLES = {'mr', 'mrs', 'ms', 'shri', 'smt', 'dr', 'sh'}


def _undouble(name: str) -> str:
    """'Chandra Prakash Chhipachandra Prakash Chhipa' -> 'Chandra Prakash Chhipa' (names repeated by some portals)."""
    letters = re.sub(r'[^a-z]', '', name.lower())
    half = len(letters) // 2
    if half < 3 or len(letters) % 2 or letters[:half] != letters[half:]:
        return name
    seen = 0
    for i, ch in enumerate(name):
        if ch.isalpha():
            seen += 1
            if seen == half:
                return name[:i + 1]
    return name


def clean_person_name(raw: Any) -> str:
    words = [w for w in re.split(r'\s+', str(raw or '').strip()) if w]
    words = [w for w in words if not re.search(r'\.(?:com|in|co|org|net)\b', w, re.IGNORECASE)]
    while words and words[0].strip('.,-:()').lower() in _FILLER_WORDS:
        words.pop(0)
    while words and words[-1].strip('.,-:()').lower() in _FILLER_WORDS:
        words.pop()
    name = ' '.join(words).strip(' .,-:()')
    core = [w.strip('.').lower() for w in name.split() if w.strip('.').lower() not in _TITLES]
    if len(name) < 3 or not core or _GENERIC_NAME.search(name) or not re.search(r'[A-Za-z]{2,}', name) \
            or all(w in _FILLER_WORDS for w in core):
        return ''
    name = _undouble(name)
    return ' '.join(w.capitalize() if (w.isupper() and len(w) > 2) or w.islower() else w for w in name.split())


def _useful_email(email: str) -> str:
    email = (email or '').strip().lower()
    if not email or '@' not in email:
        return ''
    local, _, domain = email.partition('@')
    if _GENERIC_EMAIL_LOCAL.match(local) or local.startswith('recovery.') or domain in _GENERIC_EMAIL_DOMAINS:
        return ''
    return email


def extract_contacts(contact_details: str = '', primary_phone: str = '', authorised_officer: Optional[Dict] = None,
                     site_inspection: Optional[Dict] = None) -> List[Dict[str, str]]:
    """Returns [{'phone', 'name', 'designation', 'email'}] found in a property's contact fields, one per mobile."""
    found: Dict[str, Dict[str, str]] = {}

    def add(phone_raw, name='', designation='', email=''):
        phone = normalise_mobile(phone_raw)
        if not phone or phone in PORTAL_PLACEHOLDER_NUMBERS:
            return
        entry = found.setdefault(phone, {'phone': phone, 'name': '', 'designation': '', 'email': ''})
        entry['name'] = entry['name'] or clean_person_name(name)
        entry['designation'] = entry['designation'] or (str(designation or '').strip()[:200])
        entry['email'] = entry['email'] or _useful_email(email)

    text = str(contact_details or '')
    for segment in re.split(r'[|;]', text):
        for m in _NAME_THEN_MOBILE.finditer(segment):
            add(m.group(2), m.group('name'))
        for m in _ANY_MOBILE.finditer(segment):
            add(m.group(1))
    # Only pair an email with the number written immediately before it: "Name 98xxxxxxxx (name@x.com)".
    for m in re.finditer(_MOBILE + r'\s*\(\s*(' + _EMAIL.pattern + r')\s*\)', text):
        add(m.group(1), email=m.group(2))

    ao = authorised_officer if isinstance(authorised_officer, dict) else {}
    if ao.get('mobile'):
        add(ao['mobile'], ao.get('name'), ao.get('designation'), ao.get('email'))
    if ao.get('roMobile'):
        add(ao['roMobile'], ao.get('roName'))

    si = site_inspection if isinstance(site_inspection, dict) else {}
    if si.get('coordinatorMobile'):
        add(si['coordinatorMobile'], si.get('coordinatorName'))

    if primary_phone:
        # Without its own mobile, the officer record describes whoever answers the listing's primary phone.
        add(primary_phone, '' if ao.get('mobile') else ao.get('name'), '' if ao.get('mobile') else ao.get('designation'))

    return list(found.values())


def _append_unique(values: List[Any], new: Any, limit: Optional[int] = None) -> bool:
    if not new or new in values:
        return False
    values.append(new)
    if limit and len(values) > limit:
        del values[:len(values) - limit]
    return True


def record_contacts(contact_model, *, bank: str, auction_id: str, source: str, contact_details: str = '',
                    primary_phone: str = '', authorised_officer=None, site_inspection=None) -> int:
    """Upserts the contacts of one listing into `contact_model` (BankContact); returns how many were stored or enriched."""
    from .bank_coverage import normalise_institution, UNSPECIFIED

    institution, kind = normalise_institution(bank)
    if kind == UNSPECIFIED:
        return 0
    changed = 0
    for c in extract_contacts(contact_details, primary_phone, authorised_officer, site_inspection):
        obj, created = contact_model.objects.get_or_create(
            institution=institution, phone=c['phone'], defaults={'institution_type': kind},
        )
        dirty = created
        if c['name']:
            dirty |= _append_unique(obj.names, c['name'])
            if not obj.name:
                obj.name = c['name']
                dirty = True
        if c['designation'] and not obj.designation:
            obj.designation = c['designation']
            dirty = True
        dirty |= _append_unique(obj.emails, c['email'])
        dirty |= _append_unique(obj.raw_bank_names, (bank or '').strip())
        dirty |= _append_unique(obj.sources, (source or '').strip())
        dirty |= _append_unique(obj.auction_ids, str(auction_id or ''), MAX_AUCTION_IDS)
        if obj.institution_type != kind:
            obj.institution_type = kind
            dirty = True
        if dirty:
            obj.save()
            changed += 1
    return changed


def record_property_contacts(prop) -> int:
    from .models import BankContact

    return record_contacts(
        BankContact,
        bank=prop.bank, auction_id=prop.auction_id, source=prop.source,
        contact_details=prop.contact_details, primary_phone=prop.primary_phone,
        authorised_officer=prop.authorised_officer, site_inspection=prop.site_inspection,
    )


def on_property_saved(sender, instance, **kwargs):
    try:
        record_property_contacts(instance)
    except Exception as exc:  # never let directory upkeep break a property save
        print(f"[BankContacts] Could not record contacts for #{getattr(instance, 'auction_id', '?')}: {exc}")


def shared_numbers(contacts: Iterable) -> Dict[str, List[str]]:
    """phone -> institutions, for numbers listed under several institutions."""
    by_phone: Dict[str, set] = {}
    for c in contacts:
        by_phone.setdefault(c.phone, set()).add(c.institution)
    return {p: sorted(i) for p, i in by_phone.items() if len(i) > 1}
