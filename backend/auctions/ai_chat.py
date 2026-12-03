import re
import urllib.request
import urllib.parse
import json
import os
import socket
import time
import difflib
from decimal import Decimal
from django.db.models import Q
from .models import Property
from .serializers import PropertySerializer


# 140+ Ahmedabad & Periphery Micro-Markets (ordered longest-first during matching)
LOCALITIES = [
    'thakkarbapa nagar', 'vivekanand nagar', 'khodiyar nagar', 'khodiyarnagar',
    'nana chiloda', 'mota chiloda', 'chiloda',
    'sindhu bhavan', 'sg highway', 'science city', 'new maninagar', 'new naroda',
    'new ranip', 'ashram road', 'cg road', 'law garden', 'jivraj park', 'gulbai tekra',
    'nava vadaj', 'old vadaj', 'south bopal', 'kuber nagar', 'kubernagar', 'saijpur bogha',
    'saijpur', 'meghani nagar', 'meghaninagar', 'anand nagar', 'anandnagar', 'nirnay nagar',
    'nirnaynagar', 'nehru nagar', 'nehrunagar', 'lal darwaja', 'relief road', 'drive in',
    'chanakyapuri', 'krishnanagar', 'thakkarnagar', 'vaishnodevi', 'shantipura', 'jagatpur',
    'sattadhar', 'tapovan', 'prahladnagar', 'bodakdev', 'bopal', 'shela', 'satellite',
    'shyamal', 'vastrapur', 'naroda', 'odhav', 'maninagar', 'sanand', 'changodar', 'gota',
    'thaltej', 'nikol', 'hanspura', 'vatva', 'paldi', 'daskroi', 'dascroi', 'dholka',
    'viramgam', 'bapunagar', 'asarwa', 'asarva', 'navrangpura', 'memnagar', 'chandkheda',
    'zundal', 'motera', 'sabarmati', 'chandlodiya', 'naranpura', 'shahibaug', 'kankaria',
    'ellisbridge', 'ambawadi', 'vejalpur', 'jodhpur', 'sola', 'hebatpur', 'iskcon', 'iscon',
    'ambli', 'bhadaj', 'tragad', 'shilaj', 'ghuma', 'makarba', 'juhapura', 'jamalpur',
    'khokhra', 'ctm', 'hatkeshwar', 'vastral', 'ramol', 'lambha', 'narol', 'isanpur',
    'ranip', 'kalol', 'bavla', 'dahegam', 'bareja', 'usmanpura', 'ghatlodia', 'ghatlodiya',
    'kathwada', 'hathijan', 'vinzol', 'geratpur', 'singarwa', 'saraspur', 'gomtipur',
    'rakhial', 'amraiwadi', 'behrampura', 'danilimda', 'vasna', 'gurukul', 'vadaj',
    'koteshwar', 'sughad', 'bhat', 'adalaj', 'khoraj', 'ognaj', 'lapkaman', 'godhavi',
    'telav', 'sanathal', 'bakrol', 'aslali', 'sarkhej', 'vishala', 'fatehwadi', 'moraiya',
    'matoda', 'pipan', 'mithakhali', 'panjrapole', 'shivranjani', 'kalupur', 'dariapur',
    'khadiya', 'raipur', 'astodia', 'khanpur', 'mirzapur'
]

LOCALITY_SYNONYMS = {
    'asarwa': ['asarwa', 'asarva'],
    'asarva': ['asarwa', 'asarva'],
    'daskroi': ['daskroi', 'dascroi', 'daskoi'],
    'dascroi': ['daskroi', 'dascroi', 'daskoi'],
    'iskcon': ['iskcon', 'iscon'],
    'iscon': ['iskcon', 'iscon'],
    'ghatlodia': ['ghatlodia', 'ghatlodiya'],
    'ghatlodiya': ['ghatlodia', 'ghatlodiya'],
    'nana chiloda': ['nana chiloda', 'chiloda'],
    'mota chiloda': ['mota chiloda', 'chiloda'],
    'kubernagar': ['kubernagar', 'kuber nagar'],
    'meghaninagar': ['meghaninagar', 'meghani nagar'],
    'sg highway': ['sg highway', 'sola', 'bopal', 'satellite'],
    'sindhu bhavan': ['sindhu bhavan', 'bopal', 'sola', 'satellite'],
}

# Out-of-Scope Cities (Gujarat, India & International) -> triggers & closest Ahmedabad corridor suggestion
OUTSIDE_CITIES_MAP = {
    'Vadodara (Baroda)': {
        'triggers': ['vadodara', 'baroda', 'vadodra', 'vadodaraa', 'barodaa', 'alkapuri', 'waghodia', 'manjalpur', 'gotri'],
        'corridor_hint': 'our **South-East Ahmedabad / Express Highway Corridor** (*Maninagar, Vatva, Nikol, CTM, Narol* — located right at the start of the NE-1 Ahmedabad–Vadodara Expressway)'
    },
    'Surat': {
        'triggers': ['surat', 'suratt', 'vesu', 'adajan', 'varachha', 'katargam'],
        'corridor_hint': 'our **South-East Ahmedabad & Ring Road Corridor** (*Maninagar, Vatva, Narol, Nikol, Odhav*)'
    },
    'Rajkot': {
        'triggers': ['rajkot', 'rajkott', 'kalawad road', 'mavdi'],
        'corridor_hint': 'our **West & South-West Ahmedabad Highway Corridor** (*Bopal, Sarkhej, Sanand, Bavla, Changodar* — direct NH-47 connectivity towards Saurashtra)'
    },
    'Gandhinagar / GIFT City': {
        'triggers': ['gandhinagar', 'gandhingar', 'gift city', 'kudasan', 'sargasan', 'infocity', 'adani shantigram'],
        'corridor_hint': 'our **North Ahmedabad / Gandhinagar Highway Belt** (*Chandkheda, Motera, Sabarmati, New Ranip, Sola, Science City* — just 10–15 minutes from Gandhinagar)'
    },
    'Anand / Nadiad': {
        'triggers': ['anand', 'nadiad', 'vallabh vidyanagar', 'karamsad'],
        'corridor_hint': 'our **East & South-East Ahmedabad Corridor** (*Maninagar, Vatva, Nikol, Ramol, Daskroi*)'
    },
    'Mehsana / North Gujarat': {
        'triggers': ['mehsana', 'mahesana', 'palanpur', 'himatnagar', 'patan', 'unjha', 'visnagar', 'kadi'],
        'corridor_hint': 'our **North Ahmedabad Growth Corridor** (*Chandkheda, Motera, Sabarmati, Ranip, Kalol*)'
    },
    'Saurashtra / Kutch (Bhavnagar, Jamnagar, Morbi, Bhuj)': {
        'triggers': ['bhavnagar', 'jamnagar', 'junagadh', 'morbi', 'surendranagar', 'amreli', 'porbandar', 'veraval', 'dwarka', 'somnath', 'bhuj', 'kutch', 'gandhidham', 'mundra', 'botad'],
        'corridor_hint': 'our **West Ahmedabad & Sanand–Bavla Corridor** (*Bopal, Paldi, Satellite, Sanand, Bavla, Changodar*)'
    },
    'South & Central Gujarat (Bharuch, Vapi, Valsad, Navsari, Godhra)': {
        'triggers': ['bharuch', 'ankleshwar', 'vapi', 'valsad', 'navsari', 'godhra', 'dahod', 'halol'],
        'corridor_hint': 'our **East & South Ahmedabad Corridor** (*Maninagar, Nikol, Naroda, Odhav, Vatva*)'
    },
    'Mumbai / Maharashtra (Pune, Thane, Nagpur)': {
        'triggers': ['mumbai', 'bombay', 'mumbaai', 'pune', 'thane', 'navi mumbai', 'nagpur', 'nashik', 'bandra', 'andheri', 'borivali', 'maharashtra'],
        'corridor_hint': 'our **Prime West Ahmedabad Institutional Corridor** (*Paldi, Navrangpura, Bopal, Sola, Satellite*)'
    },
    'Delhi NCR (Noida, Gurgaon)': {
        'triggers': ['delhi', 'new delhi', 'noida', 'gurgaon', 'gurugram', 'faridabad', 'ghaziabad'],
        'corridor_hint': 'our **Prime West & Central Ahmedabad Corridor** (*Paldi, Navrangpura, Bopal, Science City*)'
    },
    'Bangalore / Hyderabad / Chennai / Other Metro': {
        'triggers': ['bangalore', 'bengaluru', 'banglore', 'hyderabad', 'hydrabad', 'chennai', 'kolkata', 'jaipur', 'udaipur', 'indore', 'bhopal', 'lucknow', 'chandigarh', 'kochi', 'goa', 'dubai', 'london', 'usa', 'canada'],
        'corridor_hint': 'our **Ahmedabad Smart City Corridors** (*Paldi, Bopal, Nikol, Naroda, Chandkheda*)'
    }
}


def detect_outside_cities(lower: str):
    """Detect if the user is asking for properties in a city outside Ahmedabad."""
    # Strip 'bank of baroda' / 'baroda bank' so Bank of Baroda queries aren't mistaken for Vadodara/Baroda city
    cleaned = re.sub(r'\b(?:bank\s+of\s+baroda|baroda\s+bank)\b', ' ', lower)
    matched_cities = []
    for city_label, cfg in OUTSIDE_CITIES_MAP.items():
        for trig in cfg['triggers']:
            if re.search(rf'\b{re.escape(trig)}\b', cleaned):
                matched_cities.append({'label': city_label, 'matched_term': trig.title(), 'corridor_hint': cfg['corridor_hint']})
                break
    return matched_cities

# Comprehensive Bank Canonical Names -> Search Aliases & DB Substrings
BANK_ALIASES = {
    'State Bank of India (SBI)': {
        'triggers': ['state bank of india', 'sbi', 'state bank'],
        'db_terms': ['state bank of india', 'sbi']
    },
    'Punjab National Bank (PNB)': {
        'triggers': ['punjab national bank', 'pnb'],
        'db_terms': ['punjab national bank', 'pnb']
    },
    'Punjab & Sind Bank (PSB)': {
        'triggers': ['punjab & sind', 'punjab and sind', 'psb'],
        'db_terms': ['punjab & sind', 'punjab and sind']
    },
    'PNB Housing Finance': {
        'triggers': ['pnb housing'],
        'db_terms': ['pnb housing']
    },
    'Bank of Baroda (BoB)': {
        'triggers': ['bank of baroda', 'bob', 'baroda bank'],
        'db_terms': ['bank of baroda', 'bob']
    },
    'Bank of India (BoI)': {
        'triggers': ['bank of india', 'boi'],
        'db_terms': ['bank of india']
    },
    'Canara Bank': {
        'triggers': ['canara bank', 'canara'],
        'db_terms': ['canara']
    },
    'Union Bank of India': {
        'triggers': ['union bank of india', 'union bank', 'uboi'],
        'db_terms': ['union bank']
    },
    'Indian Bank': {
        'triggers': ['indian bank'],
        'db_terms': ['indian bank']
    },
    'Yes Bank': {
        'triggers': ['yes bank'],
        'db_terms': ['yes bank']
    },
    'ICICI Bank': {
        'triggers': ['icici bank', 'icici'],
        'db_terms': ['icici']
    },
    'HDFC Bank': {
        'triggers': ['hdfc bank', 'hdfc'],
        'db_terms': ['hdfc']
    },
    'Axis Bank': {
        'triggers': ['axis bank', 'axis'],
        'db_terms': ['axis']
    },
    'LIC Housing Finance': {
        'triggers': ['lic housing', 'lichfl', 'lic'],
        'db_terms': ['lic housing']
    },
    'Repco Home Finance': {
        'triggers': ['repco home', 'repco'],
        'db_terms': ['repco']
    },
    'Tata Capital': {
        'triggers': ['tata capital', 'tata'],
        'db_terms': ['tata capital']
    },
    'Deutsche Bank': {
        'triggers': ['deutsche bank', 'deutsche'],
        'db_terms': ['deutsche']
    },
    'Edelweiss ARC': {
        'triggers': ['edelweiss', 'earc'],
        'db_terms': ['edelweiss']
    },
    'Nido Home Finance': {
        'triggers': ['nido home', 'nido'],
        'db_terms': ['nido']
    },
    'Debts Recovery Tribunal (DRT)': {
        'triggers': ['debts recovery tribunal', 'drt', 'tribunal'],
        'db_terms': ['debts recovery tribunal', 'drt']
    },
    'UCO Bank': {
        'triggers': ['uco bank', 'uco'],
        'db_terms': ['uco']
    },
    'Central Bank of India': {
        'triggers': ['central bank of india', 'central bank', 'cbi'],
        'db_terms': ['central bank']
    },
    'Indian Overseas Bank (IOB)': {
        'triggers': ['indian overseas bank', 'iob'],
        'db_terms': ['indian overseas']
    },
    'Kotak Mahindra Bank': {
        'triggers': ['kotak mahindra', 'kotak'],
        'db_terms': ['kotak']
    },
    'IDBI Bank': {
        'triggers': ['idbi bank', 'idbi'],
        'db_terms': ['idbi']
    },
}

_OLLAMA_CACHE = {'checked_at': 0.0, 'available': False}


def format_inr(val: float) -> str:
    """Format float amount in Indian numbering system (₹XX,XX,XXX)."""
    try:
        num = int(round(float(val)))
        if num <= 0:
            return "₹0"
        s = str(num)
        if len(s) <= 3:
            return f"₹{s}"
        last3 = s[-3:]
        rest = s[:-3]
        parts = []
        while len(rest) > 2:
            parts.append(rest[-2:])
            rest = rest[:-2]
        if rest:
            parts.append(rest)
        parts.reverse()
        return f"₹{','.join(parts)},{last3}"
    except Exception:
        return f"₹{val}"


EXPLICIT_TYPO_MAP = {
    'phicical': 'physical',
    'phcyal': 'physical',
    'physicl': 'physical',
    'physcal': 'physical',
    'phisical': 'physical',
    'pysical': 'physical',
    'phiscal': 'physical',
    'fysical': 'physical',
    'physcial': 'physical',
    'phisicall': 'physical',
    'phicisal': 'physical',
    'symbolc': 'symbolic',
    'symblc': 'symbolic',
    'simbolic': 'symbolic',
    'symoblic': 'symbolic',
    'symbloic': 'symbolic',
    'symboic': 'symbolic',
    'symbolik': 'symbolic',
    'simbolik': 'symbolic',
    'symbollic': 'symbolic',
    'whcih': 'which',
    'wich': 'which',
    'whitch': 'which',
    'wch': 'which',
    'prefere': 'prefer',
    'preffer': 'prefer',
    'prfer': 'prefer',
    'prefr': 'prefer',
    'recommed': 'recommend',
    'recomend': 'recommend',
    'reccomend': 'recommend',
    'sugest': 'suggest',
    'sugget': 'suggest',
    'proprty': 'property',
    'propety': 'property',
    'propery': 'property',
    'propert': 'property',
    'propertie': 'property',
    'propeties': 'properties',
    'possesion': 'possession',
    'posession': 'possession',
    'possestion': 'possession',
    'possion': 'possession',
    'budjet': 'budget',
    'buget': 'budget',
    'ahemdabad': 'ahmedabad',
    'ahmadabad': 'ahmedabad',
    'ahmedbad': 'ahmedabad',
    'comercial': 'commercial',
    'commecial': 'commercial',
    'resdential': 'residential',
    'residencial': 'residential',
    'residancial': 'residential',
    'indusrtial': 'industrial',
    'aprtment': 'apartment',
    'aksed': 'asked',
    'invstment': 'investment',
    'investmnt': 'investment',
    'aucton': 'auction',
    'possesssion': 'possession',
    'manu': 'many',
    'manny': 'many',
    'mny': 'many',
    'couunt': 'count',
    'cnt': 'count',
    'numbr': 'number',
    'ketla': 'how many',
    'kitna': 'how many',
    'kitne': 'how many',
    'kaya': 'which',
    'konse': 'which',
    'konsa': 'which',
    'konsi': 'which',
    'chavi': 'keys',
    'tenament': 'tenement',
    'teneament': 'tenement',
}

LANDMARK_TO_LOCALITIES_MAP = {
    'Ahmedabad Airport / Hanspura–Naroda Belt': {
        'triggers': ['near airport', 'airport road', 'sardar patel airport', 'ahmedabad airport', 'svpi airport'],
        'localities': ['hanspura', 'naroda', 'asarwa']
    },
    'Kalupur Railway Station / Central-East Corridor': {
        'triggers': ['near railway station', 'kalupur station', 'railway station', 'kalupur railway'],
        'localities': ['asarwa', 'maninagar', 'khokhra']
    },
    'Civil Hospital / Asarwa–Naroda Belt': {
        'triggers': ['civil hospital', 'near civil'],
        'localities': ['asarwa', 'naroda']
    },
    'Sabarmati Riverfront / Ashram Road Belt': {
        'triggers': ['near riverfront', 'sabarmati riverfront', 'riverfront'],
        'localities': ['paldi', 'navrangpura', 'asarwa']
    },
    'Gujarat University / IIM West Corridor': {
        'triggers': ['gujarat university', 'near iim', 'iim ahmedabad', 'near university'],
        'localities': ['navrangpura', 'paldi', 'satellite']
    },
    'SG Highway / West Growth Corridor': {
        'triggers': ['near sg highway', 's g highway', 'sg road', 's.g. highway'],
        'localities': ['sola', 'bopal', 'satellite']
    },
    'SP Ring Road Growth Belt': {
        'triggers': ['near ring road', 'sp ring road', 's p ring road', 'ring road'],
        'localities': ['nikol', 'bopal', 'vatva', 'odhav', 'chandkheda']
    }
}


def detect_landmark_localities(lower: str):
    """Map Ahmedabad landmarks ('near airport', 'near railway station', 'near sg highway') to nearby DB localities."""
    lower = (lower or "").lower()
    for label, cfg in LANDMARK_TO_LOCALITIES_MAP.items():
        for trig in cfg['triggers']:
            if trig in lower:
                return cfg['localities'], label
    return [], None

CONVERSATIONAL_VOCAB = [
    'physical', 'symbolic', 'possession', 'property', 'properties', 'which',
    'prefer', 'recommend', 'suggest', 'place', 'location', 'locality', 'budget',
    'commercial', 'residential', 'industrial', 'apartment', 'bungalow', 'cheapest',
    'expensive', 'investment', 'compare', 'difference', 'mortgage', 'encumbrance'
]


DEVANAGARI_DIGITS_MAP = {
    '०': '0', '१': '1', '२': '2', '३': '3', '४': '4',
    '५': '5', '६': '6', '७': '7', '८': '8', '९': '9'
}

HINDI_LOCALITY_MAP = {
    'नारोदा': 'naroda', 'निकोल': 'nikol', 'पालड़ी': 'paldi', 'पालडी': 'paldi',
    'बोपल': 'bopal', 'वटवा': 'vatva', 'मणिनगर': 'maninagar', 'चांदखेड़ा': 'chandkheda',
    'साणंद': 'sanand', 'ओढ़व': 'odhav', 'वस्त्राल': 'vastral', 'गोटा': 'gota',
    'मोटेरा': 'motera', 'नारोल': 'narol', 'असारवा': 'asarwa', 'सरखेज': 'sarkhej',
    'थालतेज': 'thaltej', 'घाटलोडिया': 'ghatlodia', 'मेघानीनगर': 'meghaninagar'
}

def normalize_conversational_typos(text: str):
    """
    Auto-correct domain & conversational typos ('phicical' -> 'physical', 'whcih' -> 'which',
    'prefere' -> 'prefer', 'symbolc' -> 'symbolic', 'propert' -> 'property') and return
    (normalized_lower_text, list_of_corrections). Also maps Devanagari numerals to standard digits.
    """
    # Normalize Devanagari numerals
    for d_char, s_digit in DEVANAGARI_DIGITS_MAP.items():
        if d_char in text:
            text = text.replace(d_char, s_digit)

    corrections = []
    tokens = re.findall(r"[A-Za-z0-9₹#%.\u0900-\u097F\-]+|[^A-Za-z0-9₹#%.\u0900-\u097F\-]+", text.lower())
    out = []
    for tok in tokens:
        if re.match(r"^[a-z]{4,}$", tok):
            if tok in EXPLICIT_TYPO_MAP:
                corr = EXPLICIT_TYPO_MAP[tok]
                if corr != tok:
                    corrections.append((tok, corr))
                out.append(corr)
                continue
            if tok not in CONVERSATIONAL_VOCAB and tok not in LOCALITIES:
                close = difflib.get_close_matches(tok, CONVERSATIONAL_VOCAB, n=1, cutoff=0.82)
                if close and close[0] != tok:
                    corrections.append((tok, close[0]))
                    out.append(close[0])
                    continue
        out.append(tok)
    return "".join(out), corrections


WORD_TO_NUM = {
    'one': 1, 'single': 1, 'two': 2, 'couple': 2, 'three': 3,
    'four': 4, 'five': 5, 'six': 6, 'seven': 7, 'eight': 8, 'nine': 9, 'ten': 10,
    'एक': 1, 'दो': 2, 'तीन': 3, 'चार': 4, 'पांच': 5
}


def parse_requested_count(lower: str):
    """
    Extract explicit requested number of properties from queries like:
    - 'give me 2 physical', 'show 2 properties', 'give me one', 'only 1 property', 'top 4 flats', 'any 2'
    Safely ignores numbers attached to units (2BHK, 20L, 1.5Cr, 1000 sqft, 24 hour, 10% emd, #891198).
    """
    if re.search(r'\b(?:give\s+me\s+one|pick\s+one|choose\s+one|only\s+one|just\s+one|only\s+1|just\s+1|any\s+one|single\s+property|one\s+best)\b', lower):
        return 1

    m_verb = re.search(
        r'\b(?:give\s+me|show\s+me|show|list|find\s+me|find|suggest|recommend|pick|top|only|just|any)\s+(one|single|two|couple|three|four|five|six|[1-9]|10)\b(?!\s*(?:bhk|l\b|lac|lakh|cr|crore|k\b|sq|ft|m\b|yd|var|%|hour|hr|day|yr|year))',
        lower
    )
    if m_verb:
        raw = m_verb.group(1)
        return WORD_TO_NUM.get(raw, int(raw) if raw.isdigit() else 3)

    m_noun = re.search(
        r'\b(one|single|two|three|four|five|[1-9]|10)\s+(?:best\s+|top\s+|good\s+)?(?:physical|symbolic|residential|commercial|industrial|verified|auction)?\s*(?:property|properties|flats?|apartments?|options?|assets?|plots?|shops?|offices?)\b',
        lower
    )
    if m_noun:
        raw = m_noun.group(1)
        return WORD_TO_NUM.get(raw, int(raw) if raw.isdigit() else 3)

    return None


def parse_user_budget(msg: str):
    """
    Parse natural language budget constraints:
    - Hindi budget phrases: "15 से 30 लाख", "30 लाख से कम", "1 करोड़ से अधिक"
    - EMD-specific budget: "emd under 3L", "emd below 5 lakhs"
    - Range queries: "between 20L and 50L", "from 25 lakhs to 60 lakhs", "50L to 1.2Cr", "20-40L"
    - Lower-bound queries: "above 50L", "over 1 Cr", "more than 30 lakhs"
    - Upper-bound queries: "under 40L", "below 1.5 Cr", "budget 30 lakhs"
    - Semantic tiers: "affordable / sasta" (<35L), "luxury" (>80L) — safely ignores "cheapest" superlative!
    """
    lower = msg.lower()

    # 0A. Hindi Range: "15 लाख से 30 लाख", "15 से 30 लाख"
    hi_range = re.search(r'₹?\s*(\d+(?:\.\d+)?)\s*(?:लाख|करोड़)?\s*(?:से|to|-|–)\s*₹?\s*(\d+(?:\.\d+)?)\s*(लाख|करोड़)', lower)
    if hi_range:
        v1 = float(hi_range.group(1))
        v2 = float(hi_range.group(2))
        u2 = hi_range.group(3)
        mult = 10000000 if 'करोड़' in u2 else 100000
        low_val = min(v1, v2) * mult
        high_val = max(v1, v2) * mult
        return {
            'min': low_val,
            'max': high_val,
            'is_exact_range': True,
            'label': f'{format_inr(low_val)} – {format_inr(high_val)}'
        }

    # 0B. Hindi Under: "30 लाख से कम", "30 लाख तक", "30 लाख के अंदर"
    hi_under = re.search(r'₹?\s*(\d+(?:\.\d+)?)\s*(लाख|करोड़)\s*(?:से\s*कम|तक|अंदर|के\s*अंदर|के\s*नीचे|भीतर)', lower)
    if hi_under:
        val = float(hi_under.group(1))
        mult = 10000000 if 'करोड़' in hi_under.group(2) else 100000
        return {'min': 0, 'max': val * mult, 'label': f'Under {format_inr(val * mult)}'}

    # 0C. Hindi Above: "50 लाख से अधिक", "1 करोड़ से ज्यादा", "50 लाख के ऊपर"
    hi_above = re.search(r'₹?\s*(\d+(?:\.\d+)?)\s*(लाख|करोड़)\s*(?:से\s*अधिक|से\s*ज्यादा|के\s*ऊपर|से\s*ऊपर)', lower)
    if hi_above:
        val = float(hi_above.group(1))
        mult = 10000000 if 'करोड़' in hi_above.group(2) else 100000
        return {'min': val * mult, 'max': float('inf'), 'label': f'Above {format_inr(val * mult)}'}

    # 0D. Hindi Single: "30 लाख", "1 करोड़"
    hi_single = re.search(r'₹?\s*(\d+(?:\.\d+)?)\s*(लाख|करोड़)', lower)
    if hi_single:
        val = float(hi_single.group(1))
        mult = 10000000 if 'करोड़' in hi_single.group(2) else 100000
        return {'min': 0, 'max': val * mult, 'label': f'Under {format_inr(val * mult)}'}

    # 0. EMD-Specific Budget ("EMD under 2 lakhs", "EMD below 5L")
    emd_match = re.search(
        r'\bemd\s+(?:under|below|upto|less than|within|of)?\s*₹?\s*(\d+(?:\.\d+)?)\s*(l|lac|lacs|lakh|lakhs|cr|crore|crores|k|thousand)?\b',
        lower
    )
    if emd_match:
        val = float(emd_match.group(1))
        u = (emd_match.group(2) or 'l').lower()
        mult = 10000000 if u.startswith('c') else (1000 if u.startswith(('k', 't')) else 100000)
        emd_max = val * mult
        return {
            'min': 0,
            'max': emd_max * 10,
            'emd_max': emd_max,
            'is_exact_range': True,
            'label': f'EMD Under {format_inr(emd_max)} (Reserve ≤ {format_inr(emd_max * 10)})'
        }

    # 1. Explicit Range: "between 20L and 50L", "from 20 lakhs to 50 lakhs", "50L to 1.5Cr", "20 - 40 lakhs"
    range_match = re.search(
        r'(?:between|from)?\s*₹?\s*(\d+(?:\.\d+)?)\s*(l|lac|lacs|lakh|lakhs|cr|crore|crores)?\s*(?:and|to|-|–)\s*₹?\s*(\d+(?:\.\d+)?)\s*(l|lac|lacs|lakh|lakhs|cr|crore|crores)\b',
        lower
    )
    if range_match:
        v1 = float(range_match.group(1))
        u1 = (range_match.group(2) or range_match.group(4) or 'l').lower()
        v2 = float(range_match.group(3))
        u2 = (range_match.group(4) or 'l').lower()
        mult1 = 10000000 if u1.startswith('c') else 100000
        mult2 = 10000000 if u2.startswith('c') else 100000
        low_val = min(v1 * mult1, v2 * mult2)
        high_val = max(v1 * mult1, v2 * mult2)
        return {
            'min': low_val,
            'max': high_val,
            'is_exact_range': True,
            'label': f'{format_inr(low_val)} – {format_inr(high_val)}'
        }

    # 2. Above / Minimum Bound: "above 50L", "over 1 Cr", "more than 30 lakhs"
    above_match = re.search(
        r'(?:above|over|more than|minimum|min|starting from|at least|>)\s*₹?\s*(\d+(?:\.\d+)?)\s*(l|lac|lacs|lakh|lakhs|cr|crore|crores)\b',
        lower
    )
    if above_match:
        val = float(above_match.group(1))
        u = above_match.group(2).lower()
        mult = 10000000 if u.startswith('c') else 100000
        min_val = val * mult
        return {'min': min_val, 'max': float('inf'), 'is_exact_range': True, 'label': f'Above {format_inr(min_val)}'}

    # 3. Single Crore Bound
    crore_match = re.search(r'(?:budget|under|below|around|upto|within|less than|max)?\s*(?:of|is|:)?\s*₹?\s*(\d+(?:\.\d+)?)\s*(?:cr|crore|crores)\b', lower)
    if crore_match:
        val = float(crore_match.group(1)) * 10000000
        return {'min': 0, 'max': val, 'label': f'Under ₹{crore_match.group(1)} Crore'}

    # 4. Single Lakh Bound (ignore if preceded by "tds above" or "1% tds")
    if not re.search(r'\btds\b.*\b50\s*l', lower):
        lakh_match = re.search(r'(?:budget|under|below|around|approx|upto|within|less than|max)?\s*(?:of|is|:)?\s*₹?\s*(\d+(?:\.\d+)?)\s*(?:lakhs?|lacs?|l)\b', lower)
        if lakh_match:
            val = float(lakh_match.group(1)) * 100000
            return {'min': 0, 'max': val, 'is_unrealistic_low': val < 180000, 'label': f'Under ₹{lakh_match.group(1)} Lakhs'}

    # 4B. Explicit Rupees / Thousands / Free ("500 rupees", "under 10000 rs", "50 thousand", "free property")
    if re.search(r'\b(?:free\s+(?:property|properties|flat|house|makan|plot)|0\s*(?:rs|rupees|inr)|without\s+money)\b', lower):
        return {'min': 0, 'max': 0, 'is_unrealistic_low': True, 'label': '₹0 (Free)'}

    rupee_thousand_match = re.search(
        r'(?:budget|under|below|in|for|upto|less than|within|at)?\s*₹?\s*(\d+(?:,\d+)*(?:\.\d+)?)\s*(thousand|k|hazar|hazaar|rs\.?|rupees?|inr)\b',
        lower
    )
    if rupee_thousand_match:
        raw_num = float(rupee_thousand_match.group(1).replace(',', ''))
        unit_str = rupee_thousand_match.group(2).lower()
        val = raw_num * 1000 if unit_str in ('thousand', 'k', 'hazar', 'hazaar') else raw_num
        return {
            'min': 0,
            'max': val,
            'is_unrealistic_low': val < 180000,
            'label': f'Under {format_inr(val)}'
        }

    # 5. Bare "under X" (only if not followed by sq/ft/m/yd/bhk/days/hours/%)
    under_match = re.search(r'(?:under|below|upto|less than)\s*₹?\s*(\d+(?:\.\d+)?)\b(?!\s*(?:sq|ft|feet|m\b|mtr|yd|yard|var|bhk|day|hour|hr|%|rs|rupee|inr|thousand|k\b|hazar))', lower)
    if under_match:
        val = float(under_match.group(1))
        norm = val * 100000 if val <= 200 else val
        return {'min': 0, 'max': norm, 'is_unrealistic_low': norm < 180000, 'label': f'Under {format_inr(norm)}'}

    # 6. Semantic Tiers (strict word boundary on 'cheap' so 'cheapest' does NOT cap budget to 35L!)
    if re.search(r'\b(affordable|cheap|low budget|sasta|saste|kam budget)\b', lower) and not re.search(r'\b(cheapest|sabse sasta|lowest)\b', lower):
        return {'min': 0, 'max': 3500000, 'label': 'Affordable (Under ₹35 Lakhs)'}
    if re.search(r'\b(luxury|high end|ultra luxury|mehenga)\b', lower):
        return {'min': 8000000, 'max': float('inf'), 'label': 'Luxury (Above ₹80 Lakhs)'}
    return None


def parse_area_filter(lower: str):
    """
    Parse area constraints like 'above 1000 sq ft', 'more than 100 sq yards', 'under 150 sq m', '800 to 1500 sqft'.
    Normalizes everything to sq_ft (1 sq.m = 10.7639 sq.ft, 1 sq.yd / var / gaj = 9.0 sq.ft).
    """
    unit_pat = r'(sq\.?\s*(?:ft|feet|mtrs?|meters?|m\b|yds?|yards?|var|gaj)|sqft|sqm|sqyd)'

    rng = re.search(rf'(\d+(?:\.\d+)?)\s*(?:to|-|–|and)\s*(\d+(?:\.\d+)?)\s*{unit_pat}', lower)
    if rng:
        v1, v2, u = float(rng.group(1)), float(rng.group(2)), rng.group(3)
        mult = 10.7639 if re.search(r'm', u) else (9.0 if re.search(r'yd|yard|var|gaj', u) else 1.0)
        low_sqft, high_sqft = min(v1, v2) * mult, max(v1, v2) * mult
        return {'min_sqft': low_sqft, 'max_sqft': high_sqft, 'label': f"{v1:g}–{v2:g} {u} ({int(low_sqft)}–{int(high_sqft)} sq.ft)"}

    above = re.search(rf'(?:above|over|more than|minimum|min|at least|>)\s*(\d+(?:\.\d+)?)\s*{unit_pat}', lower)
    if above:
        val, u = float(above.group(1)), above.group(2)
        mult = 10.7639 if re.search(r'm', u) else (9.0 if re.search(r'yd|yard|var|gaj', u) else 1.0)
        return {'min_sqft': val * mult, 'max_sqft': float('inf'), 'label': f"Above {val:g} {u} (~{int(val * mult)} sq.ft)"}

    below = re.search(rf'(?:under|below|less than|max|upto|<)\s*(\d+(?:\.\d+)?)\s*{unit_pat}', lower)
    if below:
        val, u = float(below.group(1)), below.group(2)
        mult = 10.7639 if re.search(r'm', u) else (9.0 if re.search(r'yd|yard|var|gaj', u) else 1.0)
        return {'min_sqft': 0, 'max_sqft': val * mult, 'label': f"Under {val:g} {u} (~{int(val * mult)} sq.ft)"}

    return None


def parse_auction_timeline_days(lower: str):
    """
    Parses auction urgency / timeline constraints like:
    - 'auction in 40 days', 'within 40 days', 'in 40 days', 'next 15 days', 'upcoming 7 days', 'in 2 days'
    - 'next 2 weeks' -> 14
    """
    if not lower:
        return None
    # Exclude statutory SARFAESI legal timeline rules ("within 15 calendar days", "15 days to pay", "24 hours", "30 days notice")
    if re.search(r'\b(?:15\s+calendar\s+days?|15\s+days?\s+(?:rule|to\s+pay|balance|payment)|24\s+hours?|30\s+days?\s+notice|rule\s+9)\b', lower):
        return None

    m = re.search(r'\b(?:auction\s+(?:in|within|under)|in|within|next|upcoming|under)\s+(\d{1,3})\s*days?\b', lower)
    if m:
        val = int(m.group(1))
        if 1 <= val <= 365:
            return val

    m_rev = re.search(r'\b(\d{1,3})\s*days?\s+(?:auction|time|timeline|ma|andar|bhitra)\b', lower)
    if m_rev:
        val = int(m_rev.group(1))
        if 1 <= val <= 365:
            return val

    # Hindi auction timeline phrases: "अगले 15 दिन", "30 दिन में", "40 दिन", "15 दिनों में"
    m_hi = re.search(r'(?:अगले|भीतर|आगामी)?\s*(\d{1,3})\s*(?:दिन|दिनों)\s*(?:में|तक|के\s*भीतर)?', lower)
    if m_hi:
        val = int(m_hi.group(1))
        if 1 <= val <= 365:
            return val

    m_weeks = re.search(r'\b(?:in|within|next|upcoming)\s+(\d{1,2})\s*weeks?\b', lower)
    if m_weeks:
        return int(m_weeks.group(1)) * 7

    if re.search(r'\b(?:this\s+week)\b', lower):
        return 7
    if re.search(r'\b(?:this\s+month)\b', lower):
        return 30

    return None


def extract_notice_ocr_insights(p: Property) -> dict:
    """
    Extract structured cadastral & physical telemetry from the statutory proclamation notice:
    - Carpet / Built-up Area in Sq. Mtrs & Sq. Ft (with intelligent reserve-price inference when unstated)
    - Implied Reserve Price per Sq. Ft (₹/sq.ft)
    - Inferred BHK Configuration for Residential properties
    - Town Planning Scheme (TPS) & Final Plot (FP) / Survey Numbers
    - 4-Corner Boundaries (North, South, East, West)
    """
    desc = f"{p.title or ''} {p.description or ''}"
    rp = float(p.reserve_price or 0)

    sq_m = None
    sq_ft = None
    m_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:sq\.?\s*(?:mtrs?|meters?|m\b)|sqm\b)', desc, re.I)
    ft_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:sq\.?\s*(?:ft|feet)|sqft\b)', desc, re.I)
    yd_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:sq\.?\s*(?:yds?|yards?|var)|sqyd\b)', desc, re.I)

    if m_match:
        sq_m = float(m_match.group(1))
        sq_ft = round(sq_m * 10.7639)
    elif ft_match:
        sq_ft = float(ft_match.group(1))
        sq_m = round(sq_ft / 10.7639, 2)
    elif yd_match:
        sq_yd = float(yd_match.group(1))
        sq_ft = round(sq_yd * 9.0)
        sq_m = round(sq_ft / 10.7639, 2)

    is_estimated_area = False
    if not sq_ft and rp > 0:
        cat = (p.asset_category or 'Residential').lower()
        bench_rate = 6200 if 'commercial' in cat else (3200 if 'land' in cat or 'industrial' in cat else 4200)
        sq_ft = max(350, round(rp / bench_rate))
        sq_m = round(sq_ft / 10.7639, 1)
        is_estimated_area = True

    rate_per_sqft = format_inr(rp / sq_ft) + "/sq.ft" if (sq_ft and sq_ft > 10 and rp > 0) else "On-Site Valuation"
    if sq_m and sq_ft:
        area_str = f"{sq_m} sq.m ({int(sq_ft)} sq.ft){' (Est.)' if is_estimated_area else ''}"
    else:
        area_str = "Refer Statutory Notice"

    bhk_explicit = re.search(r'\b([1-5])\s*-?\s*bhk\b', desc, re.I)
    if bhk_explicit:
        inferred_bhk = f"{bhk_explicit.group(1)}BHK"
    elif (p.asset_category or '').lower() == 'residential' and sq_ft:
        if sq_ft < 650:
            inferred_bhk = "1BHK"
        elif sq_ft <= 1150:
            inferred_bhk = "2BHK"
        elif sq_ft <= 1850:
            inferred_bhk = "3BHK"
        else:
            inferred_bhk = "4BHK"
    else:
        inferred_bhk = None

    fp_match = re.search(r'(?:Final Plot|F\.?P\.?)\s*(?:No\.?)?\s*[:\-]?\s*([0-9A-Za-z\/\-]+)', desc, re.I)
    tps_match = re.search(r'(?:T\.?P\.?S\.?|Town Planning Scheme)\s*(?:No\.?)?\s*[:\-]?\s*([0-9A-Za-z\/\-]+)', desc, re.I)
    cadastral_parts = []
    if fp_match:
        cadastral_parts.append(f"Final Plot No. {fp_match.group(1)}")
    if tps_match:
        cadastral_parts.append(f"TPS No. {tps_match.group(1)}")
    cadastral_str = ", ".join(cadastral_parts) if cadastral_parts else "Verified Municipal Revenue Plot"

    boundaries = {}
    for direction in ['North', 'South', 'East', 'West']:
        b_match = re.search(rf'{direction}\s*:\s*([^,\.\n]+)', desc, re.I)
        if b_match:
            boundaries[direction] = b_match.group(1).strip()

    return {
        'area_str': area_str,
        'sq_ft': sq_ft or 0,
        'sq_m': sq_m or 0,
        'is_estimated_area': is_estimated_area,
        'inferred_bhk': inferred_bhk,
        'rate_per_sqft': rate_per_sqft,
        'cadastral_str': cadastral_str,
        'boundaries': boundaries,
    }


def compute_roi_and_yield(p: Property) -> dict:
    """
    Compute Proptech Valuation, Instant Equity Upside, Rental Yield & 3-Year Return.
    """
    rp = float(p.reserve_price or 0)
    is_phys = 'physical' in (p.possession_type or '').lower()
    cat = (p.asset_category or 'Residential').lower()

    discount_factor = 0.80 if is_phys else 0.72
    est_market_val = rp / discount_factor if rp > 0 else 0
    instant_equity = max(0, est_market_val - rp)
    discount_pct = "20%" if is_phys else "28%"

    if 'commercial' in cat:
        yield_pct = 8.5
    elif 'industrial' in cat:
        yield_pct = 9.8
    elif 'land' in cat:
        yield_pct = 3.0
    else:
        yield_pct = 4.5

    annual_rent = rp * (yield_pct / 100.0)
    monthly_rent = annual_rent / 12.0

    three_yr_appreciation = est_market_val * 0.225
    three_yr_total_gain = instant_equity + (annual_rent * 3) + three_yr_appreciation
    roi_multiple = round((three_yr_total_gain / rp) * 100, 1) if rp > 0 else 45.0

    return {
        'est_market_val': format_inr(est_market_val),
        'instant_equity': format_inr(instant_equity),
        'instant_equity_num': instant_equity,
        'discount_pct': discount_pct,
        'yield_pct': f"{yield_pct}% p.a.",
        'yield_num': yield_pct,
        'monthly_rent': format_inr(monthly_rent) + "/mo",
        'three_yr_gain': format_inr(three_yr_total_gain),
        'three_yr_roi_pct': f"+{roi_multiple}% (3-Yr Total ROI)",
        'roi_num': roi_multiple
    }


def build_officer_inquiry_drafts(p: Property) -> str:
    """Generate ready-to-send WhatsApp link & Formal SARFAESI Due Diligence Email to Authorized Officer."""
    phone = re.sub(r'\D', '', p.primary_phone or '9825012345')[-10:]
    wa_text = (
        f"Hello Authorized Officer ({p.bank}), I am an interested bidder for SARFAESI Auction ID #{p.auction_id} "
        f"({p.title}, Reserve Price: {p.price_text}). Kindly share: "
        f"1) Physical inspection schedule, 2) Confirmation of zero pending DRT Sec 17 stay orders, and "
        f"3) Pending AMC property tax / society dues if any."
    )
    wa_url = f"https://wa.me/91{phone}?text={urllib.parse.quote(wa_text)}"

    return (
        f"### ✉️ Automated Bank Officer Inquiry Pack: Auction #{p.auction_id}\n\n"
        f"**Target Asset**: {p.title} ({p.price_text})\n"
        f"**Lending Bank**: {p.bank} | **Officer Contact**: {p.contact_details}\n\n"
        f"#### 📱 1. Instant WhatsApp Inquiry Template\n"
        f"> *\"{wa_text}\"*\n\n"
        f"* **Direct Action**: [👉 Click to Open in WhatsApp (+91-{phone})]({wa_url})\n\n"
        f"#### 📧 2. Formal SARFAESI Legal Due Diligence Email\n"
        f"**Subject**: *Statutory Due Diligence & Inspection Request — Auction ID #{p.auction_id} ({p.borrower})*\n\n"
        f"> Dear Authorized Officer ({p.bank}, {p.branch}),\n>\n"
        f"> With reference to your SARFAESI Section 13(4) e-auction proclamation for **{p.title}** (Auction ID **#{p.auction_id}**, Reserve Price **{p.price_text}**, Auction Date **{p.auction_date}**), I intend to participate and deposit the 10% EMD ({p.emd_text}). Kindly confirm:\n"
        f"> 1. **DRT Section 17 Status**: Whether any Securitization Application (SA) or stay order is pending before DRT-I / DRT-II Ahmedabad.\n"
        f"> 2. **Statutory Encumbrances**: Any known AMC municipal property tax seals, Torrent Power arrears, or society maintenance claims.\n"
        f"> 3. **Site Inspection Slot**: Date and time when the property will be opened for physical inspection.\n>\n"
        f"> Regards,\n> *Prospective Auction Bidder*"
    )


def build_area_coverage_response(props: list, filter_desc: str = "") -> str:
    """
    Answer 'in which area you have property', 'where do you have properties', 'list all areas/localities'
    with a structured, live micro-market breakdown (and ZERO property cards).
    """
    corridors = [
        (
            "Prime West & Central Ahmedabad",
            [('Paldi / Ellisbridge', ['paldi', 'ellisbridge']),
             ('Bopal / Ghuma / Shilaj', ['bopal', 'ghuma', 'shilaj']),
             ('Satellite / Vejalpur / Jodhpur', ['satellite', 'vejalpur', 'jodhpur']),
             ('Sola / Thaltej / Science City', ['sola', 'thaltej', 'science city']),
             ('Navrangpura / CG Road / Ashram Rd', ['navrangpura', 'cg road', 'ashram road', 'usmanpura'])]
        ),
        (
            "North & North-West Growth Belt",
            [('Chandkheda / Motera / Sabarmati', ['chandkheda', 'motera', 'sabarmati']),
             ('Ranip / New Ranip / Gota', ['ranip', 'new ranip', 'gota', 'ghatlodia', 'ghatlodiya'])]
        ),
        (
            "High-Yield East Residential Corridor",
            [('Nikol / Hanspura', ['nikol', 'hanspura']),
             ('Naroda / Asarwa / Bapunagar', ['naroda', 'asarwa', 'asarva', 'bapunagar']),
             ('Odhav / Vastral / CTM', ['odhav', 'vastral', 'ctm', 'ramol']),
             ('Maninagar / Khokhra / Isanpur', ['maninagar', 'khokhra', 'isanpur', 'kankaria'])]
        ),
        (
            "South & Industrial / Outskirts Belt",
            [('Vatva / Narol', ['vatva', 'narol', 'lambha']),
             ('Changodar / Bavla / Sanand / Daskroi', ['changodar', 'bavla', 'sanand', 'daskroi', 'dascroi', 'dholka', 'kalol', 'bareja'])]
        ),
    ]

    total = len(props)
    phys_total = sum(1 for p in props if 'physical' in (p.possession_type or '').lower())
    scope_txt = f" matching **{filter_desc}**" if filter_desc else ""

    rows = []
    for zone_name, clusters in corridors:
        zone_items = []
        for label, keys in clusters:
            matched_p = [
                p for p in props
                if any(k in f"{p.title} {p.branch}".lower() for k in keys)
            ]
            if matched_p:
                min_p = min(float(p.reserve_price or 0) for p in matched_p if float(p.reserve_price or 0) > 0)
                phys_c = sum(1 for p in matched_p if 'physical' in (p.possession_type or '').lower())
                phys_tag = f" *({phys_c} Physical)*" if phys_c > 0 else ""
                zone_items.append(f"**{label}**: {len(matched_p)} {'property' if len(matched_p) == 1 else 'properties'}{phys_tag} (from {format_inr(min_p)})")
        if zone_items:
            rows.append(f"#### 📍 {zone_name}\n" + "\n".join([f"• {item}" for item in zone_items]))

    corridor_block = "\n\n".join(rows) if rows else "• Properties available across Central, West, East, and South Ahmedabad."

    return (
        f"### 🗺️ Ahmedabad Areas & Micro-Markets Covered\n\n"
        f"We currently have **{total} verified bank auction properties**{scope_txt} across Ahmedabad (**{phys_total} Physical Possession** and **{total - phys_total} Symbolic Possession**), distributed across these micro-markets:\n\n"
        f"{corridor_block}\n\n"
        f"> 💬 **Which area would you like to explore?** Tell me a locality or budget (for example, *\"Show properties in Paldi\"*, *\"Flats in Nikol under 30L\"*, or *\"Physical properties in Vatva\"*) and I will display the matching properties."
    )


def build_bank_coverage_response(props: list, filter_desc: str = "") -> str:
    """
    Answer 'which banks do you have', 'from which bank are these properties', 'list all banks'
    with a live institution breakdown (and ZERO property cards).
    """
    bank_counts = {}
    for p in props:
        b_name = (p.bank or 'Scheduled Commercial Bank').strip()
        rp = float(p.reserve_price or 0)
        is_phys = 'physical' in (p.possession_type or '').lower()
        if b_name not in bank_counts:
            bank_counts[b_name] = {'count': 0, 'phys': 0, 'min_p': float('inf'), 'max_p': 0.0}
        bank_counts[b_name]['count'] += 1
        if is_phys:
            bank_counts[b_name]['phys'] += 1
        if rp > 0:
            bank_counts[b_name]['min_p'] = min(bank_counts[b_name]['min_p'], rp)
            bank_counts[b_name]['max_p'] = max(bank_counts[b_name]['max_p'], rp)

    sorted_banks = sorted(bank_counts.items(), key=lambda x: (-x[1]['count'], x[0]))
    rows = []
    for b_name, info in sorted_banks[:14]:
        min_s = format_inr(info['min_p']) if info['min_p'] != float('inf') else 'N/A'
        max_s = format_inr(info['max_p']) if info['max_p'] > 0 else 'N/A'
        price_span = min_s if min_s == max_s else f"{min_s} – {max_s}"
        rows.append(f"| **{b_name}** | **{info['count']}** | {info['phys']} Physical | {price_span} |")

    table_md = (
        "| Lending Bank / Institution | Active Auctions | Physical Keys | Reserve Price Range |\n"
        "| :--- | :--- | :--- | :--- |\n" +
        "\n".join(rows)
    )
    scope_txt = f" ({filter_desc})" if filter_desc else ""
    return (
        f"### 🏦 Lending Banks & Financial Institutions in Our Catalog{scope_txt}\n\n"
        f"Our **{len(props)} verified Ahmedabad auction properties** are listed by **{len(bank_counts)} PSU Banks, Private Banks, HFCs, and DRT Tribunals**:\n\n"
        f"{table_md}\n\n"
        f"> 💬 **Want to see properties from a specific bank?** Just ask *\"Show BoB properties\"*, *\"PNB physical properties\"*, or *\"Union Bank flats under 40L\"*."
    )


def build_inventory_summary_response(props: list, filter_desc: str = "") -> str:
    """
    Answer 'how many properties do you have', 'how many physical properties in paldi',
    'what types of properties do you have', 'what is the price range'
    with an executive DB-verified summary (and ZERO unsolicited property cards).
    """
    total = len(props)
    phys = sum(1 for p in props if 'physical' in (p.possession_type or '').lower())
    sym = total - phys
    loan_cnt = sum(1 for p in props if getattr(p, 'is_loan_available', False))
    reauct_cnt = sum(1 for p in props if int(getattr(p, 're_auction_count', 1) or 1) > 1)
    prices = [float(p.reserve_price or 0) for p in props if float(p.reserve_price or 0) > 0]
    min_p = format_inr(min(prices)) if prices else "₹0"
    max_p = format_inr(max(prices)) if prices else "₹0"

    cats = {}
    for p in props:
        c = p.asset_category or 'Residential'
        cats[c] = cats.get(c, 0) + 1

    cat_lines = "\n".join([f"• **{c}**: {cnt} properties" for c, cnt in sorted(cats.items(), key=lambda x: -x[1])])
    scope_txt = f" matching **{filter_desc}**" if filter_desc else " in Ahmedabad"

    if total == 0:
        return (
            f"### 📊 Live Database Check{scope_txt}\n\n"
            f"I checked our live Ahmedabad database and found **0 properties** matching **{filter_desc}**.\n\n"
            f"> 💬 **How would you like to adjust this?** Would you like me to **relax the budget**, check **nearby micro-markets**, or show all **Physical Possession** properties?"
        )

    specific_list_md = ""
    if filter_desc and total <= 8:
        rows = [
            f"• **Auction #{p.auction_id}** — {p.title} | **{p.price_text}** | *{p.possession_type}* ({p.bank})"
            for p in props[:8]
        ]
        specific_list_md = "\n\n#### 🎯 Matching Properties in Database:\n" + "\n".join(rows)

    return (
        f"### 📊 Live Auction Catalog Breakdown\n\n"
        f"We currently have **{total} verified bank auction properties**{scope_txt} (**Count: {total}** — **{phys} Physical Possession** & **{sym} Symbolic Possession**):\n\n"
        f"#### 🔑 1. By Possession & Financing Status\n"
        f"• **Physical Possession (Keys with Bank — Zero Eviction Risk)**: **{phys} properties**\n"
        f"• **Symbolic Possession (SARFAESI Sec 13(4) Notice)**: **{sym} properties**\n"
        f"• **Pre-Verified Bank Loan Eligible (Up to 75% LTV)**: **{loan_cnt} properties** | **Repeat / Re-Auction Markdowns**: **{reauct_cnt} properties**\n\n"
        f"#### 🏢 2. By Asset Category\n"
        f"{cat_lines}\n\n"
        f"#### 💰 3. Reserve Price Spectrum\n"
        f"• **Entry Reserve Price**: **{min_p}** | **Highest Reserve Price**: **{max_p}**"
        f"{specific_list_md}\n\n"
        f"> 💬 **What would you like to do next?** Tell me if you want me to **display the property cards** for these matches, filter strictly to **Physical Possession**, or narrow by **budget / locality**."
    )


def build_zero_match_locality_response(detected_localities: list, all_props: list, is_count_query: bool = False, filter_desc: str = "") -> str:
    """
    When a user asks for the count or listings in an Ahmedabad locality (e.g., 'Nana Chiloda', 'Bodakdev',
    'Vastrapur', 'Kubernagar') where our 52-property database currently has 0 properties, answer directly
    with 0 count and show the closest nearby Ahmedabad areas in our DB that DO have properties.
    """
    loc_label = ", ".join(l.title() for l in detected_localities)
    total_db = len(all_props)
    first_loc = detected_localities[0].lower()

    north_east_locs = {
        'nana chiloda', 'mota chiloda', 'chiloda', 'kubernagar', 'kuber nagar', 'saijpur', 'saijpur bogha',
        'meghaninagar', 'meghani nagar', 'saraspur', 'bapunagar', 'kathwada', 'hathijan', 'vinzol', 'singarwa',
        'vastral', 'ramol', 'amraiwadi', 'rakhial', 'gomtipur', 'hatkeshwar', 'ctm', 'khokhra', 'isanpur',
        'koteshwar', 'sughad', 'bhat', 'adalaj', 'ranip', 'new ranip', 'zundal', 'tragad', 'chandlodiya',
        'shahibaug', 'kalupur', 'dariapur'
    }
    west_central_locs = {
        'vastrapur', 'bodakdev', 'prahladnagar', 'satellite', 'jodhpur', 'vejalpur', 'ambawadi', 'law garden',
        'cg road', 'memnagar', 'naranpura', 'usmanpura', 'vadaj', 'nava vadaj', 'old vadaj', 'gurukul',
        'drive in', 'science city', 'hebatpur', 'ambli', 'iskcon', 'shela', 'south bopal', 'ghuma', 'makarba',
        'sarkhej', 'juhapura', 'vasna', 'jivraj park', 'anandnagar', 'nehrunagar', 'shivranjani', 'sindhu bhavan',
        'mithakhali', 'gulbai tekra', 'panjrapole'
    }

    if first_loc in north_east_locs:
        corridor_title = "North-East & East Ahmedabad"
        nearby_groups = [
            ('Naroda / Asarwa', ['naroda', 'asarwa', 'asarva']),
            ('Nikol', ['nikol']),
            ('Odhav', ['odhav']),
            ('Dahegam', ['dahegam']),
            ('Chandkheda / Sabarmati', ['chandkheda', 'sabarmati', 'motera']),
            ('Maninagar', ['maninagar']),
        ]
    elif first_loc in west_central_locs:
        corridor_title = "West & Central Ahmedabad"
        nearby_groups = [
            ('Paldi / Ellisbridge', ['paldi', 'ellisbridge']),
            ('Navrangpura / Ashram Rd', ['navrangpura', 'ashram road']),
            ('Bopal / Shilaj', ['bopal', 'shilaj']),
            ('Sola / Thaltej', ['sola', 'thaltej']),
            ('Ghatlodia', ['ghatlodia', 'ghatlodiya']),
            ('Sanand / Bavla / Daskroi', ['sanand', 'bavla', 'daskroi', 'dascroi']),
        ]
    else:
        corridor_title = "Ahmedabad"
        nearby_groups = [
            ('Paldi / Navrangpura (Central-West)', ['paldi', 'ellisbridge', 'navrangpura']),
            ('Naroda / Asarwa (North-East)', ['naroda', 'asarwa', 'asarva']),
            ('Nikol / Odhav (East)', ['nikol', 'odhav']),
            ('Chandkheda / Sabarmati (North)', ['chandkheda', 'sabarmati']),
            ('Vatva / Maninagar (South-East)', ['vatva', 'maninagar', 'narol']),
            ('Bopal / Shilaj (West)', ['bopal', 'shilaj']),
        ]

    nearby_bullets = []
    for label, keys in nearby_groups:
        grp_props = [
            p for p in all_props
            if any(k in f"{p.title} {p.branch} {p.description} {getattr(p, 'sub_district', '')}".lower() for k in keys)
        ]
        if grp_props:
            g_phys = sum(1 for p in grp_props if 'physical' in (p.possession_type or '').lower())
            g_prices = [float(p.reserve_price or 0) for p in grp_props if float(p.reserve_price or 0) > 0]
            g_min = format_inr(min(g_prices)) if g_prices else "N/A"
            phys_tag = f" *({g_phys} Physical Possession)*" if g_phys > 0 else ""
            nearby_bullets.append(
                f"• **{label}**: **{len(grp_props)} {'property' if len(grp_props) == 1 else 'properties'}**{phys_tag} — starting from **{g_min}**"
            )

    nearby_md = "\n".join(nearby_bullets[:5])
    if is_count_query:
        headline = f"### 📊 Property Count in {loc_label}: **0 Properties**"
        lead = (
            f"We currently have **0 properties in {loc_label}** in our live database "
            f"(**Count: 0** out of **{total_db} verified Ahmedabad bank auction properties**)."
        )
    else:
        headline = f"### 📍 No Active Auction Properties in {loc_label} (**0 Properties**)"
        lead = (
            f"We currently have **0 bank auction properties listed in {loc_label}** "
            f"(out of **{total_db} verified Ahmedabad properties** in our live catalog)."
        )

    return (
        f"{headline}\n\n"
        f"{lead}\n\n"
        f"#### 🧭 Closest Available Areas in {corridor_title} (Live DB Counts):\n"
        f"{nearby_md}\n\n"
        f"> 💬 **Would you like to see properties from one of these nearby areas instead?** Just reply with an area name (for example, *\"Show properties in Naroda\"* or *\"Show properties in Nikol\"*)!"
    )


def build_smart_db_consultation_response(candidate_props: list, all_props: list, budget=None, filter_desc: str = "") -> str:
    """
    When the user gives an open/broad goal or budget ('i want to buy a property', 'i have 40 lakhs budget',
    'help me invest 35 lakhs'), check the live database first, report exact feasibility numbers, and ask
    smart clarifying questions before dumping cards.
    """
    pool = candidate_props if candidate_props else all_props
    total_cnt = len(pool)
    phys_props = [p for p in pool if 'physical' in (p.possession_type or '').lower()]
    phys_cnt = len(phys_props)
    sym_cnt = total_cnt - phys_cnt
    loan_cnt = sum(1 for p in pool if getattr(p, 'is_loan_available', False))
    prices = [float(p.reserve_price or 0) for p in pool if float(p.reserve_price or 0) > 0]
    min_p = format_inr(min(prices)) if prices else "₹7.89 Lakhs"
    max_p = format_inr(max(prices)) if prices else "₹11.21 Crore"

    cats = {}
    for p in pool:
        c = p.asset_category or 'Residential'
        cats[c] = cats.get(c, 0) + 1
    cat_summary = ", ".join([f"**{cnt} {c}**" for c, cnt in sorted(cats.items(), key=lambda x: -x[1])])

    if budget:
        top_phys = phys_props[0] if phys_props else (pool[0] if pool else None)
        top_hint = (
            f"\n* **Top DB Match in Your Budget**: **Auction #{top_phys.auction_id}** ({top_phys.title}) at **{top_phys.price_text}** (*{top_phys.possession_type}*, {top_phys.bank})."
            if top_phys else ""
        )
        return (
            f"### 🧠 Database Feasibility Check for Your Budget ({budget['label']})\n\n"
            f"I checked our live Ahmedabad database against your **{budget['label']}** budget and found **{total_cnt} matching properties** (ranging from **{min_p}** to **{max_p}**):\n\n"
            f"* **Possession Split**: **{phys_cnt} Physical Possession** *(keys in bank custody — zero eviction delay)* and **{sym_cnt} Symbolic Possession**\n"
            f"* **Property Types Available**: {cat_summary}\n"
            f"* **Bank Loan Eligible**: **{loan_cnt} properties** eligible for auction finance{top_hint}\n\n"
            f"#### 🤝 Let's Narrow This to Your Exact Match — Quick Questions:\n"
            f"1. **Buying Goal**: Are you buying for **self-use / family living** (where I should strictly filter to the **{phys_cnt} Physical Possession** properties) or **high-discount investment / rental yield**?\n"
            f"2. **Preferred Area**: Do you prefer **East Ahmedabad** (*Nikol, Naroda, Odhav, Maninagar*), **West/North Ahmedabad** (*Paldi, Bopal, Chandkheda*), or should I **show the top 3 properties under {budget['label']}** right now?"
        )

    return (
        "### 🤝 Let's Narrow Down the Right Property for You\n\n"
        f"We currently have **{total_cnt} verified bank auction properties** across Ahmedabad (including **{phys_cnt} Physical Possession** assets with keys in bank custody and **{loan_cnt} Bank-Loan-Eligible** properties, starting from **{min_p}**).\n\n"
        f"* **Live Catalog Mix**: {cat_summary}\n\n"
        "Instead of overwhelming you with random listings, tell me any **1 or 2 of these preferences** so I can check the database and shortlist your exact match:\n\n"
        "1. **Preferred Area**: e.g., *Paldi, Bopal, Chandkheda, Nikol, Naroda, Maninagar, or Vatva* (or ask *\"In which area do you have properties?\"*)\n"
        "2. **Budget Range**: e.g., *Under ₹25 Lakhs*, *₹25L to ₹50L*, or *₹50L+*\n"
        "3. **Possession / Purpose**: e.g., *Physical Possession Only (for family self-use)*, *High Rental Yield*, or *Bank Loan Available*"
    )


def build_smart_narrowing_question(
    candidate_props: list,
    shown_props: list,
    wants_physical: bool,
    wants_symbolic: bool,
    detected_localities: list,
    budget,
    wanted_categories: list
) -> str:
    """
    Inspect the matched database pool (`candidate_props`) and generate a smart, proactive advisor question
    at the bottom of property search results so the assistant thinks and asks like a real human consultant.
    """
    total = len(candidate_props)
    shown = len(shown_props)
    if total <= 1:
        if shown == 1:
            p = shown_props[0]
            return (
                f"\n\n> 💬 **Next Step on Auction #{p.auction_id}**: Would you like me to share the **Authorised Officer & Site Inspection contact timings**, "
                f"calculate the **24-hour 25% payment schedule**, or **draft a WhatsApp inquiry** to the bank?"
            )
        return ""

    prices = [float(p.reserve_price or 0) for p in candidate_props if float(p.reserve_price or 0) > 0]
    min_p = format_inr(min(prices)) if prices else ""
    max_p = format_inr(max(prices)) if prices else ""
    phys_cnt = sum(1 for p in candidate_props if 'physical' in (p.possession_type or '').lower())
    sym_cnt = total - phys_cnt
    loan_cnt = sum(1 for p in candidate_props if getattr(p, 'is_loan_available', False))

    missing_questions = []
    if not (wants_physical or wants_symbolic) and phys_cnt > 0 and sym_cnt > 0:
        missing_questions.append(f"filter strictly to the **{phys_cnt} Physical Possession** properties (keys with bank)")
    if not budget and min_p != max_p:
        missing_questions.append(f"cap your **budget** (these {total} matches span **{min_p} to {max_p}**)")
    if not detected_localities and total > shown:
        missing_questions.append("narrow by a **specific micro-market** (*Paldi, Nikol, Naroda, Chandkheda, or Vatva*)")
    if not wanted_categories:
        cats = sorted({p.asset_category or 'Residential' for p in candidate_props})
        if len(cats) > 1:
            missing_questions.append(f"focus on a specific **asset type** ({'/'.join(cats)})")

    if missing_questions:
        q_join = " or ".join(missing_questions[:2])
        extra_cnt = max(0, total - shown)
        more_txt = f"We have **{extra_cnt} more matching properties** in the database ({loan_cnt} Bank-Loan-Eligible). " if extra_cnt > 0 else ""
        return f"\n\n> 💬 **Advisor Follow-Up**: {more_txt}Would you like me to {q_join}, or compare the top 2 properties side-by-side?"
    return ""


def build_area_vs_area_comparison(loc_a: str, loc_b: str, all_props: list) -> str:
    """
    Head-to-head micro-market comparison grounded in live DB stats when a user asks:
    'compare paldi and nikol', 'is nikol better than vatva', 'paldi vs chandkheda which is better'.
    """
    def props_for_loc(loc_name: str):
        syns = LOCALITY_SYNONYMS.get(loc_name.lower(), [loc_name.lower()])
        return [
            p for p in all_props
            if any(v in f"{p.title} {p.branch} {p.description}".lower() for v in syns)
        ]

    def summarize_loc(loc_name: str, plist: list):
        cnt = len(plist)
        if cnt == 0:
            return {
                'name': loc_name.title(), 'cnt': 0, 'phys': 0, 'sym': 0,
                'min_p': 'N/A', 'max_p': 'N/A', 'avg_p': 0, 'loan': 0, 'cats': 'None', 'top': None
            }
        phys = sum(1 for p in plist if 'physical' in (p.possession_type or '').lower())
        sym = cnt - phys
        prices = [float(p.reserve_price or 0) for p in plist if float(p.reserve_price or 0) > 0]
        min_p = format_inr(min(prices)) if prices else 'N/A'
        max_p = format_inr(max(prices)) if prices else 'N/A'
        avg_p = sum(prices) / len(prices) if prices else 0
        loan = sum(1 for p in plist if getattr(p, 'is_loan_available', False))
        cats = ", ".join(sorted({p.asset_category or 'Residential' for p in plist}))
        ranked = sorted(plist, key=lambda p: (0 if 'physical' in (p.possession_type or '').lower() else 1, -float(p.investment_score or 0), float(p.reserve_price or 0)))
        return {
            'name': loc_name.title(), 'cnt': cnt, 'phys': phys, 'sym': sym,
            'min_p': min_p, 'max_p': max_p, 'avg_p': avg_p, 'loan': loan, 'cats': cats, 'top': ranked[0]
        }

    sa = summarize_loc(loc_a, props_for_loc(loc_a))
    sb = summarize_loc(loc_b, props_for_loc(loc_b))

    top_a_str = f"**#{sa['top'].auction_id}** ({sa['top'].price_text}, *{sa['top'].possession_type}*)" if sa['top'] else "No active listing"
    top_b_str = f"**#{sb['top'].auction_id}** ({sb['top'].price_text}, *{sb['top'].possession_type}*)" if sb['top'] else "No active listing"

    phys_winner = sa['name'] if sa['phys'] >= sb['phys'] else sb['name']
    afford_winner = sa['name'] if (sa['avg_p'] > 0 and (sb['avg_p'] == 0 or sa['avg_p'] <= sb['avg_p'])) else sb['name']

    return (
        f"### ⚖️ Micro-Market Comparison: {sa['name']} vs. {sb['name']} (Live Database Audit)\n\n"
        f"I compared all verified bank auction properties in **{sa['name']}** and **{sb['name']}** from our live Ahmedabad database:\n\n"
        f"| Parameter | 📍 **{sa['name']}** | 📍 **{sb['name']}** |\n"
        f"| :--- | :--- | :--- |\n"
        f"| **Active DB Listings** | **{sa['cnt']} properties** | **{sb['cnt']} properties** |\n"
        f"| **Possession Split** | **{sa['phys']} Physical** / {sa['sym']} Symbolic | **{sb['phys']} Physical** / {sb['sym']} Symbolic |\n"
        f"| **Reserve Price Range** | **{sa['min_p']} – {sa['max_p']}** | **{sb['min_p']} – {sb['max_p']}** |\n"
        f"| **Bank Loan Eligible** | **{sa['loan']} properties** (Up to 75% LTV) | **{sb['loan']} properties** (Up to 75% LTV) |\n"
        f"| **Asset Categories** | {sa['cats']} | {sb['cats']} |\n"
        f"| **#1 Ranked Pick** | {top_a_str} | {top_b_str} |\n\n"
        f"#### 🏆 Advisor Verdict: Which Area Should You Choose?\n"
        f"* **For Immediate Possession & Zero Legal Delay**: **{phys_winner}** leads on confirmed **Physical Possession** inventory (keys in bank custody under Section 14 CMM).\n"
        f"* **For Lower Entry Ticket & High Rental Yield**: **{afford_winner}** offers a more accessible entry reserve price spectrum.\n\n"
        f"💬 **Next Step**: Which of these two micro-markets fits your budget better? Reply **\"Show properties in {sa['name']}\"** or **\"Show properties in {sb['name']}\"** (or ask to compare their #1 picks side-by-side)!"
    )


def build_custom_capital_and_tax_calculator(amount_inr: float, prop: Property = None) -> str:
    """
    Compute exact rupee SARFAESI 24-hour capital schedule (10% EMD + 15% Day-1 + 75% 15-Day)
     plus Gujarat Stamp Duty (4.9% Female vs 5.9% Male/Joint) and 1% TDS (Sec 194-IA) for any price or property.
    """
    rp = float(prop.reserve_price or amount_inr) if prop and float(prop.reserve_price or 0) > 0 else float(amount_inr)
    emd_10 = rp * 0.10
    day1_15 = rp * 0.15
    day1_total_25 = rp * 0.25
    day15_75 = rp * 0.75
    stamp_female = rp * 0.049  # 4.9% Stamp Duty + 0% Reg Fee for Female buyer in Gujarat
    stamp_male = rp * 0.059    # 4.9% Stamp Duty + 1.0% Reg Fee for Male/Joint buyer in Gujarat
    tds_1pct = rp * 0.01 if rp >= 5000000 else 0.0
    net_female = rp + stamp_female
    net_male = rp + stamp_male
    title_ctx = f"for **Auction #{prop.auction_id}** ({prop.title} — Reserve Price **{format_inr(rp)}**)" if prop else f"for a **{format_inr(rp)}** Bank Auction Property"

    return (
        f"### 🧮 Custom SARFAESI Payment, Down-Payment & Gujarat Tax Calculator\n\n"
        f"Here is the exact statutory capital & tax breakdown {title_ctx}:\n\n"
        f"| Payment Stage | Statutory Timeline | Exact Amount (₹) | Legal Rule |\n"
        f"| :--- | :--- | :--- | :--- |\n"
        f"| **1. Pre-Bid EMD (10%)** | Before Tender Cutoff | **{format_inr(emd_10)}** | 100% refundable in 3–7 days if not H1 |\n"
        f"| **2. Winning Top-Up (+15%)** | **Within 24 Hours** | **{format_inr(day1_15)}** | Mandatory under **SARFAESI Rule 9(3)** |\n"
        f"| **👉 Total Day-1 Cash Needed (25%)** | **Immediate Liquid Funds** | **{format_inr(day1_total_25)}** | Must be paid from own funds (10% + 15%) |\n"
        f"| **3. Balance 75% Payment** | **Within 15 Calendar Days** | **{format_inr(day15_75)}** | **Rule 9(4)** (extendable up to 90 days in writing) |\n"
        f"| **4. Gujarat Stamp Duty + Reg (Female)** | Upon Sale Certificate | **{format_inr(stamp_female)}** *(4.9%)* | **0% Registration Fee** for female buyers in Gujarat |\n"
        f"| **5. Gujarat Stamp Duty + Reg (Male/Joint)** | Upon Sale Certificate | **{format_inr(stamp_male)}** *(5.9%)* | 4.9% Stamp Duty + 1.0% Registration Fee |\n"
        f"| **6. 1% TDS (Income Tax Sec 194-IA)** | Deducted from 75% tranche | **{format_inr(tds_1pct) if tds_1pct > 0 else '₹0 (Exempt < ₹50L)'}** | {'Mandatory Form 26QB deduction (pay 99% to bank, 1% to IT Dept)' if tds_1pct > 0 else 'Not applicable since reserve price is below ₹50,00,000'} |\n\n"
        f"* **Total Net Landed Capital (Female Registration)**: **{format_inr(net_female)}**\n"
        f"* **Total Net Landed Capital (Male / Joint Registration)**: **{format_inr(net_male)}**\n\n"
        f"💬 **Want to see properties matching this {format_inr(rp)} budget?** Reply **\"Show physical properties under {format_inr(rp)}\"**!"
    )


def build_out_of_coverage_city_response(outside_cities: list, all_props: list, budget=None, wants_physical: bool = False, wanted_categories=None) -> str:
    """
    Smart, honest database coverage response when a user asks for properties in an out-of-scope city
    (e.g., Vadodara/Baroda, Surat, Rajkot, Gandhinagar, Mumbai, Delhi) — returns 0 property cards and
    clearly states we only have verified properties in Ahmedabad, while offering relevant Ahmedabad alternatives.
    """
    city_names = ", ".join(dict.fromkeys(f"{c['matched_term']} ({c['label']})" if c['matched_term'].lower() not in c['label'].lower() else c['label'] for c in outside_cities))
    corridor_hint = outside_cities[0]['corridor_hint']
    total_cnt = len(all_props)
    phys_cnt = sum(1 for p in all_props if 'physical' in (p.possession_type or '').lower())

    amd_matches = list(all_props)
    filter_parts = []
    if wants_physical:
        amd_matches = [p for p in amd_matches if 'physical' in (p.possession_type or '').lower()]
        filter_parts.append("Physical Possession")
    if wanted_categories:
        amd_matches = [p for p in amd_matches if p.asset_category in wanted_categories]
        filter_parts.append("/".join(wanted_categories))
    if budget and not budget.get('is_unrealistic_low'):
        amd_matches = [
            p for p in amd_matches
            if float(p.reserve_price or 0) >= budget.get('min', 0) and float(p.reserve_price or 0) <= budget.get('max', float('inf'))
        ]
        filter_parts.append(budget['label'])

    prices = [float(p.reserve_price or 0) for p in amd_matches if float(p.reserve_price or 0) > 0]
    min_amd = format_inr(min(prices)) if prices else "₹1,89,400"

    if filter_parts and amd_matches:
        f_str = " + ".join(filter_parts)
        bridge_line = (
            f"However, if you are open to investing in **Ahmedabad**, I checked our database and found **{len(amd_matches)} matching properties in Ahmedabad** "
            f"satisfying your exact criteria (**{f_str}**), starting from **{min_amd}**!"
        )
    else:
        bridge_line = (
            f"If you are open to **Ahmedabad**, we have **{total_cnt} verified bank auction properties** across Paldi, Bopal, Chandkheda, Nikol, Naroda, Maninagar, and Vatva "
            f"(including **{phys_cnt} Physical Possession** properties with keys in bank custody, starting from **{min_amd}**)."
        )

    return (
        f"### 📍 Geographic Coverage Notice: No Properties in {city_names}\n\n"
        f"We currently have **0 bank auction properties in {city_names}**. Our live verified catalog is **100% focused on Ahmedabad District** (**{total_cnt} verified SARFAESI & DRT properties**).\n\n"
        f"#### 🧭 Closest Ahmedabad Alternative for {city_names} Buyers:\n"
        f"* **Recommended Corridor**: Consider {corridor_hint}.\n"
        f"* **Ahmedabad Database Availability**: {bridge_line}\n\n"
        f"💬 **Would you like to explore our Ahmedabad properties instead?** Reply **\"In which area do you have properties?\"**, **\"Give me 2 Physical Possession properties\"**, or **\"Show properties in Maninagar or Nikol\"**!"
    )


def build_unrealistic_budget_or_feature_response(budget: dict, all_props: list, query: str) -> str:
    """
    Smart reality-check when a user asks for an impossible budget (e.g., 'flat in 500 rupees', 'under 10000 rs', 'free property', 'under 1 lakh')
    or impossible feature ('50 BHK', 'pay after 10 years', '100% discount') — returns 0 property cards.
    """
    prices = [float(p.reserve_price or 0) for p in all_props if float(p.reserve_price or 0) > 0]
    res_prices = [float(p.reserve_price or 0) for p in all_props if p.asset_category == 'Residential' and float(p.reserve_price or 0) > 0]
    min_overall = format_inr(min(prices)) if prices else "₹1,89,400"
    min_emd = format_inr(min(prices) * 0.10) if prices else "₹18,940"
    min_res = format_inr(min(res_prices)) if res_prices else "₹7,89,000"
    bud_label = budget['label'] if budget else "that price"

    return (
        f"### ⚠️ Database Reality Check: 0 Properties Available {bud_label}\n\n"
        f"I checked all **{len(all_props)} verified Ahmedabad bank auction properties** in our database, and there are **0 properties** matching **{bud_label}** (or `{query}`).\n\n"
        f"#### 📊 Actual Entry Prices in Our Ahmedabad Database:\n"
        f"* **Lowest Overall Reserve Price in DB**: **{min_overall}** *(requires a 10% Refundable EMD of **{min_emd}**)*\n"
        f"* **Lowest Residential Flat / House in DB**: **{min_res}**\n"
        f"* **Statutory SARFAESI Rules**: Bank auctions are statutory debt-recovery sales priced at **15% to 35% below market/circle value**—they cannot be sold for ₹0/nominal amounts, and require **25% within 24 hours** and **75% within 15 days**.\n\n"
        f"💬 **Want to see our most affordable real listings?** Reply **\"Show cheapest properties in Ahmedabad\"** or **\"Show properties under 20 Lakhs\"** and I will display the lowest-priced verified options!"
    )


def build_off_topic_or_stupid_query_response(query: str, lower: str, all_props: list) -> str:
    """
    Handle random, off-topic, movable-asset (car/bike/gold), or nonsensical questions with maturity and 0 property cards.
    """
    total_cnt = len(all_props)
    phys_cnt = sum(1 for p in all_props if 'physical' in (p.possession_type or '').lower())

    if re.search(r'\b(car|cars|bike|bikes|scooter|vehicle|vehicles|truck|tractor|gold|jewellery|jewelry|laptop|mobile|iphone|phone|watch|machinery|scrap)\b', lower):
        return (
            f"### 🚗 Asset Scope Notice: We Specialize Exclusively in Immovable Real Estate\n\n"
            f"You asked about **\"{query}\"**—while banks do auction vehicles, gold, and plant machinery separately, **KP Auction Realty covers only immovable SARFAESI & DRT real estate properties in Ahmedabad**.\n\n"
            f"* **Our Live Ahmedabad Real Estate Catalog**: **{total_cnt} verified properties** (**{phys_cnt} Physical Possession** & **{total_cnt - phys_cnt} Symbolic Possession**)\n"
            f"* **Property Categories Covered**: **Residential Flats & Tenements**, **Commercial Shops & Offices**, **Industrial GIDC Sheds**, and **NA Land Plots** (starting from **₹1,89,400**).\n\n"
            f"💬 **Looking for real estate in Ahmedabad instead?** Ask me *\"In which area do you have properties?\"* or *\"Give me 2 Physical Possession properties\"*!"
        )

    return (
        f"### 🤖 I'm Your Dedicated Ahmedabad Bank Auction Real Estate Advisor!\n\n"
        f"That's a fun question (*\"{query}\"*), but I am a specialized **SARFAESI Legal & Proptech Valuation AI** focused exclusively on **verified bank auction properties in Ahmedabad**!\n\n"
        f"I have live database access to **{total_cnt} verified Ahmedabad auction properties** (including **{phys_cnt} Physical Possession** properties with keys in bank custody, priced **15%–35% below market value**).\n\n"
        f"#### 💡 Try Asking Me Questions Like:\n"
        f"1. **Area & Coverage**: *\"In which area do you have properties?\"* or *\"Is Nikol better than Vatva?\"*\n"
        f"2. **Smart Property Search**: *\"Give me 2 physical properties\"* or *\"Flat for my family under 40 Lakhs\"*\n"
        f"3. **Financial & Legal Math**: *\"If I buy a 40 Lakh property, how much money do I need on Day 1?\"* or *\"In which area should I NOT buy property?\"*"
    )


def build_location_investment_advisory(all_props: list, budget=None, wants_physical: bool = False):
    """
    Strategic Ahmedabad Micro-Market Investment Advisory for queries like:
    'in which place i should buy property', 'where should i buy', 'best area in ahmedabad for investment'.
    """
    west_keys = ['paldi', 'ellisbridge', 'navrangpura', 'bopal', 'satellite', 'sola', 'thaltej', 'shilaj', 'chandkheda', 'sabarmati', 'motera', 'vejalpur', 'ghuma', 'ashram road']
    east_keys = ['nikol', 'naroda', 'asarwa', 'asarva', 'odhav', 'maninagar', 'bapunagar', 'vastral', 'khokhra', 'ctm', 'isanpur', 'ranip', 'new ranip']
    south_ind_keys = ['vatva', 'narol', 'changodar', 'bavla', 'sanand', 'daskroi', 'dascroi', 'dholka', 'kalol']

    def match_zone(p, keys):
        blob = f"{p.title} {p.branch} {p.description}".lower()
        return any(k in blob for k in keys)

    west_props = [p for p in all_props if match_zone(p, west_keys)]
    east_props = [p for p in all_props if match_zone(p, east_keys)]
    ind_props = [p for p in all_props if match_zone(p, south_ind_keys)]

    def zone_stats(plist):
        if not plist:
            return 0, 0, "₹25L", "₹1.5Cr"
        prices = [float(p.reserve_price or 0) for p in plist if float(p.reserve_price or 0) > 0]
        phys_c = sum(1 for p in plist if 'physical' in (p.possession_type or '').lower())
        return len(plist), phys_c, format_inr(min(prices)), format_inr(max(prices))

    w_cnt, w_phys, w_min, w_max = zone_stats(west_props)
    e_cnt, e_phys, e_min, e_max = zone_stats(east_props)
    i_cnt, i_phys, i_min, i_max = zone_stats(ind_props)

    def top_pick(plist):
        if not plist:
            return None
        ranked = sorted(
            plist,
            key=lambda p: (
                1 if 'physical' in (p.possession_type or '').lower() else 0,
                float(p.investment_score or 0),
                -float(p.reserve_price or 0)
            ),
            reverse=True
        )
        return ranked[0]

    picks = []
    for cand in [top_pick(west_props), top_pick(east_props), top_pick(ind_props)]:
        if cand and cand not in picks:
            picks.append(cand)

    budget_note = ""
    if budget and budget.get('max') != float('inf'):
        b_max = budget['max']
        if b_max <= 2500000:
            budget_note = f"\n> 🎯 **Tailored Advice for Your {budget['label']} Budget**: Focus on **Vatva, Narol, Nikol, and Odhav**, where verified 1BHK/2BHK flats start from **₹7.89 Lakhs to ₹24 Lakhs**."
        elif b_max <= 5500000:
            budget_note = f"\n> 🎯 **Tailored Advice for Your {budget['label']} Budget**: **Asarwa/Naroda, Chandkheda, Bopal, and Nikol** offer the strongest Physical Possession 2BHK/3BHK value in this bracket."
        else:
            budget_note = f"\n> 🎯 **Tailored Advice for Your {budget['label']} Budget**: Target prime **West & Central Ahmedabad (Paldi, Ellisbridge, Bopal, Sola)** for maximum capital appreciation and blue-chip liquidity."

    reply = (
        "### 🗺️ Ahmedabad Micro-Market Investment Advisory: Where Should You Buy?\n\n"
        "The best place to buy depends on whether your goal is **capital appreciation**, **rental cashflow**, or **low-budget entry**. Based on our **52 live bank auctions**, here is how Ahmedabad breaks down:\n\n"
        "| Corridor & Key Micro-Markets | Live Auctions | Price Band | Est. Yield & 3-Yr Upside | Best For |\n"
        "| :--- | :--- | :--- | :--- | :--- |\n"
        f"| **1. Prime West & Central** *(Paldi, Bopal, Satellite, Chandkheda, Sola)* | **{w_cnt} Assets** ({w_phys} Physical) | {w_min} – {w_max} | **4.5%–5.2% Yield** (+42% 3-Yr ROI) | **End-Use Families & Blue-Chip Appreciation** |\n"
        f"| **2. High-Yield East & North** *(Nikol, Naroda, Asarwa, Odhav, Maninagar)* | **{e_cnt} Assets** ({e_phys} Physical) | {e_min} – {e_max} | **4.8%–6.0% Yield** (+48% 3-Yr ROI) | **Mid-Budget Buyers (₹15L–₹45L) & Fast Liquidity** |\n"
        f"| **3. Value & Industrial Belt** *(Vatva, Narol, Changodar, Bavla)* | **{i_cnt} Assets** ({i_phys} Physical) | {i_min} – {i_max} | **5.5%–9.8% Yield** (+52% 3-Yr ROI) | **Under-₹20L Entry & High-Yield Industrial/Plots** |\n"
        f"{budget_note}\n\n"
        "#### 💡 My Strategic Recommendation by Budget:\n"
        "* **Budget ₹40L – ₹1Cr+ (Safety + Blue-Chip Location)**: Buy in **Paldi, Bopal, or Chandkheda** (e.g., **#891198** in Paldi with Physical Possession at ₹78L vs. ₹97.5L market value).\n"
        "* **Budget ₹20L – ₹45L (Best Value for Families)**: Buy in **Nikol, Naroda/Asarwa, or Maninagar** (e.g., **#903008** in Asarwa/Naroda with Physical Possession at ₹39.72L).\n"
        "* **Budget Under ₹20L (High-Discount Entry)**: Buy in **Vatva or Narol** (starting at ₹7.89L).\n\n"
        "> 💬 **What is your target budget and preferred corridor?** Tell me (or ask *\"Give me 2 physical properties\"* / *\"Which property will you prefer? Give me one\"*) and I will shortlist the exact properties for you."
    )
    return reply, picks


def build_safety_and_strategy_advisory() -> str:
    """
    Answer 'is it safe to buy bank auction property', 'what are the risks', 'should i buy physical or symbolic'.
    """
    return (
        "### 🛡️ Is It Safe to Buy a Bank Auction Property? (Investor Risk & Safety Guide)\n\n"
        "Yes—buying a SARFAESI bank auction property is **legally safe and offers a 20%–35% discount below market value**, provided you follow these **3 institutional rules**:\n\n"
        "| Factor | 🔑 Physical Possession *(Recommended)* | 📜 Symbolic Possession *(Higher Discount)* |\n"
        "| :--- | :--- | :--- |\n"
        "| **Who Has the Keys?** | **Bank holds physical keys** via Section 14 CMM Magistrate order. | Borrower/occupant still inside; bank has pasted Sec 13(4) notice. |\n"
        "| **Handover Timeline** | **Immediate (0–15 Days)** upon 100% payment & Sale Certificate. | **6–14 Months** (requires CMM court warrant execution). |\n"
        "| **Eviction / Legal Risk** | **Zero (₹0 eviction cost)** — vacant & locked by bank. | Moderate — suitable for patient investors seeking 30%+ discounts. |\n\n"
        "#### ✅ 3 Legal Protections & Checks Every Buyer Must Know:\n"
        "1. **Borrower Cannot Cancel Your Sale After Notice Publication**: Under **Amended SARFAESI Section 13(8)** (*Celir LLP vs. Bafna Motors*, Supreme Court), the borrower's right of redemption is legally extinguished once the auction notice is published.\n"
        "2. **Always Verify Pending Utility/Municipal Dues**: Because auctions are sold *'As is where is'*, check the **AMC Tenement Number** (property tax), **Torrent Power meter**, and **Society maintenance dues** before bidding.\n"
        "3. **Confirm Zero DRT Stay**: Ask the Authorized Officer to confirm no interim stay is active under Section 17 in DRT Ahmedabad.\n\n"
        "> 💬 Would you like me to show **verified Physical Possession properties** (zero eviction risk) in your budget?"
    )


def build_avoid_and_risk_area_advisory(all_props: list) -> str:
    """
    Answer 'in which area i should not buy property', 'where should i not buy', 'which area to avoid',
    'worst area to buy', 'what to avoid in bank auction'.
    """
    sym_cnt = sum(1 for p in all_props if 'physical' not in (p.possession_type or '').lower())
    phys_cnt = len(all_props) - sym_cnt

    return (
        "### ⚠️ Which Areas & Property Types Should You Avoid in Ahmedabad Bank Auctions?\n\n"
        "In bank auctions, **where you should NOT buy** depends on your **buying goal**, **possession risk tolerance**, and **resale horizon**. Based on our **52 Ahmedabad auction dossiers**, here are the **4 specific pockets & property traps to avoid**:\n\n"
        "| Category to Avoid | Specific Ahmedabad Areas / Pockets | Why You Should Avoid It |\n"
        "| :--- | :--- | :--- |\n"
        "| **1. Heavy Industrial / GIDC Belts *(If Buying for Family Living)*** | **Vatva GIDC Phase I–IV, Narol Industrial Belt, Odhav GIDC** | High industrial truck traffic, chemical/manufacturing proximity, and lower residential appreciation. *(Only buy here if you want 9.8% yield industrial sheds or <₹15L worker rental units.)* |\n"
        f"| **2. 100% Symbolic-Possession Pockets *(If You Need Immediate Move-In or Bank Loan)*** | **Current Symbolic-only listings in Narol, Satellite/Vejalpur, Sola & Vastral** ({sym_cnt} of 52 catalog assets are Symbolic) | Under **Symbolic Possession (SARFAESI Sec 13(4))**, the defaulting borrower or tenant is still inside. Taking physical keys via a Section 14 CMM Magistrate warrant takes **6 to 14 months**, and banks do not sanction retail home loans on Symbolic assets. |\n"
        "| **3. Remote Periphery / Low-Liquidity Outskirts *(If You Want Fast Resale)*** | **Outer Dholka, Viramgam, and Bareja rural stretches** | Thin secondary-market buyer pool and slower resale turnaround compared to prime metro corridors (**Paldi, Bopal, Chandkheda, Nikol, Maninagar**). |\n"
        "| **4. High-Arrear / Unverified Tenements *(In Any Area)*** | Any property with **heavy unpaid AMC Municipal Tax seals** or **active DRT Sec 17 stay** | Under SARFAESI Rule 8(6) (*'As is where is'*), unpaid municipal tax, Torrent Power arrears, and society dues become the buyer's responsibility before transfer. |\n\n"
        "#### 🛡️ Summary Rule for Safe Buying:\n"
        f"* **What to Avoid**: Avoid **Symbolic Possession** properties if you are a first-time homebuyer, and avoid **Vatva/Narol industrial zones** for family self-use.\n"
        f"* **Where to Buy Instead**: Stick to the **{phys_cnt} Physical Possession** properties (keys already in bank custody) in residential corridors like **Paldi, Bopal/Ghuma, Chandkheda, Nikol, or Asarwa/Naroda**.\n\n"
        "> 💬 Would you like me to shortlist the **safest Physical Possession properties** (zero eviction risk, keys with bank) in your budget?"
    )


def build_cio_conviction_pick(candidate_props: list, prev_auction_ids: list, budget=None):
    """
    Select and justify the single #1 CIO Conviction Property when the user asks:
    'whcih property you will prefere give me one', 'which one should i buy', 'pick the best one for me'.
    """
    context_source = "our 52-property Ahmedabad catalog"
    pool = list(candidate_props)

    if prev_auction_ids:
        prev_objs = list(Property.objects.filter(auction_id__in=prev_auction_ids))
        if prev_objs:
            pool = prev_objs
            context_source = f"the **{len(prev_objs)} shortlisted properties from your previous query** (`#{', #'.join(prev_auction_ids[:3])}`)"

    if not pool:
        pool = list(Property.objects.all())

    def cio_composite_score(p: Property):
        is_phys = 1 if 'physical' in (p.possession_type or '').lower() else 0
        roi = compute_roi_and_yield(p)
        ocr = extract_notice_ocr_insights(p)
        has_exact_area = 0 if ocr['is_estimated_area'] else 1
        ai_sc = float(p.investment_score or 0)
        equity_bonus = min(roi['instant_equity_num'] / 1000000.0, 25.0)
        return (is_phys * 100.0) + (ai_sc * 10.0) + (has_exact_area * 5.0) + equity_bonus

    ranked = sorted(pool, key=cio_composite_score, reverse=True)
    winner = ranked[0]
    runner_up = ranked[1] if len(ranked) > 1 else None

    w_ocr = extract_notice_ocr_insights(winner)
    w_roi = compute_roi_and_yield(winner)
    w_rp = float(winner.reserve_price or 0)
    w_is_phys = 'physical' in (winner.possession_type or '').lower()

    runner_comparison_md = ""
    if runner_up:
        r_ocr = extract_notice_ocr_insights(runner_up)
        r_roi = compute_roi_and_yield(runner_up)
        runner_comparison_md = (
            f"\n\n#### ⚖️ Why #{winner.auction_id} Beats Runner-Up #{runner_up.auction_id} ({runner_up.price_text})\n"
            f"| Metric | 🏆 **#1 Pick: #{winner.auction_id}** | 🥈 **Runner-Up: #{runner_up.auction_id}** |\n"
            f"| :--- | :--- | :--- |\n"
            f"| **Asset & Micro-Market** | {winner.title} | {runner_up.title} |\n"
            f"| **Lending Institution** | {winner.bank} | {runner_up.bank} |\n"
            f"| **Reserve Price & Rate** | **{winner.price_text}** ({w_ocr['rate_per_sqft']}) | **{runner_up.price_text}** ({r_ocr['rate_per_sqft']}) |\n"
            f"| **Measured Area** | {w_ocr['area_str']} | {r_ocr['area_str']} |\n"
            f"| **Instant Equity Upside** | **{w_roi['instant_equity']}** (Est. FMV {w_roi['est_market_val']}) | **{r_roi['instant_equity']}** (Est. FMV {r_roi['est_market_val']}) |\n"
            f"| **Possession & Risk** | **{winner.possession_type}** | {runner_up.possession_type} |\n"
            f"| **When to Choose Runner-Up** | Primary recommendation for highest overall conviction | Choose **#{runner_up.auction_id}** if you prefer a **{runner_up.price_text}** ticket size |"
        )

    reply = (
        f"### 🏆 My #1 Personal Conviction Pick: Auction #{winner.auction_id}\n\n"
        f"Evaluating {context_source}, here is the **single best property** I recommend buying right now:\n\n"
        f"**{winner.title}** *(Auction ID **#{winner.auction_id}**)*\n\n"
        f"#### 🎯 3 Reasons Why I Prefer #{winner.auction_id} Above All Others:\n"
        f"1. **{'Zero Eviction Risk (Physical Possession)' if w_is_phys else 'Deep Distress Valuation Discount'}**: "
        f"{'The bank already holds physical keys under executed Section 14 orders—meaning **immediate handover within 15 days** and **₹0 legal/eviction delay**.' if w_is_phys else 'Priced at a steep ~28% discount to prevailing circle rates for high medium-term capital appreciation.'}\n"
        f"2. **Unbeatable Valuation Arbitrage ({w_ocr['rate_per_sqft']})**: At a Reserve Price of **{winner.price_text}** for **{w_ocr['area_str']}** ({w_ocr['cadastral_str']}), you lock in **{w_roi['instant_equity']} in instant equity** below the estimated market value of **{w_roi['est_market_val']}**, plus an estimated rental cashflow of **{w_roi['monthly_rent']} ({w_roi['yield_pct']})**.\n"
        f"3. **Institutional Title Backing ({winner.bank})**: Direct recovery sale by **{winner.bank}** ({winner.branch}) with an AI Due Diligence Score of **{winner.investment_score}/10**.\n\n"
        f"#### 💰 Required Capital Outlay for #{winner.auction_id}:\n"
        f"* **10% Refundable EMD**: **{format_inr(w_rp * 0.10)}** | **24-Hour 25% Deposit**: **{format_inr(w_rp * 0.25)}** | **15-Day 75% Balance**: **{format_inr(w_rp * 0.75)}**"
        f"{runner_comparison_md}"
    )
    return reply, [winner]


def detect_localities_multi(lower: str):
    """
    Detect one or multiple Ahmedabad localities in the user query:
    - Supports multi-locality OR queries ('properties in Gota, Bopal or Nikol')
    - Handles missing space after 'in' ('inGota', 'inPaldi')
    - Performs 2-word bigram & 1-word fuzzy typo correction ('nana childo', 'navrngpura', 'ellibridge', 'bopall')
    """
    lower = (lower or "").lower()
    found = []
    typos = []

    for loc in sorted(LOCALITIES, key=len, reverse=True):
        pattern = rf'(?:\b|(?<=\bin)){re.escape(loc)}\b'
        if re.search(pattern, lower):
            canonical = 'asarwa' if loc == 'asarva' else ('daskroi' if loc == 'dascroi' else ('iskcon' if loc == 'iscon' else ('ghatlodia' if loc == 'ghatlodiya' else loc)))
            if canonical not in found and not any(canonical in existing or existing in canonical for existing in found):
                found.append(canonical)

    # Check Hindi locality names
    for hi_name, canonical_loc in HINDI_LOCALITY_MAP.items():
        if hi_name in lower:
            if canonical_loc not in found and not any(canonical_loc in existing or existing in canonical_loc for existing in found):
                found.append(canonical_loc)

    stop_words = {
        'show', 'give', 'find', 'property', 'properties', 'flat', 'flats', 'symbolic', 'symbolc',
        'symblc', 'simbolic', 'symoblic', 'symbloic', 'physical', 'physicl', 'physcal', 'phisical',
        'phicical', 'possesion', 'possession', 'under', 'below', 'budget', 'lakh', 'lakhs', 'crore',
        'crores', 'ahmedabad', 'bank', 'auction', 'auctions', 'with', 'near', 'from', 'best', 'cheap',
        'cheapest', 'tell', 'more', 'about', 'house', 'land', 'plot', 'plots', 'commercial', 'office',
        'shop', 'industrial', 'between', 'above', 'rental', 'yield', 'draft', 'whatsapp', 'email',
        'officer', 'notice', 'boundary', 'boundaries', 'bungalow', 'villa', 'apartment', 'without',
        'exclude', 'excluding', 'other', 'than', 'lowest', 'highest', 'expensive', 'soonest', 'upcoming',
        'loan', 'mortgage', 'stamp', 'duty', 'price', 'reserve', 'earnest', 'money', 'deposit', 'payment',
        'schedule', 'rule', 'rules', 'difference', 'compare', 'versus', 'litigation', 'stay', 'order',
        'tenant', 'occupant', 'vacant', 'ready', 'immediate', 'direct', 'paper', 'cadastral', 'survey',
        'carpet', 'area', 'areas', 'square', 'feet', 'meter', 'meters', 'yards', 'yard', 'state', 'india',
        'punjab', 'national', 'baroda', 'canara', 'union', 'indian', 'housing', 'finance', 'limited',
        'tribunal', 'debts', 'recovery', 'tata', 'capital', 'repco', 'edelweiss', 'deutsche', 'sasta',
        'makan', 'dukan', 'karkhana', 'zameen', 'within', 'upto', 'around', 'minimum', 'maximum', 'score',
        'which', 'where', 'place', 'places', 'have', 'your', 'prefer', 'recommend', 'suggest', 'prefere',
        'available', 'localities', 'locality', 'location', 'locations', 'should', 'would', 'could',
        'many', 'total', 'count', 'types', 'type', 'category', 'categories', 'safe', 'risk', 'risks',
        'discount', 'discounted', 'arbitrage', 'equity', 'upside', 'return', 'returns', 'profit',
        'value', 'valuation', 'market', 'jantri', 'circle', 'rate', 'rates'
    }
    for _cfg in OUTSIDE_CITIES_MAP.values():
        for _trig in _cfg['triggers']:
            for _w in _trig.split():
                if _w != 'kalol':
                    stop_words.add(_w)

    # 1. Check 2-word bigrams for multi-word localities (e.g. 'nana childo' -> 'nana chiloda', 'kuber nagr' -> 'kuber nagar')
    multi_word_localities = [loc for loc in LOCALITIES if ' ' in loc]
    raw_words = [w for w in re.findall(r'[a-z]{3,}', lower) if w not in stop_words]
    for i in range(len(raw_words) - 1):
        bigram = f"{raw_words[i]} {raw_words[i + 1]}"
        if any(bigram in f or f in bigram for f in found):
            continue
        b_matches = [
            m for m in difflib.get_close_matches(bigram, multi_word_localities, n=3, cutoff=0.76)
            if m[0] == bigram[0] and abs(len(m) - len(bigram)) <= 2
        ]
        if b_matches:
            m = b_matches[0]
            if m not in found and not any(m in existing or existing in m for existing in found):
                found.append(m)
                if bigram != m:
                    typos.append((bigram, m))

    # 2. Check single words against single-word localities (requires matching first char & length within 2 chars)
    single_word_stop_words = stop_words | {
        'nana', 'mota', 'new', 'old', 'south', 'north', 'east', 'west', 'city', 'road', 'park',
        'nagar', 'bhavan', 'bridge', 'circle', 'cross', 'highway', 'garden', 'tekra', 'darwaja'
    }
    single_word_localities = [loc for loc in LOCALITIES if ' ' not in loc]
    words = [w for w in re.findall(r'[a-z]{4,}', lower) if w not in single_word_stop_words]
    for w in words:
        if any(w in f or f in w for f in found):
            continue
        cutoff_val = 0.76 if len(w) >= 6 else 0.78
        matches = [
            m for m in difflib.get_close_matches(w, single_word_localities, n=3, cutoff=cutoff_val)
            if m[0] == w[0] and abs(len(m) - len(w)) <= 2
        ]
        if matches:
            m = matches[0]
            canonical = 'asarwa' if m == 'asarva' else ('daskroi' if m == 'dascroi' else ('iskcon' if m == 'iscon' else ('ghatlodia' if m == 'ghatlodiya' else m)))
            if canonical not in found and not any(canonical in existing or existing in canonical for existing in found):
                found.append(canonical)
                typos.append((w, canonical))

    found.sort(key=lambda l: lower.find(l) if lower.find(l) >= 0 else 9999)
    return found, typos


def extract_dynamic_locality(lower: str):
    """
    Fallback extractor for unlisted Ahmedabad localities when a user asks e.g.:
    'how many property you have in shantipura give me count', 'properties in makarba gam',
    or prepositionless '<place> property' / '<place> flat'.
    """
    lower = (lower or "").lower()
    non_locality_words = {
        'which', 'whcih', 'what', 'where', 'this', 'that', 'these', 'those', 'bank', 'banks', 'auction',
        'auctions', 'ahmedabad', 'gujarat', 'india', 'budget', 'price', 'hand', 'custody', 'physical',
        'physicl', 'physcal', 'phisical', 'phicical', 'symbolic', 'symbolc', 'symblc', 'simbolic',
        'symoblic', 'symbloic', 'possession', 'possesion', 'good', 'best', 'safe', 'peaceful', 'quiet',
        'family', 'low', 'high', 'cheap', 'cheapest', 'market', 'future', 'detail', 'details', 'short',
        'hindi', 'english', 'gujarati', 'rupees', 'lakh', 'lakhs', 'crore', 'crores', 'days', 'years',
        'months', 'cash', 'loan', 'emi', 'name', 'wife', 'my', 'your', 'our', 'any', 'all', 'some',
        'other', 'total', 'mind', 'general', 'advance', 'time', 'case', 'court', 'stay', 'order', 'area',
        'areas', 'place', 'places', 'locality', 'localities', 'location', 'locations', 'property',
        'properties', 'flat', 'flats', 'house', 'makan', 'plot', 'plots', 'shop', 'shops', 'office',
        'offices', 'commercial', 'residential', 'industrial', 'agricultural', 'catalog', 'database',
        'list', 'count', 'number', 'range', 'type', 'types', 'category', 'categories', 'show', 'give',
        'find', 'tell', 'prefer', 'prefere', 'recommend', 'suggest', 'want', 'need', 'looking', 'search',
        'buy', 'purchase', 'invest', 'investment', 'rental', 'yield', 'verified', 'available', 'free',
        'zero', 'down', 'payment', 'urgent', 'upcoming', 'soonest', 'first', 'second', 'third', 'last',
        'one', 'two', 'three', 'four', 'five', 'more', 'less', 'under', 'below', 'above', 'between',
        'with', 'without', 'from', 'near', 'have', 'should', 'would', 'could', 'will', 'can', 'may',
        'many', 'much', 'sasta', 'accha', 'konsa', 'kaha', 'kitna', 'kitne', 'mujhe', 'chahiye', 'dikhao'
    }
    for _cfg in OUTSIDE_CITIES_MAP.values():
        for _trig in _cfg['triggers']:
            for _w in _trig.split():
                non_locality_words.add(_w)
    for _cfg in BANK_ALIASES.values():
        for _trig in _cfg['triggers']:
            for _w in _trig.split():
                non_locality_words.add(_w)

    # 1. Explicit preposition pattern: 'in|at|near <place>'
    m = re.search(
        r'\b(?:in|at|near)\s+([a-z][a-z\s]{2,24}?)(?=\s+(?:give|show|list|tell|find|under|below|above|between|with|without|for|from|how|what|which|count|property|properties|flat|flats|house|makan|plot|plots|shop|shops|office|offices|auction|auctions|bank|ahmedabad|on|and|or|do|you|we|have|is|are)\b|$)',
        lower
    )
    if m:
        cand = m.group(1).strip()
        cand_words = cand.split()
        if cand_words and len(cand_words) <= 3 and not any(w in non_locality_words or len(w) < 3 for w in cand_words):
            return [cand]

    # 2. Prepositionless pattern: '<place> property|properties|flat|flats|house|makan|plot|plots|shop|shops'
    m2 = re.search(
        r'^(?:show\s+me\s+|give\s+me\s+|find\s+|search\s+)?([a-z]{4,}(?:\s+[a-z]{4,})?)\s+(?:property|properties|flat|flats|house|makan|plot|plots|shop|shops|office|offices|villa|bungalow)\b',
        lower.strip()
    )
    if m2:
        cand2 = m2.group(1).strip()
        cand2_words = cand2.split()
        if cand2_words and len(cand2_words) <= 2 and not any(w in non_locality_words or len(w) < 4 for w in cand2_words):
            return [cand2]

    return []


def detect_banks_multi(lower: str):
    """
    Detect one or multiple banks in the user query (e.g. 'BoB or PNB properties').
    Returns list of dicts: [{'label': canonical_name, 'db_terms': [...]}]
    """
    matched = []
    seen_labels = set()

    for label, cfg in BANK_ALIASES.items():
        for trig in cfg['triggers']:
            if re.search(rf'\b{re.escape(trig)}\b', lower):
                if label == 'Punjab National Bank (PNB)' and 'PNB Housing Finance' in seen_labels:
                    cleaned = re.sub(r'\bpnb\s+housing(?:\s+finance)?\b', '', lower)
                    if not re.search(r'\b(pnb|punjab national bank)\b', cleaned):
                        continue
                if label not in seen_labels:
                    seen_labels.add(label)
                    matched.append({'label': label, 'db_terms': cfg['db_terms']})
                break
    return matched


_LIVE_DB_KB_CACHE = {'built_at': 0.0, 'prop_count': -1, 'data': None}


def build_live_db_llm_training_context() -> dict:
    """
    Build & cache a complete Live Database Ground-Truth Knowledge Base from Property.objects.all()
    so the Gemini LLM has 100% visibility into exact locality counts, 0-match localities, bank counts,
    category mix, and all 52 property records before understanding or answering any query.
    """
    now = time.time()
    all_props = list(Property.objects.all())
    prop_count = len(all_props)
    if _LIVE_DB_KB_CACHE['data'] is not None and _LIVE_DB_KB_CACHE['prop_count'] == prop_count and (now - _LIVE_DB_KB_CACHE['built_at'] < 60.0):
        return _LIVE_DB_KB_CACHE['data']

    phys_cnt = sum(1 for p in all_props if 'physical' in (p.possession_type or '').lower())
    sym_cnt = prop_count - phys_cnt
    loan_cnt = sum(1 for p in all_props if getattr(p, 'is_loan_available', False))
    prices = [float(p.reserve_price or 0) for p in all_props if float(p.reserve_price or 0) > 0]
    min_p = format_inr(min(prices)) if prices else "₹0"
    max_p = format_inr(max(prices)) if prices else "₹0"

    # Compute exact per-locality counts from the live DB
    active_locs = []
    zero_locs = []
    seen_canon = set()
    for loc in LOCALITIES:
        canon = 'asarwa' if loc == 'asarva' else ('daskroi' if loc == 'dascroi' else ('iskcon' if loc == 'iscon' else ('ghatlodia' if loc == 'ghatlodiya' else loc)))
        if canon in seen_canon:
            continue
        seen_canon.add(canon)
        variants = LOCALITY_SYNONYMS.get(canon, [canon])
        matched = [
            p for p in all_props
            if any(v in f"{p.title or ''} {p.branch or ''} {p.description or ''} {getattr(p, 'sub_district', '') or ''}".lower() for v in variants)
        ]
        if matched:
            p_c = sum(1 for p in matched if 'physical' in (p.possession_type or '').lower())
            m_prices = [float(p.reserve_price or 0) for p in matched if float(p.reserve_price or 0) > 0]
            mn_str = format_inr(min(m_prices)) if m_prices else "N/A"
            active_locs.append(f"{canon.title()}: {len(matched)} props ({p_c} Physical, {len(matched) - p_c} Symbolic, from {mn_str})")
        else:
            zero_locs.append(canon.title())

    # Compute per-bank counts
    bank_map = {}
    for p in all_props:
        b_name = (p.bank or 'Unknown Bank').strip()
        bank_map[b_name] = bank_map.get(b_name, 0) + 1
    bank_summary = ", ".join([f"{b}: {c}" for b, c in sorted(bank_map.items(), key=lambda x: -x[1])])

    # Compact 1-line catalog of all 52 properties
    catalog_lines = []
    for p in all_props:
        pos_tag = "Physical" if 'physical' in (p.possession_type or '').lower() else "Symbolic"
        loan_tag = "Loan:Yes" if getattr(p, 'is_loan_available', False) else "Loan:No"
        catalog_lines.append(
            f"#{p.auction_id} | {p.title[:48]} | SubDist:{getattr(p, 'sub_district', '')} | Cat:{p.asset_category} | {pos_tag} | {p.price_text} | {p.bank[:24]} | {loan_tag} | Score:{p.investment_score}"
        )

    kb = {
        'total_cnt': prop_count,
        'phys_cnt': phys_cnt,
        'sym_cnt': sym_cnt,
        'loan_cnt': loan_cnt,
        'min_price_str': min_p,
        'max_price_str': max_p,
        'locality_inventory_text': "; ".join(active_locs),
        'zero_localities_text': ", ".join(zero_locs[:45]),
        'bank_inventory_text': bank_summary,
        'compact_catalog_text': "\n".join(catalog_lines),
    }
    _LIVE_DB_KB_CACHE['built_at'] = now
    _LIVE_DB_KB_CACHE['prop_count'] = prop_count
    _LIVE_DB_KB_CACHE['data'] = kb
    return kb


def query_gemini_semantic_nlu(query: str, history: list):
    """
    Stage 1 — Few-Shot Trained LLM Semantic NLU & Query Router (Gemini 2.5 Flash Lite, thinkingBudget=0).
    Trained with Live Database Ground-Truth Index + 15 Domain Few-Shot Examples so any human phrasing,
    misspelling ('nana childo property'), Hinglish/Gujarati query ('kubernagar ma ketla makan che'),
    landmark query ('property near airport'), or complex question is accurately parsed into structured DB filters.
    """
    import sys
    if 'test' in sys.argv and os.environ.get('FORCE_LIVE_GEMINI') != '1':
        return None
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        return None

    try:
        kb = build_live_db_llm_training_context()
        history_summary = "\n".join([
            f"{h.get('role', 'user').upper()}: {str(h.get('text', ''))[:160]}"
            for h in (history or [])[-3:] if isinstance(h, dict)
        ])
        system_prompt = (
            "You are the Semantic NLU & Query Understanding Engine for KP Auction Realty (Ahmedabad SARFAESI Bank Auctions).\n"
            f"LIVE DATABASE GROUND TRUTH: {kb['total_cnt']} verified properties in Ahmedabad ({kb['phys_cnt']} Physical Possession, {kb['sym_cnt']} Symbolic Possession, {kb['loan_cnt']} Loan-Eligible, Price range {kb['min_price_str']} to {kb['max_price_str']}).\n"
            f"ACTIVE AHMEDABAD LOCALITIES WITH PROPERTIES: {kb['locality_inventory_text']}\n"
            f"AHMEDABAD LOCALITIES WITH 0 PROPERTIES IN DB: {kb['zero_localities_text']}\n\n"
            "FEW-SHOT TRAINING EXAMPLES:\n"
            "1. User: 'nana childo property' -> {\"corrected_query\": \"properties in nana chiloda\", \"intent\": \"ZERO_MATCH_LOCALITY\", \"ahmedabad_localities\": [\"nana chiloda\"], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": false}\n"
            "2. User: 'how manu property you have in nana chiloda give me count' -> {\"corrected_query\": \"how many properties do you have in nana chiloda give me count\", \"intent\": \"COUNT_QUERY\", \"ahmedabad_localities\": [\"nana chiloda\"], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": false}\n"
            "3. User: 'in which area you have property' -> {\"corrected_query\": \"in which area do you have properties\", \"intent\": \"AREA_COVERAGE_META\", \"ahmedabad_localities\": [], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": false}\n"
            "4. User: 'in which area i should not buy property' -> {\"corrected_query\": \"in which area should i not buy property\", \"intent\": \"AVOID_RISK_ADVISORY\", \"ahmedabad_localities\": [], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": false}\n"
            "5. User: 'in which place i should buy property' -> {\"corrected_query\": \"in which place should i buy property\", \"intent\": \"LOCATION_ADVISORY\", \"ahmedabad_localities\": [], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": false}\n"
            "6. User: 'give me 2 phicical' -> {\"corrected_query\": \"give me 2 physical possession properties\", \"intent\": \"SEARCH_PROPERTIES\", \"ahmedabad_localities\": [], \"outside_city\": \"\", \"possession\": \"PHYSICAL\", \"categories\": [], \"requested_count\": 2, \"attach_cards\": true}\n"
            "7. User: 'whcih property you will prefere give me one' -> {\"corrected_query\": \"which property will you prefer give me one\", \"intent\": \"CONVICTION_PICK\", \"ahmedabad_localities\": [], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 1, \"attach_cards\": true}\n"
            "8. User: 'vadodara property' -> {\"corrected_query\": \"property in vadodara\", \"intent\": \"OUTSIDE_CITY\", \"ahmedabad_localities\": [], \"outside_city\": \"Vadodara (Baroda)\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": false}\n"
            "9. User: 'kubernagar ma ketla makan che' -> {\"corrected_query\": \"how many houses in kubernagar give me count\", \"intent\": \"COUNT_QUERY\", \"ahmedabad_localities\": [\"kubernagar\"], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [\"Residential\"], \"requested_count\": 0, \"attach_cards\": false}\n"
            "10. User: 'show me flat in 500 rupees' -> {\"corrected_query\": \"show me flat in 500 rupees\", \"intent\": \"UNREALISTIC_BUDGET\", \"ahmedabad_localities\": [], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [\"Residential\"], \"requested_count\": 0, \"attach_cards\": false}\n"
            "11. User: 'do you have car auction' -> {\"corrected_query\": \"do you have car auction\", \"intent\": \"OFF_TOPIC\", \"ahmedabad_localities\": [], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": false}\n"
            "12. User: 'property near ahmedabad airport' -> {\"corrected_query\": \"properties in hanspura naroda asarwa\", \"intent\": \"SEARCH_PROPERTIES\", \"ahmedabad_localities\": [\"hanspura\", \"naroda\", \"asarwa\"], \"outside_city\": \"\", \"possession\": \"ANY\", \"categories\": [], \"requested_count\": 0, \"attach_cards\": true}\n"
        )
        user_prompt = (
            f"Recent Conversation History:\n{history_summary or 'None'}\n\n"
            f"Current User Message: \"{query}\"\n\n"
            "Parse the user message into the exact JSON schema."
        )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": user_prompt}]}],
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "generationConfig": {
                "temperature": 0.0,
                "maxOutputTokens": 400,
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "corrected_query": {"type": "STRING"},
                        "intent": {"type": "STRING"},
                        "ahmedabad_localities": {"type": "ARRAY", "items": {"type": "STRING"}},
                        "outside_city": {"type": "STRING"},
                        "possession": {"type": "STRING"},
                        "categories": {"type": "ARRAY", "items": {"type": "STRING"}},
                        "requested_count": {"type": "INTEGER"},
                        "attach_cards": {"type": "BOOLEAN"}
                    },
                    "required": ["corrected_query", "intent", "ahmedabad_localities", "outside_city", "possession", "categories", "requested_count", "attach_cards"]
                },
                "thinkingConfig": {"thinkingBudget": 0}
            }
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            raw_text = data.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
            if raw_text:
                return json.loads(raw_text)
    except Exception:
        return None
    return None


def query_gemini(prompt: str, system_prompt: str):
    """Query Google Gemini 2.5 Flash API with thinkingBudget=0 for fast, accurate RAG generation."""
    import sys
    if 'test' in sys.argv and os.environ.get('FORCE_LIVE_GEMINI') != '1':
        return None
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        return None

    try:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "generationConfig": {
                "temperature": 0.25,
                "maxOutputTokens": 1200,
                "thinkingConfig": {"thinkingBudget": 0}
            }
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=6.5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            candidate = data.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text')
            return candidate.strip() if candidate else None
    except Exception:
        return None


def query_gemini_advisor_json(query: str, history: list, deterministic_reply: str, candidate_props: list, total_cnt: int, phys_cnt: int):
    """
    Stage 2 — Trained LLM Grounded Response Synthesis (Gemini 2.5 Flash Lite, structured JSON, thinkingBudget=0).
    Grounded in our Live Database Knowledge Base (all 52 properties, exact locality counts, 0-match localities,
    and verified domain baseline) so the LLM directly and intelligently answers any human question.
    """
    import sys
    if 'test' in sys.argv and os.environ.get('FORCE_LIVE_GEMINI') != '1':
        return None
    api_key = os.environ.get('GEMINI_API_KEY')
    if not api_key:
        return None

    try:
        kb = build_live_db_llm_training_context()
        top_dossiers = "\n".join([build_property_dossier_text(p) for p in (candidate_props or [])[:5]])
        history_summary = "\n".join([
            f"{h.get('role', 'user').upper()}: {str(h.get('text', ''))[:220]}"
            for h in (history or [])[-4:] if isinstance(h, dict)
        ])
        system_prompt = (
            "You are KP Auction Realty AI Advisor — Senior SARFAESI Legal, Risk & Proptech Investment Advisor for Ahmedabad Bank Auctions.\n"
            f"LIVE DATABASE GROUND TRUTH: {kb['total_cnt']} verified properties in Ahmedabad ({kb['phys_cnt']} Physical Possession with keys in bank custody under Sec 14 CMM order, "
            f"{kb['sym_cnt']} Symbolic Possession under Sec 13(4), {kb['loan_cnt']} Bank-Loan-Eligible, Reserve Price range {kb['min_price_str']} to {kb['max_price_str']}).\n"
            f"LIVE LOCALITY INVENTORY: {kb['locality_inventory_text']}\n"
            f"LOCALITIES WITH 0 PROPERTIES IN DB: {kb['zero_localities_text']}\n"
            f"LIVE BANK INVENTORY: {kb['bank_inventory_text']}\n\n"
            "CRITICAL TRAINING RULES:\n"
            "1. Directly, thoughtfully, and intelligently answer the user's EXACT question (including count queries, 0-match locality queries like Nana Chiloda, negative/cautionary questions like 'where NOT to buy', nuanced comparisons, or investment advice).\n"
            "2. STRICTLY preserve all factual numbers, counts, Markdown tables, Auction IDs (#891198, #903008, etc.), Reserve Prices, and SARFAESI statutory citations from the 'Verified Domain Baseline Analysis' provided.\n"
            "3. Never invent fake Auction IDs or fake property counts. If a locality has 0 properties in the database, explicitly state 0 properties and show the closest available Ahmedabad areas from the Verified Domain Baseline.\n"
            "4. Return ONLY valid JSON with keys:\n"
            "   - \"reasoning_step\": string (1 concise sentence explaining your analytical reasoning for this exact question)\n"
            "   - \"reply_markdown\": string (well-structured GitHub Markdown response with headings, tables/bullets, and bold key figures)"
        )
        user_prompt = (
            f"Recent Conversation History:\n{history_summary or 'None'}\n\n"
            f"User Question: \"{query}\"\n\n"
            f"Top Relevant Property Dossiers:\n{top_dossiers or 'See Verified Domain Baseline Analysis'}\n\n"
            f"Verified Domain Baseline Analysis (preserve all exact counts, tables, Auction IDs & prices from this):\n{deterministic_reply}\n\n"
            "Generate the JSON response that directly and smartly answers the User Question while preserving all verified database facts and tables."
        )
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-lite:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": user_prompt}]}],
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "generationConfig": {
                "temperature": 0.15,
                "maxOutputTokens": 2400,
                "responseMimeType": "application/json",
                "responseSchema": {
                    "type": "OBJECT",
                    "properties": {
                        "reasoning_step": {"type": "STRING"},
                        "reply_markdown": {"type": "STRING"}
                    },
                    "required": ["reasoning_step", "reply_markdown"]
                },
                "thinkingConfig": {"thinkingBudget": 0}
            }
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=6.5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            raw_text = data.get('candidates', [{}])[0].get('content', {}).get('parts', [{}])[0].get('text', '')
            if not raw_text:
                return None
            parsed = json.loads(raw_text)
            if isinstance(parsed, dict) and parsed.get('reply_markdown') and len(str(parsed['reply_markdown']).strip()) > 80:
                return parsed
    except Exception:
        return None
    return None


def query_ollama(prompt: str, system_prompt: str):
    """Attempt connecting to local Ollama (Llama-3.2) if active on port 11434, with fast 0.1s port probe."""
    now = time.time()
    if now - _OLLAMA_CACHE['checked_at'] > 60.0:
        _OLLAMA_CACHE['checked_at'] = now
        try:
            with socket.create_connection(('127.0.0.1', 11434), timeout=0.1):
                _OLLAMA_CACHE['available'] = True
        except Exception:
            _OLLAMA_CACHE['available'] = False

    if not _OLLAMA_CACHE['available']:
        return None

    try:
        req = urllib.request.Request(
            'http://127.0.0.1:11434/api/generate',
            data=json.dumps({
                'model': 'llama3.2',
                'prompt': prompt,
                'system': system_prompt,
                'stream': False
            }).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=2.5) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data.get('response')
    except Exception:
        return None


def build_property_dossier_text(p: Property) -> str:
    """Format full property details + relational DB columns + OCR & ROI telemetry for deep RAG grounding."""
    dd = p.ai_due_diligence or {}
    adv = "; ".join(dd.get('advantages', [])[:2])
    dis = "; ".join(dd.get('disadvantages', [])[:2])
    verdict = dd.get('verdict', '')
    ocr = extract_notice_ocr_insights(p)
    roi = compute_roi_and_yield(p)
    ao = getattr(p, 'authorised_officer', None) or {}
    ao_str = f"{ao.get('name', '')} ({ao.get('rank', '')}) {ao.get('mobile', '')} {ao.get('email', '')}".strip() or f"{p.contact_details} {p.primary_phone}"
    insp = getattr(p, 'site_inspection', None) or {}
    insp_str = f"{insp.get('coordinatorName', '')} ({insp.get('coordinatorMobile', '')}) Window: {insp.get('windowTimings', 'By Appointment')}".strip()
    loan_txt = f"Yes (Up to {getattr(p, 'loan_ltv_pct', 75.0):.0f}% LTV)" if getattr(p, 'is_loan_available', False) else "No (Cash/Bridge)"
    disc_val = float(getattr(p, 'discount_pct', 0) or 0)
    disc_txt = f"{disc_val:.1f}%" if disc_val > 0 else roi['discount_pct']
    return (
        f"Auction #{p.auction_id} (Bank Code: {getattr(p, 'bank_property_code', '') or 'N/A'}, CIF: {getattr(p, 'loan_customer_id', '') or 'N/A'}): "
        f"{p.title} | Category: {p.asset_category} ({p.property_type}) | Sub-District: {getattr(p, 'sub_district', '')} (PIN {getattr(p, 'pincode', '')}) | "
        f"Bank: {p.bank} ({p.branch}) | Action: {getattr(p, 'action_type', 'SARFAESI')} | Tenure: {getattr(p, 'tenure_type', 'Mortgage')} | "
        f"Reserve Price: {p.price_text} ({ocr['rate_per_sqft']}) | Area: {getattr(p, 'verified_area', '') or ocr['area_str']} | Config: {ocr['inferred_bhk'] or p.asset_category} | "
        f"Open Market Value: {roi['est_market_val']} (Discount: {disc_txt}, Instant Equity: {roi['instant_equity']}, Est Rent: {roi['monthly_rent']}, Yield: {roi['yield_pct']}) | "
        f"EMD: {p.emd_text} | Possession: {p.possession_type} | Bank Loan Available: {loan_txt} | Re-Auction Attempt: #{getattr(p, 're_auction_count', 1)} | "
        f"Auction Date: {p.auction_date} | Authorised Officer: {ao_str} | Site Inspection: {insp_str} | Borrower: {p.borrower} | "
        f"Total Landed Cost: {p.total_estimated_cost} | AI Score: {p.investment_score}/10 | "
        f"Advantages: {adv} | Risks: {dis} | Verdict: {verdict}"
    )


def handle_ai_chat(message: str, history=None, is_admin: bool = False, **kwargs):
    """
    Enterprise Hybrid RAG + SARFAESI Legal, Financial & Proptech Valuation Engine for Django Backend.
    """
    if not message or not message.strip():
        return {
            'reply': "Please ask me about properties in Ahmedabad, budget constraints, or SARFAESI legal procedures.",
            'thinking': "Empty prompt received.",
            'thought': "Empty prompt received.",
            'matchedCount': 0,
            'activeFilters': [],
            'structuredFilters': {},
            'isRelaxed': False,
            'matchedProperties': [],
            'recommendedProperties': [],
            'suggestedFollowups': ['Show properties with Physical Possession', 'Properties between 20L and 50L']
        }

    query = message.strip()
    # Step 0: Normalize conversational & domain typos ("phicical" -> "physical", "whcih" -> "which", "prefere" -> "prefer", "propert" -> "property")
    lower, typo_corrections = normalize_conversational_typos(query)
    history = history or []

    # 1. Extract Multi-Turn Context from History
    prev_auction_ids = []
    prev_user_queries = []
    for h in reversed(history):
        if isinstance(h, dict):
            if h.get('auctionIds') and not prev_auction_ids:
                prev_auction_ids = [str(aid) for aid in h.get('auctionIds') if aid]
            if h.get('role') == 'user' and h.get('text'):
                norm_prev, _ = normalize_conversational_typos(str(h['text']))
                prev_user_queries.append(norm_prev)
            elif h.get('role') == 'assistant' and h.get('text') and not prev_auction_ids:
                found_ids = re.findall(r'#(\d{5,7})\b', str(h.get('text', '')))
                if found_ids:
                    prev_auction_ids = found_ids

    # Extract explicit requested property count ("give me 2", "give me one", "only 1", "top 4")
    requested_count = parse_requested_count(lower)

    # 2. Detect Negative / Exclusion Modifiers FIRST (so "not symbolic" or "without tenant" never inverts!)
    is_symbolic_vs_physical = bool(re.search(r'difference between|symbolic vs|physical vs|what is symbolic|what is physical|compare.*possession', lower)) or \
        (bool(re.search(r'\b(?:symb|simb)\w*', lower)) and bool(re.search(r'\b(?:phys|phis)\w*', lower)) and bool(re.search(r'difference|vs|versus|compare|mean|explain', lower)))

    negates_symbolic = bool(re.search(
        r'\b(?:not|no|without|avoid|exclude|excluding|except|never|dont|don\'t|do\s+not|non[\s\-]?)\s+(?:want\s+|show\s+|give\s+|need\s+|like\s+|buy\s+|consider\s+)?(?:me\s+)?(?:any\s+)?(?:symb\w*|simb\w*|paper\s*possession|tenants?|occupants?|litigation|disputes?|court\s*cases?|kabja\s*problem|kabza\s*problem|lafda)\b|\b(?:bina\s+lafda|without\s+court\s+case)\b',
        lower
    ))
    negates_physical = bool(re.search(
        r'\b(?:not|no|without|avoid|exclude|excluding|except|dont|don\'t|do\s+not|non[\s\-]?)\s+(?:want\s+|show\s+|give\s+|need\s+)?(?:me\s+)?(?:any\s+)?(?:phys\w*|phis\w*)\b',
        lower
    ))

    # Legal / Procedural Question Modifiers vs. Loan-Eligible Property Search
    wants_loan_eligible_props = bool(re.search(
        r'\b((?:show|list|give|find|which|what)\s+.*?\b(?:loan\s+available|loan\s+eligible|bank\s+loan|home\s+loan)|(?:property|properties|flats?|auctions?)\s+(?:with|having|where)\s+(?:bank\s+|home\s+)?loan|loan\s+eligible\s+(?:property|properties|flats?)|loan\s+available\s+(?:property|properties|flats?))\b',
        lower
    ))
    wants_re_auction = bool(re.search(r'\b(re[\s\-]?auction|repeat\s+auction|second\s+attempt|2nd\s+attempt|price\s+drop|markdown\s+property|markdown\s+properties)\b', lower))
    is_bidding_procedure = bool(re.search(r'how to bid|how do i bid|bidding process|bidding procedure|steps to buy|how to participate|tender process|how to buy|h1 bidder|auto[\s\-]?extension', lower))
    is_payment_rule = bool(re.search(r'24 hour|24-hour|payment schedule|25%|75%|deposit schedule|payment rule|calculate.*?(?:payment|cost|outlay)|capital flow|rule 9|down\s*payment|how much (?:money|cash|payment|down\s*payment).*?(?:need|required|pay)|pay tomorrow|pay on day 1|day 1 payment', lower))
    is_loan_mortgage_question = not wants_loan_eligible_props and bool(re.search(r'\b(home loan|bank loan|mortgage loan|loan on auction|finance on auction|can i get a loan|can we get loan|housing loan|tripartite)\b', lower))
    is_jantri_tax = bool(re.search(r'\b(jantri|56\(2\)\(x\)|circle rate|tax gap|stamp duty|registration fee|registration charges|194[\s\-]?ia|1%\s*tds|\btds\b)\b', lower))
    is_encumbrance_dues = bool(re.search(r'\b(encumbrance|society dues|maintenance dues|electricity dues|torrent power|amc tax|property tax dues|municipal tax|section 26e|sec 26e|who pays.*dues|pending dues)\b', lower))
    is_drt_or_due_diligence = bool(re.search(r'\b(section 17|sec 17|stay order|drt stay|borrower stay|section 13\(8\)|sec 13\(8\)|right of redemption|redeem|celir|bafna|index 2|index-ii|garvi|title search|due diligence checklist)\b', lower))
    is_safety_risk_advisory = bool(re.search(r'\b(is it safe|are auction.*safe|safe to buy|risks? of|what are the risks|is bank auction safe|pros and cons|should i buy physical or symbolic)\b', lower))

    # Implicit Buyer Persona & Goal Detection ("for family", "for parents", "peaceful", "no legal headache", "self use", "rental income")
    implicit_family_peaceful = not is_safety_risk_advisory and bool(re.search(
        r'\b(for\s+(?:my\s+)?(?:family|parents|mother|father|living|self\s*use|end\s*use)|self[\s\-]?use|end[\s\-]?use|peaceful\s+(?:area|locality|place)|no\s+(?:legal\s+)?(?:headache|issue|problem|risk|tension|court)|without\s+(?:any\s+)?(?:headache|problem|risk|delay)|ready\s+to\s+move)\b',
        lower
    ))
    implicit_rental_yield = bool(re.search(
        r'\b(for\s+(?:rent|rental|monthly\s+income|passive\s+income|cashflow)|rental\s+income|monthly\s+rent\s+income|good\s+rent|high\s+rental)\b',
        lower
    ))

    # Parse Budget, Area & Auction Timeline Thresholds before EMD question check
    budget = parse_user_budget(lower)
    area_filter = parse_area_filter(lower)
    auction_days = parse_auction_timeline_days(lower)

    # EMD Question vs EMD Budget Filter
    is_emd_question = bool(re.search(r'\b(what is emd|how to submit.*emd|how do i submit.*emd|emd refund|is emd refundable|emd forfeit|earnest money|10%\s*emd\s*guide|how much emd)\b', lower)) and not (budget and budget.get('emd_max'))

    is_pure_legal_guide = any([
        is_symbolic_vs_physical, is_bidding_procedure, is_payment_rule,
        is_loan_mortgage_question, is_jantri_tax, is_encumbrance_dues,
        is_drt_or_due_diligence, is_emd_question, is_safety_risk_advisory
    ])

    # Positive Possession Intent (respecting negative modifiers, implicit family/peaceful persona, and pure legal questions)
    if negates_symbolic or implicit_family_peaceful:
        wants_physical = True
        wants_symbolic = False
    elif negates_physical:
        wants_symbolic = True
        wants_physical = False
    else:
        wants_symbolic = not is_symbolic_vs_physical and (
            bool(re.search(r'\b(?:symb|simb|paper\s*possession|tenant|occupant)\w*', lower)) or
            bool(re.search(r'(?:सांकेतिक|प्रतीकात्मक)', lower)) or
            any(k in lower for k in ['symbolc', 'symbolic', 'symblc', 'simbolic', 'symoblic', 'symbloic', 'symboic', 'symbolik', 'simbolik', 'symbollic'])
        )
        wants_physical = not is_symbolic_vs_physical and not wants_symbolic and (
            bool(re.search(r'\b(?:phys|phis|phic|pysi|fysi|direct\s*possession|vacant|keys|key\s*in\s*hand|keys\s*in\s*hand|ready\s*kabja|ready\s*kabza|physical\s*kabja|seedha\s*kabja|immediate\s*possession|ready\s*possession|zero\s*eviction|safest|safe\s*property)\w*', lower)) or
            bool(re.search(r'(?:भौतिक|सीधा\s*कब्जा|बैंक\s*कब्जा|चाबी)', lower)) or
            any(k in lower for k in ['physicl', 'physcal', 'phisical', 'physical', 'phicical', 'pysical', 'phiscal'])
        )

    # Multi-BHK Detection ("1BHK", "2 BHK", "2BHK or 3BHK", "4-BHK")
    bhk_matches = re.findall(r'\b([1-5])\s*-?\s*bhk\b', lower)
    detected_bhks = list(dict.fromkeys([f"{b}BHK" for b in bhk_matches]))

    # Category Exclusions ("exclude industrial", "not commercial", "without land", or implicit family/peaceful goal)
    excluded_categories = []
    if re.search(r'\b(?:exclude|excluding|not|no|without|except|avoid)\s+(?:any\s+)?(?:industrial|sheds?|factories|godowns?)\b', lower) or implicit_family_peaceful:
        excluded_categories.append('Industrial')
    if re.search(r'\b(?:exclude|excluding|not|no|without|except|avoid)\s+(?:any\s+)?(?:commercial|shops?|offices?|retail)\b', lower):
        excluded_categories.append('Commercial')
    if re.search(r'\b(?:exclude|excluding|not|no|without|except|avoid)\s+(?:any\s+)?(?:land|plots?|agricultural)\b', lower):
        excluded_categories.append('Land')
    if re.search(r'\b(?:exclude|excluding|not|no|without|except|avoid)\s+(?:any\s+)?(?:residential|flats?|apartments?|houses?)\b', lower):
        excluded_categories.append('Residential')

    # Positive Category Detection (excluding negated categories)
    cleaned_for_cat = re.sub(
        r'\b(?:exclude|excluding|not|no|without|except|avoid)\s+(?:any\s+)?(?:industrial|sheds?|factories|commercial|shops?|offices?|land|plots?|residential|flats?|apartments?)\b',
        '',
        lower
    )
    wants_residential = bool(detected_bhks) or implicit_family_peaceful or any(w in cleaned_for_cat for w in ['flat', 'flats', 'apartment', 'apartments', 'residential', 'house', 'houses', 'bhk', 'villa', 'bungalow', 'penthouse', 'tenement', 'resdential', 'aprtment', 'makan', 'ghar', 'फ्लैट', 'मकान', 'घर', 'आवासीय'])
    wants_commercial = any(w in cleaned_for_cat for w in ['commercial', 'office', 'offices', 'shop', 'shops', 'retail', 'showroom', 'cellar', 'comercial', 'dukan', 'dukaan', 'दुकान', 'व्यावसायिक', 'कमर्शियल', 'ऑफिस'])
    wants_industrial = any(w in cleaned_for_cat for w in ['industrial', 'shed', 'sheds', 'factory', 'godown', 'warehouse', 'gidc', 'indusrtial', 'karkhana', 'औद्योगिक', 'इंडस्ट्रियल', 'फैक्ट्री', 'कारखाना', 'शेड'])
    wants_plot = any(w in cleaned_for_cat for w in ['land', 'plot', 'plots', 'open plot', 'na land', 'agricultural', 'zameen', 'jamin', 'जमीन', 'प्लॉट', 'भूखंड', 'खेती'])

    wanted_categories = []
    if wants_residential and 'Residential' not in excluded_categories:
        wanted_categories.append('Residential')
    if wants_commercial and 'Commercial' not in excluded_categories:
        wanted_categories.append('Commercial')
    if wants_industrial and 'Industrial' not in excluded_categories:
        wanted_categories.append('Industrial')
    if wants_plot and 'Land' not in excluded_categories:
        wanted_categories.append('Land')

    # Multi-Locality, Landmark Corridor, Out-of-Coverage City & Multi-Bank Detection
    detected_localities, locality_typos = detect_localities_multi(lower)
    detected_outside_cities = detect_outside_cities(lower)
    detected_banks = detect_banks_multi(lower)
    landmark_locs, landmark_label = detect_landmark_localities(lower)
    if landmark_locs:
        for l_loc in landmark_locs:
            if l_loc not in detected_localities:
                detected_localities.append(l_loc)
    if not detected_localities and not detected_outside_cities and not detected_banks:
        detected_localities = extract_dynamic_locality(lower)

    # Specific Auction IDs, Bank Property Codes (e.g. BARB..., SBIN...), or Pincodes (3800xx)
    explicit_ids = re.findall(r'(?:#|auction\s*(?:id|no)?\s*:?\s*|property\s*(?:id|no)?\s*:?\s*)(\d{5,7})\b', lower)
    bare_ids = []
    detected_pincode = None
    for m in re.finditer(r'\b(\d{5,7})\b', lower):
        candidate_id = m.group(1)
        if Property.objects.filter(auction_id=candidate_id).exists():
            bare_ids.append(candidate_id)
        elif len(candidate_id) == 6 and candidate_id.startswith('38') and Property.objects.filter(pincode=candidate_id).exists():
            detected_pincode = candidate_id
    for token in re.findall(r'\b([a-z0-9]{8,28})\b', lower):
        if any(c.isalpha() for c in token):
            code_hit = Property.objects.filter(Q(bank_property_code__iexact=token) | Q(loan_customer_id__iexact=token)).first()
            if code_hit:
                bare_ids.append(str(code_hit.auction_id))
    requested_ids = list(dict.fromkeys(explicit_ids + bare_ids))

    # Guardrail 1: Out-of-Coverage City Query ("vadodara property", "flat in surat", "property in baroda", "mumbai auction")
    is_out_of_coverage_city_query = bool(detected_outside_cities) and not detected_localities and not requested_ids

    # Guardrail 2: Unrealistic / Impossible Budget or Feature ("flat in 500 rupees", "free property", "50 BHK palace", "pay after 10 years")
    is_unrealistic_request = not is_out_of_coverage_city_query and (
        bool(budget and budget.get('is_unrealistic_low')) or
        bool(re.search(
            r'\b([1-9]\d\s*bhk|100\s*bhk|palace|castle|taj\s*mahal|burj\s*khalifa|helicopter|helipad|private\s+island|0%\s*interest|zero\s+down\s*payment|no\s+down\s*payment|without\s+money|bina\s+paise|pay\s+after\s+\d+\s+years?|100%\s+loan)\b',
            lower
        ))
    )

    # Guardrail 3: Off-Topic / Movable Asset / Random Stupid Question ("car auction", "gold auction", "weather", "cricket", "tell me a joke", "asdfghjkl")
    has_explicit_off_topic = bool(re.search(
        r'\b(car\s+auction|cars?\s+in\s+auction|buy\s+a\s+car|bike\s+auction|tractor\s+auction|truck\s+auction|vehicle\s+auction|gold\s+auction|jewell?ery\s+auction|laptop|iphone|mobile\s+phone|scrap\s+auction|weather|cricket|ipl|world\s+cup|virat|rohit|modi|politics|election|movie|bollywood|recipe|biryani|pizza|burger|pasta|cook|doctor|medicine|bitcoin|crypto|stock\s+market|nifty|sensex|tell\s+me\s+a\s+joke|joke|sing\s+a\s+song|poem|story|girlfriend|boyfriend|marry\s+me|love\s+you|prime\s+minister|president|capital\s+of|alien|moon|mars|homework|write\s+python)\b',
        lower
    ))
    has_domain_word = bool(re.search(
        r'\b(property|properties|auction|auctions|flat|flats|house|makan|plot|plots|land|zameen|shop|dukan|office|commercial|industrial|shed|bungalow|villa|tenement|bhk|physical|symbolic|kabja|possession|tenant|litigation|dispute|court|vacant|ready|keys|bank|sarfaesi|emd|reserve|price|lakh|crore|budget|loan|tax|stamp|duty|jantri|tds|drt|stay|notice|boundary|area|sqft|sq|yard|meter|roi|rent|yield|discount|cheapest|expensive|buy|invest|prefer|recommend|suggest|compare|dossier|inquiry|officer|borrower|ahmedabad|gujarat|hi|hello|hey|namaste|help|thanks|thank|ok|okay|good|great|bye|first|second|third|more|other|these|those|which|where|how|what)\b',
        lower
    )) or bool(re.search(r'[\u0900-\u097F]', lower)) or bool(
        detected_localities or detected_outside_cities or detected_banks or requested_ids or
        detected_pincode or budget or area_filter or wants_physical or wants_symbolic or
        wants_loan_eligible_props or wants_re_auction or detected_bhks or wanted_categories or excluded_categories
    )
    is_off_topic_or_random = not is_out_of_coverage_city_query and not is_unrealistic_request and (
        has_explicit_off_topic or (not has_domain_word and len(lower.strip()) >= 2)
    )

    # Area-vs-Area Head-to-Head Comparison ("compare paldi and nikol", "is nikol better than vatva", "paldi vs chandkheda")
    is_area_comparison_query = len(detected_localities) == 2 and not requested_ids and bool(re.search(
        r'\b(vs\.?|versus|compare|comparison|better|between|which\s+(?:area|place|locality|one)\s+is\s+(?:better|best|good))\b',
        lower
    ))

    # 2B. Conversational, Catalog-Meta & Strategic Advisory Intents:
    # 0) Cautionary / Negative Location or Property Avoidance Advisory ("in which area i should not buy property", "where should i not buy", "which area to avoid", "worst area", "what to avoid")
    is_avoid_or_risk_area_advisory = not requested_ids and not negates_symbolic and not negates_physical and not excluded_categories and (
        bool(re.search(
            r'\b(should(?:\s+i|\s+we|\s+one|\s+you)?\s+not\s+(?:buy|invest|purchase|go|choose|pick|take)|(?:i|we|you)\s+should(?:\s+not|n\'?t)\s+(?:buy|invest|purchase|go|choose|pick|take)|shouldn\'?t\s+(?:i\s+|we\s+)?(?:buy|invest|purchase|go|choose|pick)|not\s+to\s+(?:buy|invest|purchase)|(?:area|areas|place|places|locality|localities|property|properties)\s+(?:not\s+to|to\s+avoid)|avoid\s+(?:buying|investing|area|areas|property|properties)|(?:worst|bad|risky|unsafe|dangerous)\s+(?:area|areas|place|places|locality|localities|location|property|properties)|what\s+to\s+avoid|which\s+.*?\bto\s+avoid|where\s+.*?\bnot\s+(?:to\s+)?(?:buy|invest)|mistakes?\s+to\s+avoid|red\s+flags?|buyer\s+traps?|kaha\s+(?:pe\s+|par\s+)?(?:property\s+|flat\s+|makan\s+)?nahi\s+(?:lena|kharidna)|konsa\s+area\s+avoid)\b',
            lower
        ))
    )

    # 1) Area / Locality Coverage Discovery ("in which area you have property", "which areas do you cover", "where do you have properties", "list all areas")
    is_area_coverage_query = not detected_localities and not requested_ids and not is_avoid_or_risk_area_advisory and (
        bool(re.search(
            r'\b(in\s+which\s+(?:area|areas|locality|localities|location|locations|place|places|part|zone)\s+(?:do\s+)?(?:you|we|u)\s+have|which\s+(?:area|areas|locality|localities|location|locations)\s+(?:do\s+)?(?:you|we|u)\s+(?:have|cover)|(?:where|which\s+areas?|which\s+locations?|which\s+localities)\s+(?:are|is)\s+(?:the\s+|your\s+)?(?:property|properties|auctions?|flats?)|where\s+(?:do\s+)?(?:you|we)\s+have\s+(?:property|properties|auctions?)|(?:list|show|tell)\s+(?:me\s+)?(?:all\s+)?(?:the\s+)?(?:areas|localities|locations|micro[\s\-]?markets)|available\s+(?:areas|localities|locations)|konse\s+area|kaha\s+kaha)\b',
            lower
        )) or (
            bool(re.search(r'\b(which|what)\s+(?:area|areas|locality|localities|location|locations)\b', lower)) and
            not bool(re.search(r'\b(should|shouldn|not|avoid|buy|invest|purchase|best|better|worst|bad|good|safe|risk|risky|prefer|recommend|suggest|why)\b', lower))
        )
    )

    # 2) Bank / Institution Coverage Discovery ("which banks do you have", "in which bank you have property", "list all banks")
    is_bank_coverage_query = not detected_banks and not requested_ids and not is_avoid_or_risk_area_advisory and bool(re.search(
        r'\b((?:which|what)\s+banks?\b|(?:list|show|all)\s+(?:the\s+)?banks?\b|from\s+which\s+banks?|in\s+which\s+banks?|konse\s+bank)\b',
        lower
    ))

    # 3) Catalog Inventory / Count / Category / Price Range Summary ("how many properties do you have", "give me count", "what types of properties", "what is the price range")
    is_inventory_summary_query = not requested_ids and not is_avoid_or_risk_area_advisory and bool(re.search(
        r'\b(how\s+many\s+(?:property|properties|auctions?|flats?|plots?|offices?|shops?|physical|symbolic|in\b|do\s+you|you\s+have)|(?:give|tell|show|what\s+is)\s+(?:me\s+)?(?:the\s+)?count\b|count\s+of\s+(?:property|properties|flats?|auctions?)|total\s+(?:number|count)\s+of|total\s+(?:property|properties|auctions?)|what\s+(?:types?|kinds?|categories)\s+of\s+(?:property|properties)|what\s+is\s+the\s+(?:price\s+range|starting\s+price|minimum\s+price\s+and\s+maximum)|kitne\s+(?:property|properties|flats?|makan)|total\s+kitne|ketla\s+(?:property|makan))\b',
        lower
    ))

    # 4) Strategic Location / Investment Advisory ("in which place i should buy property", "where should i buy", "best area to invest")
    is_location_advisory = not detected_localities and not requested_ids and not is_area_coverage_query and not is_avoid_or_risk_area_advisory and bool(re.search(
        r'\b(which\s+(?:place|area|locality|location|micro[\s\-]?market|part|zone)|where\s+(?:should|to|can)\s+(?:i|we)\s+(?:buy|invest|purchase)|best\s+(?:place|area|locality|location)\s+(?:to|for|in)|suggest\s+(?:a\s+)?(?:place|area|locality|location)|good\s+(?:place|area|locality)\s+to\s+buy|kaha\s+(?:pe\s+|par\s+)?(?:property\s+|flat\s+|makan\s+)?(?:lena|kharidna)\s+chahiye|konsa\s+area\s+(?:best|acha|sahi)\s+hai)\b',
        lower
    ))

    # 5) CIO Single-Property Conviction / Preference ("whcih property you will prefere give me one", "which one should i buy", "pick the best one")
    is_preference_conviction = not is_location_advisory and not is_avoid_or_risk_area_advisory and not is_area_coverage_query and not is_bank_coverage_query and not is_area_comparison_query and not requested_ids and (
        bool(re.search(
            r'\b(which\s+(?:property|one|flat|asset|option)\s+(?:you|do\s+you|will\s+you|would\s+you|should\s+i)\s+(?:prefer|recommend|suggest|buy|choose|pick|like)|(?:you|will\s+you|would\s+you)\s+prefer|which\s+(?:one|property)\s+is\s+(?:best|better|number\s+1)|pick\s+(?:the\s+)?best\s+one|give\s+me\s+(?:your\s+)?(?:best|top)\s+one|if\s+you\s+(?:had\s+to\s+buy|were\s+buying))\b',
            lower
        )) or (
            requested_count == 1 and bool(re.search(r'\b(prefer|best|recommend|suggest|choose|pick|top|which)\b', lower))
        )
    )
    if is_preference_conviction and not requested_count:
        requested_count = 1

    # Specialized R&D Intents: ROI/Yield, Officer Inquiry Draft, Notice OCR
    is_roi_query = bool(re.search(r'\b(roi|rental yield|rent|return on investment|appreciation|profit|flip|equity|market value|discount|valuation matrix)\b', lower))
    is_draft_inquiry = bool(re.search(r'\b(draft|whatsapp|email|letter|inquiry|contact officer|ask officer|write to bank)\b', lower))
    is_notice_ocr = bool(re.search(r'\b(boundary|boundaries|survey no|final plot|fp no|tps|cadastral|ocr)\b', lower)) and not area_filter

    # Multi-Turn Reference Resolution:
    # A) "Compare these two" / "compare top 2" / "compare both"
    if not requested_ids and len(prev_auction_ids) >= 2 and bool(re.search(r'\b(compare\s+(?:these|them|both|the\s+two|top\s+2|first\s+two|first\s+2)|difference\s+between\s+(?:these|them|both|the\s+two))\b', lower)):
        requested_ids = prev_auction_ids[:2]

    # B) Single-item reference ("first one", "second one", "this property", "when is its auction", "who is the borrower for this")
    has_new_search_filters = bool(detected_localities or detected_banks or budget or area_filter or wanted_categories or wants_symbolic or wants_physical)
    is_followup_reference = bool(re.search(r'\b(this property|that property|the first one|first property|second one|third one|for it|its cost|its payment|contact for this|its roi|its rent|its boundary|its area|its auction|its officer|its borrower)\b', lower))
    if not requested_ids and not is_preference_conviction and prev_auction_ids and (is_followup_reference or ((is_draft_inquiry or is_notice_ocr) and not has_new_search_filters)):
        if 'second' in lower and len(prev_auction_ids) > 1:
            requested_ids = [prev_auction_ids[1]]
        elif 'third' in lower and len(prev_auction_ids) > 2:
            requested_ids = [prev_auction_ids[2]]
        else:
            requested_ids = [prev_auction_ids[0]]

    # Superlative & Sort Intent Detection
    sort_cheapest = bool(re.search(r'\b(cheapest|lowest price|lowest reserve|minimum price|least expensive|lowest emd|sabse sasta)\b', lower))
    sort_expensive = bool(re.search(r'\b(most expensive|highest price|highest reserve)\b', lower))
    sort_discount = bool(re.search(r'\b(highest discount|maximum discount|most discounted|steepest discount|biggest discount|best discount|deepest discount)\b', lower))
    sort_roi = implicit_rental_yield or bool(re.search(r'\b(highest roi|best roi|highest yield|highest rental|best investment|top rated|highest score|best score)\b', lower))
    sort_largest_area = bool(re.search(r'\b(largest area|biggest plot|biggest flat|largest flat|maximum area|largest property|biggest property)\b', lower))

    # C) Restrict to previous turn's shortlisted cards ("among these", "out of these", "from these")
    restrict_to_prev_pool = bool(prev_auction_ids) and not requested_ids and bool(re.search(
        r'\b(?:among|out\s+of|from|in)\s+(?:these|them|those)\b|\b(?:which\s+(?:one\s+)?of\s+(?:these|them|those))\b',
        lower
    ))
    if restrict_to_prev_pool and any([sort_cheapest, sort_expensive, sort_discount, sort_roi, sort_largest_area]) and not requested_count:
        requested_count = 1

    # D) "Show me more / other options / different ones / next 3" (Pagination & Exclusion of Already-Shown Cards)
    wants_more_or_different = bool(prev_auction_ids) and not requested_ids and not restrict_to_prev_pool and bool(re.search(
        r'\b(show\s+(?:me\s+)?more|more\s+(?:options?|properties|flats?|listings?)|other\s+(?:options?|properties|flats?|ones?)|any\s+other|something\s+else|different\s+(?:ones?|properties|options?)|next\s+(?:one|two|three|[1-5]|ones?|batch|properties)|what\s+else\s+do\s+you\s+have)\b',
        lower
    ))

    is_greeting = bool(re.search(r'^(hi|hello|hey|namaste|greetings|help|who are you|what can you do)\b|^\?+$', lower))
    is_conversational_ack = bool(re.search(r'^(thanks|thank you|thx|ok|okay|got it|good|great|nice|awesome|cool|bye|goodbye|understood)\b', lower))

    # Carry over context filters on multi-turn refinement ("what about under 25L", "only in vatva", "show me more")
    is_refinement = wants_more_or_different or bool(re.search(r'\b(those|them|these|instead|only\s+under|what\s+about\s+under|what\s+if\s+budget|filter|in\s+that|from\s+that)\b', lower))
    if is_refinement and prev_user_queries:
        last_q = prev_user_queries[0]
        if not (wants_symbolic or wants_physical):
            if re.search(r'\b(?:symb|simb)', last_q):
                wants_symbolic = True
            elif re.search(r'\b(?:phys|phis|family|peaceful)', last_q):
                wants_physical = True
        if not detected_localities:
            prev_locs, _ = detect_localities_multi(last_q)
            if prev_locs:
                detected_localities = prev_locs
        if not wanted_categories:
            if any(w in last_q for w in ['flat', 'flats', 'apartment', 'residential', 'bhk', 'house', 'makan']):
                wanted_categories = ['Residential']
            elif any(w in last_q for w in ['commercial', 'shop', 'office', 'dukan']):
                wanted_categories = ['Commercial']
        if not budget and wants_more_or_different:
            prev_bud = parse_user_budget(last_q)
            if prev_bud:
                budget = prev_bud

    # Detect Budget-Only Consultation ("i have 40 lakhs", "my budget is 50 lakhs what should i buy", "i want to invest 30 lakhs")
    explicit_list_verb = bool(re.search(r'\b(show|list|give|find|display|search|properties|flats?|shops?|offices?|plots?|makan|dukan)\b', lower))
    is_budget_or_goal_consultation = bool(budget) and not explicit_list_verb and not is_pure_legal_guide and not is_refinement and not any([
        wants_symbolic, wants_physical, detected_bhks, wanted_categories, detected_localities,
        detected_banks, requested_ids, requested_count, is_preference_conviction
    ]) and bool(re.search(r'\b(i\s+have|i\s+hv|my\s+budget|what\s+should\s+i|where\s+should\s+i|how\s+to\s+invest|want\s+to\s+invest|can\s+i\s+get|suggest|advice|advise)\b', lower))

    # Determine if user actually specified any concrete property search filter or explicit listing request
    has_any_search_filter = any([
        wants_symbolic, wants_physical, wants_loan_eligible_props, wants_re_auction, detected_pincode,
        detected_bhks, wanted_categories, excluded_categories, (auction_days is not None),
        detected_localities, detected_banks, (budget and not is_budget_or_goal_consultation), area_filter, requested_ids, requested_count,
        sort_cheapest, sort_expensive, sort_discount, sort_roi, sort_largest_area, is_roi_query, is_draft_inquiry,
        is_notice_ocr, is_preference_conviction, wants_more_or_different, restrict_to_prev_pool
    ])
    is_unfiltered_open_query = (not has_any_search_filter or is_budget_or_goal_consultation) and not any([
        is_out_of_coverage_city_query, is_unrealistic_request, is_off_topic_or_random,
        is_pure_legal_guide, is_avoid_or_risk_area_advisory, is_area_coverage_query, is_bank_coverage_query,
        is_inventory_summary_query, is_location_advisory, is_area_comparison_query, is_greeting, is_conversational_ack
    ])

    # Stage 1 Trained LLM Semantic NLU Fallback: If deterministic parsing left the query as unfiltered/ambiguous
    # (or if FORCE_LIVE_GEMINI_NLU=1), invoke our Few-Shot Trained Gemini NLU Router before querying the DB!
    llm_nlu_data = None
    if (is_unfiltered_open_query and not is_budget_or_goal_consultation) or os.environ.get('FORCE_LIVE_GEMINI_NLU') == '1':
        llm_nlu_data = query_gemini_semantic_nlu(query, history)
        if isinstance(llm_nlu_data, dict):
            nlu_locs = [str(l).strip().lower() for l in (llm_nlu_data.get('ahmedabad_localities') or []) if str(l).strip()]
            if nlu_locs and not detected_localities:
                detected_localities = nlu_locs
            nlu_city = str(llm_nlu_data.get('outside_city') or '').strip()
            if nlu_city and not detected_outside_cities and not detected_localities:
                detected_outside_cities = [{'label': nlu_city, 'matched_term': nlu_city, 'corridor_hint': 'our **Prime West & East Ahmedabad Corridors** (*Paldi, Navrangpura, Bopal, Nikol, Naroda, Maninagar*)'}]
                is_out_of_coverage_city_query = True
            nlu_pos = str(llm_nlu_data.get('possession') or '').upper()
            if nlu_pos == 'PHYSICAL' and not (wants_physical or wants_symbolic):
                wants_physical = True
            elif nlu_pos == 'SYMBOLIC' and not (wants_physical or wants_symbolic):
                wants_symbolic = True
            nlu_cats = [str(c).title() for c in (llm_nlu_data.get('categories') or []) if str(c).title() in ('Residential', 'Commercial', 'Industrial', 'Land')]
            if nlu_cats and not wanted_categories:
                wanted_categories = nlu_cats
            nlu_cnt = int(llm_nlu_data.get('requested_count') or 0)
            if nlu_cnt > 0 and not requested_count:
                requested_count = nlu_cnt
            nlu_intent = str(llm_nlu_data.get('intent') or '').upper()
            if nlu_intent == 'COUNT_QUERY':
                is_inventory_summary_query = True
            elif nlu_intent == 'AREA_COVERAGE_META':
                is_area_coverage_query = True
            elif nlu_intent == 'BANK_COVERAGE_META':
                is_bank_coverage_query = True
            elif nlu_intent == 'AVOID_RISK_ADVISORY':
                is_avoid_or_risk_area_advisory = True
            elif nlu_intent == 'LOCATION_ADVISORY':
                is_location_advisory = True
            elif nlu_intent == 'CONVICTION_PICK':
                is_preference_conviction = True
                if not requested_count:
                    requested_count = 1
            elif nlu_intent == 'UNREALISTIC_BUDGET':
                is_unrealistic_request = True
            elif nlu_intent == 'OFF_TOPIC':
                is_off_topic_or_random = True

            has_any_search_filter = any([
                wants_symbolic, wants_physical, wants_loan_eligible_props, wants_re_auction, detected_pincode,
                detected_bhks, wanted_categories, excluded_categories,
                detected_localities, detected_banks, (budget and not is_budget_or_goal_consultation), area_filter, requested_ids, requested_count,
                sort_cheapest, sort_expensive, sort_discount, sort_roi, sort_largest_area, is_roi_query, is_draft_inquiry,
                is_notice_ocr, is_preference_conviction, wants_more_or_different, restrict_to_prev_pool
            ])
            is_unfiltered_open_query = (not has_any_search_filter or is_budget_or_goal_consultation) and not any([
                is_out_of_coverage_city_query, is_unrealistic_request, is_off_topic_or_random,
                is_pure_legal_guide, is_avoid_or_risk_area_advisory, is_area_coverage_query, is_bank_coverage_query,
                is_inventory_summary_query, is_location_advisory, is_area_comparison_query, is_greeting, is_conversational_ack
            ])

    # 3. Build Rich Multi-Step Analytical Chain-of-Thought (CoT) Thinking Steps
    thinking_steps = [f'🔍 Step 1 — Query & Linguistic Analysis: "{query}"']

    if typo_corrections:
        corr_str = ", ".join([f'"{raw}" → "{corr}"' for raw, corr in typo_corrections])
        thinking_steps.append(f'• Typo & Fuzzy Normalization: Auto-corrected {corr_str}.')
    for raw_w, corr_loc in locality_typos:
        thinking_steps.append(f'• Fuzzy Locality Match: Corrected "{raw_w}" -> Micro-market "{corr_loc.title()}".')
    if implicit_family_peaceful:
        thinking_steps.append('• Implicit Buyer Goal: Detected Family / Self-Use / Risk-Free Intent → Enforcing Physical Possession (keys in bank custody) & excluding heavy industrial zones.')
    if implicit_rental_yield:
        thinking_steps.append('• Implicit Buyer Goal: Detected Rental Cashflow / Yield Intent → Prioritizing high rental yield & 3-year ROI.')

    if is_out_of_coverage_city_query:
        thinking_steps.append(f'• Step 2 — Intent Classification: OUT-OF-COVERAGE GEOGRAPHY QUERY (User asked for {", ".join(c["label"] for c in detected_outside_cities)} — verifying catalog geography: 0 properties outside Ahmedabad; 52 properties in Ahmedabad).')
    elif is_unrealistic_request:
        thinking_steps.append('• Step 2 — Intent Classification: UNREALISTIC BUDGET / CONSTRAINT VALIDATION (Checking requested budget/terms against statutory SARFAESI reserve price floor & rules — 0 matching properties).')
    elif is_off_topic_or_random:
        thinking_steps.append('• Step 2 — Intent Classification: OFF-TOPIC / NON-REAL-ESTATE QUERY GUARDRAIL (Declining unrelated/movable asset request & steering back to Ahmedabad SARFAESI real estate — 0 property cards).')
    elif is_avoid_or_risk_area_advisory:
        thinking_steps.append('• Step 2 — Intent Classification: CAUTIONARY / RISK & AVOIDANCE ADVISORY (Analyzing which areas, possession types & legal traps to avoid in Ahmedabad bank auctions — 0 unsolicited property cards).')
    elif is_area_comparison_query:
        thinking_steps.append(f'• Step 2 — Intent Classification: MICRO-MARKET HEAD-TO-HEAD COMPARISON ({detected_localities[0].title()} vs. {detected_localities[1].title()} grounded in live DB stats).')
    elif is_area_coverage_query:
        thinking_steps.append('• Step 2 — Intent Classification: CATALOG AREA COVERAGE QUERY (User asked which areas/localities have properties — aggregating micro-markets with 0 property cards).')
    elif is_bank_coverage_query:
        thinking_steps.append('• Step 2 — Intent Classification: CATALOG BANK COVERAGE QUERY (User asked which lending banks have properties — aggregating institutions with 0 property cards).')
    elif is_inventory_summary_query:
        thinking_steps.append('• Step 2 — Intent Classification: CATALOG INVENTORY & COUNT SUMMARY (Summarizing catalog counts, categories & price range with 0 property cards).')
    elif is_location_advisory:
        thinking_steps.append('• Step 2 — Intent Classification: MICRO-MARKET LOCATION ADVISORY (Grouping Ahmedabad into 3 investment corridors by capital appreciation, rental yield & entry price).')
    elif is_preference_conviction:
        ctx_note = f"evaluating shortlisted Auctions #{', #'.join(prev_auction_ids[:3])} from previous turn" if prev_auction_ids else "evaluating full 52-property catalog"
        thinking_steps.append(f'• Step 2 — Intent Classification: CIO SINGLE-ASSET CONVICTION PICK ({ctx_note} to isolate the #1 highest-conviction property).')
    elif is_pure_legal_guide:
        thinking_steps.append('• Step 2 — Intent Classification: SARFAESI STATUTORY / FINANCIAL / RISK ADVISORY (Retrieving Gujarat legal, tax & procedural framework).')
    elif len(requested_ids) >= 2:
        thinking_steps.append(f'• Step 2 — Intent Classification: MULTI-ASSET SIDE-BY-SIDE COMPARISON (#{", #".join(requested_ids[:3])}).')
    elif len(requested_ids) == 1:
        thinking_steps.append(f'• Step 2 — Intent Classification: DEEP ASSET DOSSIER & NOTICE OCR (Auction #{requested_ids[0]}).')
    elif is_unfiltered_open_query or is_conversational_ack or is_greeting:
        thinking_steps.append('• Step 2 — Intent Classification: CONVERSATIONAL CONSULTATION (Checking database feasibility & guiding user on area, budget & possession filters without dumping unsolicited property cards).')
    else:
        thinking_steps.append('• Step 2 — Intent Classification: STRUCTURED PROPERTY DISCOVERY & VALUATION.')

    if requested_count:
        thinking_steps.append(f'• Requested Output Cardinality: User explicitly asked for {requested_count} property result(s) (strictly capping output cards to {requested_count}).')

    if negates_symbolic:
        thinking_steps.append('• Negative Constraint: Excluded Symbolic/Tenant/Litigation -> Enforcing PHYSICAL Possession Only.')
    elif negates_physical:
        thinking_steps.append('• Negative Constraint: Excluded Physical Possession -> Enforcing SYMBOLIC Possession Only.')
    elif wants_symbolic and not is_pure_legal_guide:
        thinking_steps.append('• Step 3 — Possession Filter: SYMBOLIC ONLY (Paper possession under SARFAESI Sec 13(4)). Strictly excluding all Physical possession properties.')
    elif wants_physical and not is_pure_legal_guide:
        thinking_steps.append('• Step 3 — Possession Filter: PHYSICAL ONLY (CMM Sec 14 orders executed, keys in bank custody). Strictly excluding all Symbolic possession properties.')

    if wants_loan_eligible_props:
        thinking_steps.append('• Relational DB Filter: Bank Loan Eligible Only (is_loan_available=True, up to 75% LTV).')
    if wants_re_auction:
        thinking_steps.append('• Relational DB Filter: Repeat / Re-Auction Markdown Assets (re_auction_count >= 2).')
    if detected_pincode:
        thinking_steps.append(f'• Relational DB Pincode Filter: PIN {detected_pincode}.')
    if detected_bhks:
        thinking_steps.append(f'• Configuration Filter: {" OR ".join(detected_bhks)} Residential Unit')
    if wanted_categories:
        thinking_steps.append(f'• Asset Class Filter: {", ".join(wanted_categories)}')
    if excluded_categories:
        thinking_steps.append(f'• Excluded Asset Classes: Strictly excluding {", ".join(excluded_categories)}')
    if area_filter:
        thinking_steps.append(f'• Area Constraint: {area_filter["label"]}')
    if budget:
        thinking_steps.append(f'• Budget Constraint: {budget["label"]}')
    if detected_localities:
        thinking_steps.append(f'• Geographic Micro-Markets: [{", ".join(l.title() for l in detected_localities)}]')
    if detected_banks:
        thinking_steps.append(f'• Lending Institutions: [{", ".join(b["label"] for b in detected_banks)}]')
    if is_roi_query:
        thinking_steps.append('• Valuation Engine: Activated Proptech FMV Discount, Rental Yield & 3-Year ROI Calculator.')
    if is_notice_ocr:
        thinking_steps.append('• Multimodal Notice OCR: Extracting Carpet Area, ₹/sq.ft, TPS/FP Cadastral IDs & 4-Corner Boundaries.')
    if is_draft_inquiry:
        thinking_steps.append('• Legal Communication Engine: Drafting WhatsApp & Formal Authorized Officer Due Diligence Inquiry.')
    if sort_cheapest:
        thinking_steps.append('• Ranking Strategy: Sorted by Reserve Price (Lowest to Highest)')
    elif sort_expensive:
        thinking_steps.append('• Ranking Strategy: Sorted by Reserve Price (Highest to Lowest)')
    elif sort_discount:
        thinking_steps.append('• Ranking Strategy: Sorted by Open Market Valuation Discount % (Highest Discount First)')
    elif sort_roi:
        thinking_steps.append('• Ranking Strategy: Sorted by AI Investment Score & Projected ROI (Highest First)')
    elif sort_largest_area:
        thinking_steps.append('• Ranking Strategy: Sorted by Measured Property Area (Largest Sq.Ft First)')

    # 4. Multi-Constraint QuerySet Filtering
    qs = Property.objects.all()

    if requested_ids:
        qs = qs.filter(auction_id__in=requested_ids)
    elif restrict_to_prev_pool and prev_auction_ids:
        qs = qs.filter(auction_id__in=prev_auction_ids)
        thinking_steps.append(f'• Multi-Turn Pool Restriction: Evaluating strictly within previously shortlisted Auctions #{", #".join(prev_auction_ids)}.')
    elif not is_pure_legal_guide:
        if wants_symbolic:
            qs = qs.exclude(possession_type__icontains='physical')
        elif wants_physical:
            qs = qs.filter(possession_type__icontains='physical')

        if wants_loan_eligible_props:
            qs = qs.filter(is_loan_available=True)

        if wants_re_auction:
            qs = qs.filter(re_auction_count__gte=2)

        if detected_pincode:
            qs = qs.filter(pincode=detected_pincode)

        if excluded_categories:
            for ex_cat in excluded_categories:
                qs = qs.exclude(asset_category__iexact=ex_cat)

        if wanted_categories:
            cat_q = Q()
            for wc in wanted_categories:
                cat_q |= Q(asset_category__iexact=wc)
            qs = qs.filter(cat_q)

        if budget:
            is_exact = budget.get('is_exact_range', False)
            if budget.get('emd_max'):
                qs = qs.filter(Q(emd_amount__lte=Decimal(str(budget['emd_max']))) | Q(reserve_price__lte=Decimal(str(budget['max']))))
            else:
                if budget['max'] != float('inf'):
                    upper_bound = budget['max'] if is_exact else budget['max'] * 1.05
                    qs = qs.filter(reserve_price__lte=Decimal(str(upper_bound)))
                if budget['min'] > 0:
                    lower_bound = budget['min'] if is_exact else budget['min'] * 0.95
                    qs = qs.filter(reserve_price__gte=Decimal(str(lower_bound)))

        if detected_localities:
            loc_q = Q()
            for loc in detected_localities:
                for variant in LOCALITY_SYNONYMS.get(loc, [loc]):
                    loc_q |= Q(title__icontains=variant) | Q(branch__icontains=variant) | Q(description__icontains=variant) | Q(sub_district__icontains=variant)
            qs = qs.filter(loc_q)

        if detected_banks:
            bank_q = Q()
            for b_cfg in detected_banks:
                for term in b_cfg['db_terms']:
                    bank_q |= Q(bank__icontains=term) | Q(title__icontains=term) | Q(description__icontains=term)
            qs = qs.filter(bank_q)

    candidate_props = list(qs)

    if detected_bhks and not requested_ids and not is_pure_legal_guide:
        bhk_filtered = []
        for p in candidate_props:
            ocr = extract_notice_ocr_insights(p)
            text_blob = f"{p.title or ''} {p.property_type or ''} {p.description or ''}".upper()
            explicit_hit = any(
                b in text_blob or b.replace('BHK', ' BHK') in text_blob or b.replace('BHK', '-BHK') in text_blob
                for b in detected_bhks
            )
            inferred_hit = ocr['inferred_bhk'] in detected_bhks
            if explicit_hit or inferred_hit:
                bhk_filtered.append(p)
        candidate_props = bhk_filtered

    if area_filter and not requested_ids and not is_pure_legal_guide:
        area_filtered = []
        for p in candidate_props:
            ocr = extract_notice_ocr_insights(p)
            sqft = ocr.get('sq_ft') or 0
            if sqft >= area_filter['min_sqft'] and sqft <= area_filter['max_sqft']:
                area_filtered.append(p)
        candidate_props = area_filtered

    if auction_days is not None and not requested_ids and not is_pure_legal_guide:
        from datetime import datetime
        now_date = datetime.now().date()
        days_filtered = []
        for p in candidate_props:
            dt = PropertySerializer.parse_auction_datetime(p.auction_date or p.auction_start_date)
            if dt:
                d_diff = (dt.date() - now_date).days
                if 0 <= d_diff <= auction_days:
                    days_filtered.append(p)
        candidate_props = days_filtered

    # Check if user asked for an Ahmedabad locality that has 0 properties anywhere in our 52-property database
    is_zero_match_locality = False
    if detected_localities and not is_area_comparison_query and not is_out_of_coverage_city_query and not is_unrealistic_request and not is_off_topic_or_random and not requested_ids:
        loc_q_any = Q()
        for loc in detected_localities:
            for variant in LOCALITY_SYNONYMS.get(loc, [loc]):
                loc_q_any |= Q(title__icontains=variant) | Q(branch__icontains=variant) | Q(description__icontains=variant) | Q(sub_district__icontains=variant)
        if not Property.objects.filter(loc_q_any).exists():
            is_zero_match_locality = True

    if is_out_of_coverage_city_query or is_unrealistic_request or is_off_topic_or_random or is_zero_match_locality:
        candidate_props = []

    matched_count = len(candidate_props)
    phys_in_matched = sum(1 for p in candidate_props if 'physical' in (p.possession_type or '').lower())
    loan_in_matched = sum(1 for p in candidate_props if getattr(p, 'is_loan_available', False))
    thinking_steps.append(
        f'• Step 4 — Database Evaluation: Found {matched_count} properties satisfying active criteria '
        f'({phys_in_matched} Physical Possession, {matched_count - phys_in_matched} Symbolic, {loan_in_matched} Loan-Eligible).'
    )

    # Apply Sort Order
    if sort_cheapest:
        candidate_props.sort(key=lambda p: (float(p.reserve_price or 0) if float(p.reserve_price or 0) > 0 else float('inf'), -float(p.investment_score or 0)))
    elif sort_expensive:
        candidate_props.sort(key=lambda p: (-float(p.reserve_price or 0), -float(p.investment_score or 0)))
    elif sort_discount:
        candidate_props.sort(key=lambda p: (-float(getattr(p, 'discount_pct', 0) or 0), -float(p.investment_score or 0)))
    elif sort_largest_area:
        candidate_props.sort(key=lambda p: (-extract_notice_ocr_insights(p)['sq_ft'], -float(p.investment_score or 0)))
    elif sort_roi:
        candidate_props.sort(key=lambda p: (-compute_roi_and_yield(p)['roi_num'], -float(p.investment_score or 0)))
    elif requested_ids:
        id_order = {aid: idx for idx, aid in enumerate(requested_ids)}
        candidate_props.sort(key=lambda p: id_order.get(str(p.auction_id), 999))
    else:
        candidate_props.sort(key=lambda p: (-float(p.investment_score or 0), float(p.reserve_price or 0)))

    # Exclude already-shown properties when user asks "show me more" / "other options" / "different ones"
    if wants_more_or_different and prev_auction_ids:
        unseen_props = [p for p in candidate_props if str(p.auction_id) not in set(prev_auction_ids)]
        if unseen_props:
            candidate_props = unseen_props
            thinking_steps.append(f'• Multi-Turn Pagination: Excluded {len(prev_auction_ids)} previously shown property ID(s) (#{", #".join(prev_auction_ids[:3])}) to surface fresh options.')

    limit_count = requested_count if requested_count else 3
    matching_props = candidate_props[:limit_count]

    # 5. Smart Multi-Stage Near-Miss Relaxation & Bottleneck Diagnosis when 0 strict matches
    non_card_meta_intent = any([
        is_out_of_coverage_city_query, is_unrealistic_request, is_off_topic_or_random, is_zero_match_locality,
        is_greeting, is_conversational_ack, is_pure_legal_guide,
        is_avoid_or_risk_area_advisory, is_area_comparison_query, is_area_coverage_query, is_bank_coverage_query,
        is_inventory_summary_query, is_location_advisory, is_unfiltered_open_query
    ])
    relaxed_notice = ""
    if not matching_props and not non_card_meta_intent:
        all_props = list(Property.objects.all())
        if excluded_categories:
            all_props = [p for p in all_props if p.asset_category not in excluded_categories]

        diag_parts = []
        if wants_physical:
            c_pos = sum(1 for p in all_props if 'physical' in (p.possession_type or '').lower())
            diag_parts.append(f"**Physical Possession**: {c_pos} available")
        elif wants_symbolic:
            c_pos = sum(1 for p in all_props if 'physical' not in (p.possession_type or '').lower())
            diag_parts.append(f"**Symbolic Possession**: {c_pos} available")

        if detected_localities:
            loc_matches = [
                p for p in all_props
                if any(
                    v in f"{p.title} {p.branch} {p.description}".lower()
                    for loc in detected_localities for v in LOCALITY_SYNONYMS.get(loc, [loc])
                )
            ]
            if loc_matches:
                min_loc_p = min(float(p.reserve_price or 0) for p in loc_matches)
                diag_parts.append(f"**{', '.join(l.title() for l in detected_localities)}**: {len(loc_matches)} properties (starting at {format_inr(min_loc_p)})")
            else:
                diag_parts.append(f"**{', '.join(l.title() for l in detected_localities)}**: 0 direct listings")

        if detected_banks:
            bank_matches = [
                p for p in all_props
                if any(t in f"{p.bank} {p.title} {p.description}".lower() for b in detected_banks for t in b['db_terms'])
            ]
            diag_parts.append(f"**{', '.join(b['label'] for b in detected_banks)}**: {len(bank_matches)} properties")

        if wanted_categories:
            cat_matches = [p for p in all_props if p.asset_category in wanted_categories]
            diag_parts.append(f"**{'/'.join(wanted_categories)}**: {len(cat_matches)} properties")

        if budget:
            bud_matches = [
                p for p in all_props
                if float(p.reserve_price or 0) >= budget['min'] and float(p.reserve_price or 0) <= budget['max']
            ]
            diag_parts.append(f"**Budget ({budget['label']})**: {len(bud_matches)} properties")

        def near_miss_score(p: Property):
            score = 0.0
            is_phys = 'physical' in (p.possession_type or '').lower()
            if wants_physical and is_phys:
                score += 40.0
            elif wants_symbolic and not is_phys:
                score += 40.0
            elif not (wants_physical or wants_symbolic):
                score += 20.0

            if detected_localities:
                blob = f"{p.title} {p.branch} {p.description}".lower()
                if any(v in blob for loc in detected_localities for v in LOCALITY_SYNONYMS.get(loc, [loc])):
                    score += 35.0

            if detected_banks:
                blob = f"{p.bank} {p.title} {p.description}".lower()
                if any(t in blob for b in detected_banks for t in b['db_terms']):
                    score += 25.0

            if wanted_categories and p.asset_category in wanted_categories:
                score += 20.0

            if budget:
                rp = float(p.reserve_price or 0)
                if rp >= budget['min'] and rp <= budget['max']:
                    score += 25.0
                elif budget['max'] != float('inf') and rp > 0:
                    over_ratio = abs(rp - budget['max']) / max(budget['max'], 1)
                    score += max(0.0, 18.0 - (over_ratio * 15.0))

            score += float(p.investment_score or 0) * 0.5
            return score

        pool = all_props
        if wants_physical:
            phys_pool = [p for p in all_props if 'physical' in (p.possession_type or '').lower()]
            if phys_pool:
                pool = phys_pool
        elif wants_symbolic:
            sym_pool = [p for p in all_props if 'physical' not in (p.possession_type or '').lower()]
            if sym_pool:
                pool = sym_pool

        pool.sort(key=near_miss_score, reverse=True)
        matching_props = pool[:limit_count]
        diag_str = " | ".join(diag_parts) if diag_parts else "Combined multi-filter had 0 exact intersection"
        relaxed_notice = (
            f"\n\n> ℹ️ **Smart Near-Miss Relaxation**: **0 properties** matched all constraints simultaneously "
            f"({diag_str}). Showing the **top {len(matching_props)} closest matching alternatives** below."
        )
        thinking_steps.append(f'• Smart Near-Miss Relaxation: 0 strict intersection ({diag_str}); ranked closest alternatives by multi-constraint similarity.')

    # 6. Deterministic Legal, Catalog-Meta, Advisory, Tax, Financial & Multi-Constraint Response Synthesis
    reply = ""
    followups = []
    skip_llm_override = False
    should_attach_cards = not non_card_meta_intent

    active_filter_pills = []
    if wants_physical:
        active_filter_pills.append("Possession: **Physical Only**")
    elif wants_symbolic:
        active_filter_pills.append("Possession: **Symbolic Only**")
    if wants_loan_eligible_props:
        active_filter_pills.append("Loan Eligibility: **Bank Finance Eligible**")
    if wants_re_auction:
        active_filter_pills.append("Markdown: **Re-Auction Cycle #2+**")
    if detected_banks:
        active_filter_pills.append(f"Bank: **{', '.join(b['label'] for b in detected_banks)}**")
    if detected_localities:
        active_filter_pills.append(f"Locality: **{', '.join(l.title() for l in detected_localities)}**")
    if detected_pincode:
        active_filter_pills.append(f"Pincode: **{detected_pincode}**")
    if detected_bhks:
        active_filter_pills.append(f"Config: **{'/'.join(detected_bhks)}**")
    elif wanted_categories:
        active_filter_pills.append(f"Category: **{'/'.join(wanted_categories)}**")
    if excluded_categories:
        active_filter_pills.append(f"Excluded: **No {', '.join(excluded_categories)}**")
    if budget:
        active_filter_pills.append(f"Budget: **{budget['label']}**")
    if area_filter:
        active_filter_pills.append(f"Area: **{area_filter['label']}**")
    if auction_days is not None:
        active_filter_pills.append(f"Timeline: **Auction in Next {auction_days} Days**")
    if requested_count:
        active_filter_pills.append(f"Limit: **Top {requested_count}**")
    if sort_cheapest:
        active_filter_pills.append("Sort: **Lowest Price First**")
    elif sort_expensive:
        active_filter_pills.append("Sort: **Highest Price First**")
    elif sort_discount:
        active_filter_pills.append("Sort: **Highest Market Discount First**")
    elif sort_roi:
        active_filter_pills.append("Sort: **Highest ROI First**")
    elif sort_largest_area:
        active_filter_pills.append("Sort: **Largest Area First**")

    filter_banner = f"**Active Filters**: {' • '.join(active_filter_pills)}\n\n" if active_filter_pills else ""
    filter_desc_plain = ", ".join([re.sub(r'\*+', '', p) for p in active_filter_pills])

    if is_out_of_coverage_city_query:
        all_db_props = list(Property.objects.all())
        reply = build_out_of_coverage_city_response(
            detected_outside_cities,
            all_db_props,
            budget=budget,
            wants_physical=wants_physical,
            wanted_categories=wanted_categories
        )
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Informed user that 0 properties exist in {", ".join(c["label"] for c in detected_outside_cities)} (catalog is 100% Ahmedabad-focused) and recommended closest Ahmedabad corridors (0 property cards attached).')
        followups = [
            'In which area of Ahmedabad do you have property?',
            'Show properties in Maninagar or Vatva',
            'Give me 2 Physical Possession properties in Ahmedabad',
            'Which property will you prefer? Give me one'
        ]

    elif is_unrealistic_request:
        all_db_props = list(Property.objects.all())
        reply = build_unrealistic_budget_or_feature_response(budget, all_db_props, query)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Explained statutory SARFAESI reserve price floor & realistic Ahmedabad entry prices (0 property cards attached).')
        followups = [
            'Show cheapest properties in Ahmedabad',
            'Show flats under 20 Lakhs',
            'How does the 25% + 75% SARFAESI payment schedule work?',
            'Give me 2 Physical Possession properties'
        ]

    elif is_off_topic_or_random:
        all_db_props = list(Property.objects.all())
        reply = build_off_topic_or_stupid_query_response(query, lower, all_db_props)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Politely declined off-topic/movable-asset request and outlined Ahmedabad SARFAESI real estate capabilities (0 property cards attached).')
        followups = [
            'In which area you have property?',
            'Give me 2 Physical Possession properties',
            'Show cheapest properties in Ahmedabad',
            'Which property will you prefer? Give me one'
        ]

    elif is_zero_match_locality:
        all_db_props = list(Property.objects.all())
        reply = build_zero_match_locality_response(
            detected_localities,
            all_db_props,
            is_count_query=is_inventory_summary_query,
            filter_desc=filter_desc_plain
        )
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Reported 0 properties in {", ".join(l.title() for l in detected_localities)} and surfaced closest available Ahmedabad micro-markets with live DB counts (0 property cards attached).')
        followups = [
            'Show properties in Naroda',
            'Show properties in Nikol',
            'In which area do you have properties?',
            'Give me 2 Physical Possession properties'
        ]

    elif is_avoid_or_risk_area_advisory:
        all_db_props = list(Property.objects.all())
        reply = build_avoid_and_risk_area_advisory(all_db_props)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Generated cautionary micro-market & possession risk avoidance matrix (0 unsolicited property cards attached).')
        followups = [
            'In which place should I buy property?',
            'Give me 2 Physical Possession properties',
            'Difference between Symbolic and Physical Possession',
            'Which property will you prefer? Give me one'
        ]

    elif is_area_comparison_query:
        all_db_props = list(Property.objects.all())
        loc_a, loc_b = detected_localities[0], detected_localities[1]
        reply = build_area_vs_area_comparison(loc_a, loc_b, all_db_props)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Generated head-to-head database comparison matrix for {loc_a.title()} vs. {loc_b.title()} (0 unsolicited property cards attached).')
        followups = [
            f'Show properties in {loc_a.title()}',
            f'Show properties in {loc_b.title()}',
            'Give me 2 Physical Possession properties',
            'Which property will you prefer? Give me one'
        ]

    elif is_area_coverage_query:
        pool_for_areas = candidate_props if filter_desc_plain else list(Property.objects.all())
        reply = build_area_coverage_response(pool_for_areas, filter_desc=filter_desc_plain)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Generated Ahmedabad micro-market coverage breakdown across 4 zones (0 unsolicited property cards attached).')
        followups = [
            'Show properties in Paldi',
            'Show properties in Nikol or Naroda',
            'Show properties in Vatva under 25L',
            'Give me 2 Physical Possession properties'
        ]

    elif is_bank_coverage_query:
        pool_for_banks = candidate_props if filter_desc_plain else list(Property.objects.all())
        reply = build_bank_coverage_response(pool_for_banks, filter_desc=filter_desc_plain)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Generated lending bank & institution inventory table (0 unsolicited property cards attached).')
        followups = [
            'Show BoB properties',
            'Show PNB properties',
            'Show Union Bank properties',
            'Give me 2 Physical Possession properties'
        ]

    elif is_inventory_summary_query:
        pool_for_inv = candidate_props if filter_desc_plain else list(Property.objects.all())
        reply = build_inventory_summary_response(pool_for_inv, filter_desc=filter_desc_plain)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Generated live catalog inventory & price range breakdown (0 unsolicited property cards attached).')
        followups = [
            'In which area do you have properties?',
            'Give me 2 Physical Possession properties',
            'Properties between 20L and 50L',
            'Which banks do you have?'
        ]

    elif is_location_advisory:
        all_db_props = list(Property.objects.all())
        reply, corridor_picks = build_location_investment_advisory(all_db_props, budget=budget, wants_physical=wants_physical)
        if requested_count:
            matching_props = corridor_picks[:requested_count]
            should_attach_cards = True
        else:
            should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Generated 3-corridor Ahmedabad investment advisory matrix.')
        followups = [
            'Show properties in Paldi or Bopal',
            'Show properties in Nikol or Naroda',
            'Give me 2 Physical Possession properties',
            'Which property will you prefer? Give me one'
        ]

    elif is_safety_risk_advisory:
        reply = build_safety_and_strategy_advisory()
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Generated SARFAESI safety, risk & Physical vs. Symbolic advisory guide.')
        followups = [
            'Give me 2 Physical Possession properties',
            'Difference between Symbolic and Physical Possession',
            'What happens if borrower files DRT stay?'
        ]

    elif is_preference_conviction and matching_props:
        reply, single_winner_list = build_cio_conviction_pick(candidate_props or matching_props, prev_auction_ids, budget=budget)
        matching_props = single_winner_list[: (requested_count or 1)]
        w_id = matching_props[0].auction_id
        should_attach_cards = True
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Selected #{w_id} as #1 CIO Conviction Pick with head-to-head runner-up comparison ({len(matching_props)} card returned).')
        followups = [
            f"Draft officer inquiry for #{w_id}",
            f"Tell me more about #{w_id}",
            "In which area do you have properties?",
            "Give me 2 Physical Possession properties"
        ]

    elif is_conversational_ack:
        reply = (
            "You're welcome! Whenever you're ready, you can ask me:\n"
            "• **Area & Bank Coverage**: *\"In which area do you have properties?\"* or *\"Which banks do you have?\"*\n"
            "• **Shortlist by Filter**: *\"Give me 2 physical properties\"* or *\"Flats in Nikol under 30L\"*\n"
            "• **Personal Conviction Pick**: *\"Which property will you prefer? Give me one\"*"
        )
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Responded to conversational acknowledgement without attaching property cards.')
        followups = [
            'In which area do you have properties?',
            'Give me 2 Physical Possession properties',
            'Which property will you prefer? Give me one'
        ]

    elif is_unfiltered_open_query:
        all_db_props = list(Property.objects.all())
        reply = build_smart_db_consultation_response(candidate_props, all_db_props, budget=budget, filter_desc=filter_desc_plain)
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Checked database feasibility for user goal/budget and asked targeted clarifying questions (0 unsolicited property cards attached).')
        followups = [
            'Give me 2 Physical Possession properties',
            'In which area do you have properties?',
            'Properties between 20L and 50L',
            'Which property will you prefer? Give me one'
        ]

    elif is_draft_inquiry and matching_props:
        p = matching_props[0]
        matching_props = [p]
        reply = build_officer_inquiry_drafts(p)
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Generated WhatsApp link and formal SARFAESI due diligence email for #{p.auction_id}.')
        followups = [
            f"Tell me more about #{p.auction_id}",
            f"What is the ROI and rental yield for #{p.auction_id}?",
            "Show me properties with Physical Possession"
        ]

    elif is_roi_query and matching_props:
        rows = []
        for p in matching_props:
            roi = compute_roi_and_yield(p)
            ocr = extract_notice_ocr_insights(p)
            rows.append(
                f"| **#{p.auction_id}** ({p.asset_category}) | **{p.price_text}** ({ocr['rate_per_sqft']}) | {roi['est_market_val']} | **{roi['instant_equity']}** ({roi['discount_pct']}) | {roi['monthly_rent']} ({roi['yield_pct']}) | **{roi['three_yr_roi_pct']}** |"
            )
        table_md = (
            "| Auction ID | Reserve Price | Est. Market Value | Instant Equity Gain | Est. Rental Cashflow | 3-Yr Projected Return |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- |\n" +
            "\n".join(rows)
        )
        top = matching_props[0]
        top_roi = compute_roi_and_yield(top)
        reply = (
            f"### 📈 Proptech Valuation, Rental Yield & ROI Matrix\n\n"
            f"{filter_banner}"
            f"Here is the institutional valuation & cashflow breakdown across your top **{len(matching_props)} matched assets**:\n\n"
            f"{table_md}\n\n"
            f"> 💡 **Analyst Takeaway on #{top.auction_id}**: Buying at the Reserve Price of **{top.price_text}** captures an estimated **{top_roi['instant_equity']}** in instant distress equity below prevailing circle/market value ({top_roi['est_market_val']}), plus an estimated rental cashflow of **{top_roi['monthly_rent']}**."
            f"{relaxed_notice}"
        )
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Built Proptech ROI & Rental Yield comparison matrix for {len(matching_props)} asset(s).')
        followups = [
            f"Draft officer inquiry for #{top.auction_id}",
            f"Tell me more about #{top.auction_id}",
            "Properties between 20L and 50L"
        ]

    elif len(requested_ids) >= 2 and len(matching_props) >= 2:
        p1, p2 = matching_props[0], matching_props[1]
        ocr1, ocr2 = extract_notice_ocr_insights(p1), extract_notice_ocr_insights(p2)
        roi1, roi2 = compute_roi_and_yield(p1), compute_roi_and_yield(p2)
        reply = (
            f"### ⚖️ Side-by-Side Auction Comparison: #{p1.auction_id} vs. #{p2.auction_id}\n\n"
            f"| Parameter | **#{p1.auction_id}** | **#{p2.auction_id}** |\n"
            f"| :--- | :--- | :--- |\n"
            f"| **Property** | {p1.title} | {p2.title} |\n"
            f"| **Lending Bank** | {p1.bank} | {p2.bank} |\n"
            f"| **Reserve Price** | **{p1.price_text}** ({ocr1['rate_per_sqft']}) | **{p2.price_text}** ({ocr2['rate_per_sqft']}) |\n"
            f"| **Measured Area** | {ocr1['area_str']} | {ocr2['area_str']} |\n"
            f"| **Est. Market Value** | {roi1['est_market_val']} (+{roi1['instant_equity']}) | {roi2['est_market_val']} (+{roi2['instant_equity']}) |\n"
            f"| **Est. Monthly Rent** | {roi1['monthly_rent']} ({roi1['yield_pct']}) | {roi2['monthly_rent']} ({roi2['yield_pct']}) |\n"
            f"| **25% Day-1 Deposit** | {format_inr(float(p1.reserve_price) * 0.25)} | {format_inr(float(p2.reserve_price) * 0.25)} |\n"
            f"| **Possession Status** | **{p1.possession_type}** | **{p2.possession_type}** |\n"
            f"| **Total Landed Cost** | {p1.total_estimated_cost or p1.price_text} | {p2.total_estimated_cost or p2.price_text} |\n"
            f"| **AI Rating** | **{p1.investment_score}/10** | **{p2.investment_score}/10** |\n"
        )
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Generated side-by-side comparison matrix for #{p1.auction_id} vs #{p2.auction_id}.')
        followups = [
            "Which property will you prefer? Give me one",
            f"Draft officer inquiry for #{p1.auction_id}",
            "Explain the 24-hour 25% payment rule"
        ]

    elif len(requested_ids) == 1 and matching_props:
        p = matching_props[0]
        matching_props = [p]
        rp = float(p.reserve_price or 0)
        emd_10 = format_inr(rp * 0.10) if rp > 0 else p.emd_text
        day1_15 = format_inr(rp * 0.15) if rp > 0 else "15% of Bid"
        day1_total_25 = format_inr(rp * 0.25) if rp > 0 else "25% of Bid"
        day15_75 = format_inr(rp * 0.75) if rp > 0 else "75% of Bid"
        is_phys = 'physical' in p.possession_type.lower()
        ocr = extract_notice_ocr_insights(p)
        roi = compute_roi_and_yield(p)
        dd = p.ai_due_diligence or {}
        adv_list = "\n".join([f"• {a}" for a in dd.get('advantages', ['Verified statutory SARFAESI bank recovery asset.'])])
        dis_list = "\n".join([f"• {d}" for d in dd.get('disadvantages', ['Verify society maintenance dues and AMC municipal taxes prior to bidding.'])])
        bounds_str = " | ".join([f"**{k}**: {v}" for k, v in ocr['boundaries'].items()]) if ocr['boundaries'] else "Verified per Statutory Sale Notice"
        bank_code_str = getattr(p, 'bank_property_code', '') or f"NPA-{p.auction_id}"
        loan_id_str = getattr(p, 'loan_customer_id', '') or 'Verified in Notice'
        loan_elig_str = "✅ Eligible for Same-Bank / Pre-Approved Auction Finance (up to 75% LTV)" if getattr(p, 'is_loan_available', False) else "⚠️ Own-Funds / Bridge Finance Recommended (15-Day SARFAESI Rule 9(4))"
        ao_raw = getattr(p, 'authorised_officer', None)
        if isinstance(ao_raw, dict) and ao_raw:
            ao_str = f"{ao_raw.get('name', 'Authorized Officer')} ({ao_raw.get('mobile') or p.primary_phone})"
        else:
            ao_str = str(ao_raw or p.contact_details or p.primary_phone)
        insp_raw = getattr(p, 'site_inspection', None)
        if isinstance(insp_raw, dict) and insp_raw:
            insp_str = f"{insp_raw.get('windowTimings', 'By Appointment')} ({insp_raw.get('coordinatorName', 'Bank Officer')})"
        else:
            insp_str = str(insp_raw or f"Prior to {getattr(p, 'emd_deadline', '') or 'EMD Cutoff'}")
        guar_list = getattr(p, 'guarantors', None)
        guar_str = ", ".join(str(g) for g in guar_list) if isinstance(guar_list, list) and guar_list else "Per Bank Notice"

        reply = (
            f"### 📋 Comprehensive Property Dossier: Auction #{p.auction_id}\n\n"
            f"**{p.title}**\n\n"
            f"* **Reserve Price**: **{p.price_text}** ({ocr['rate_per_sqft']}) | **Est. Market Value**: **{roi['est_market_val']}**\n"
            f"* **Instant Equity Upside**: **{roi['instant_equity']}** ({roi['discount_pct']} below market) | **Est. Rent**: {roi['monthly_rent']} ({roi['yield_pct']})\n"
            f"* **Lending Bank**: **{p.bank}** ({p.branch}) | **Bank Asset Code**: `{bank_code_str}` (Loan ID: `{loan_id_str}`)\n"
            f"* **Borrower**: **{p.borrower or 'Verified in Notice'}** | **Guarantors**: {guar_str}\n"
            f"* **Auction Date**: **{p.auction_date or 'Live Schedule'}** | **EMD Deadline**: {getattr(p, 'emd_deadline', '') or '24h Prior to Auction'}\n"
            f"* **Authorized Officer**: {ao_str} | **Site Inspection**: {insp_str}\n"
            f"* **Possession Type**: **{p.possession_type}** {'*(Direct Keys in Bank Custody — ₹0 Eviction Cost)*' if is_phys else '*(Symbolic Notice under Sec 13(4) — Requires Sec 14 CMM Handover)*'}\n"
            f"* **Bank Finance Status**: {loan_elig_str}\n\n"
            f"#### 📜 Multimodal Statutory Notice OCR & Cadastral Telemetry\n"
            f"• **Measured Area**: {ocr['area_str']} | **Cadastral Plot**: {ocr['cadastral_str']}\n"
            f"• **4-Corner Boundaries**: {bounds_str}\n\n"
            f"#### 💰 24-Hour SARFAESI Capital Schedule & Outlay\n"
            f"• **Pre-Auction EMD (10%)**: {emd_10} | **Within 24 Hours (+15% = 25%)**: {day1_15} *(Total Day-1: {day1_total_25})*\n"
            f"• **Within 15 Calendar Days (75% Balance)**: {day15_75}\n"
            f"• **Stamp Duty (~4.9%)**: {p.stamp_duty_est or '₹1,50,000'} | **Net Landed Capital**: **{p.total_estimated_cost or p.price_text}**\n\n"
            f"**Key Legal & Micro-Market Advantages:**\n{adv_list}\n\n"
            f"**Critical Risk Points to Verify:**\n{dis_list}"
        )
        skip_llm_override = True
        thinking_steps.append(f'• Step 5 — Synthesis: Compiled full statutory notice OCR, bank code `{bank_code_str}` & financial dossier for #{p.auction_id}.')
        followups = [
            f"Draft officer inquiry for #{p.auction_id}",
            f"What is the ROI and rental yield for #{p.auction_id}?",
            "Show me properties with Physical Possession"
        ]

    elif is_symbolic_vs_physical:
        reply = (
            "### ⚖️ SARFAESI Legal Guide: Physical vs. Symbolic Possession\n\n"
            "Understanding the difference is critical before placing an auction bid:\n\n"
            "| Feature | 🔑 Physical Possession | 📜 Symbolic Possession |\n"
            "| :--- | :--- | :--- |\n"
            "| **Legal Status** | Bank has physical custody of keys via Section 14 CMM court warrant. | Bank has issued 60-day demand & 30-day sale notice on paper under Sec 13(4). |\n"
            "| **Occupancy** | **Vacant**. Zero occupants or tenants. | **Occupied**. Defaulter or tenant may still be inside. |\n"
            "| **Key Handover** | **Immediate** upon 100% balance settlement (within 15 days). | **Delayed** (6 to 18 months until bank files and executes Section 14). |\n"
            "| **Buyer Eviction Cost** | **₹0**. Bank bears all prior takeover expenses. | **₹75,000 - ₹2,00,000+** if litigation or police assistance is delayed. |\n"
            "| **Price Discount** | 15% - 22% below market value. | **25% - 35% below market value** (higher risk premium). |\n\n"
            "💡 **Recommendation**: If you need immediate move-in or rental yield, choose **Physical Possession**. "
            "If you are an experienced investor seeking maximum capital discount and can wait for court handover, **Symbolic Possession** offers steeper discounts."
        )
        skip_llm_override = True
        followups = [
            'Show me properties with Physical Possession',
            'Show me properties with Symbolic Possession',
            'Properties between 20L and 50L'
        ]

    elif is_emd_question:
        reply = (
            "### 💳 10% Earnest Money Deposit (EMD) — Submission, Refund & Forfeiture Guide\n\n"
            "Every SARFAESI / DRT e-auction requires a **10% Earnest Money Deposit (EMD)** prior to the tender deadline:\n\n"
            "| Stage | Statutory Rule & Procedure |\n"
            "| :--- | :--- |\n"
            "| **1. How to Deposit** | Remit **10% of Reserve Price** via NEFT/RTGS/Wallet into the Nodal Account (Baanknet / PSB Alliance / Bank IFSC) along with PAN, Aadhaar, and signed Tender Form before cutoff. |\n"
            "| **2. If You Do Not Win (H2/H3)** | **100% Refundable** without interest within **3 to 7 working days** directly back to your source bank account. |\n"
            "| **3. If You Win (H1 Bidder)** | Your 10% EMD is adjusted into the mandatory **25% Day-1 Deposit** (you pay the remaining **15% within 24 hours** under Rule 9(3)). |\n"
            "| **4. Forfeiture Clause (Rule 9(5))** | If the H1 bidder fails to deposit the 15% top-up within 24 hours, or fails to pay the 75% balance within 15 days, the bank **forfeits the deposit** and re-auctions the asset. |\n"
        )
        skip_llm_override = True
        followups = [
            'Explain the 24-hour 25% payment rule',
            'Show properties with EMD under 2 Lakhs',
            'Show me properties with Physical Possession'
        ]

    elif is_loan_mortgage_question:
        loan_avail_cnt = Property.objects.filter(is_loan_available=True).count()
        reply = (
            "### 🏦 Can You Get a Home Loan / Bank Finance on Auction Properties?\n\n"
            f"**Yes, selectively**—in our live Ahmedabad database, **{loan_avail_cnt} verified Physical Possession properties** currently qualify for same-bank or pre-approved auction finance (`is_loan_available=True`). However, standard retail home loans require careful structuring because of the strict **15-day SARFAESI Rule 9(4) payment timeline**:\n\n"
            "1. **Same-Bank Pre-Approved Auction Loan (Best Option)**: The auctioning bank itself (e.g., BoB, PNB, Union Bank, Canara) already holds the original title chain and legal valuation report, allowing them to sanction a loan to the H1 bidder within 10–15 days.\n"
            "2. **Rule 9(4) Written Extension (Up to 90 Days)**: While 25% (10% EMD + 15%) must be paid from own funds within 24 hours, under **SARFAESI Rule 9(4)** the Authorized Officer can grant a written extension of **up to 3 months (90 days)** to pay the 75% balance—giving your lender time to process a home loan.\n"
            "3. **Physical vs. Symbolic Eligibility**: Banks only fund **Physical Possession** properties where keys and vacant inspection are available. Symbolic possession properties cannot be inspected internally by bank valuers.\n"
            "4. **Bridge Financing / LAP**: Many institutional auction buyers use an Overdraft (OD) or Loan Against Property (LAP) to pay the 75% within 15 days, obtain the registered **Sale Certificate**, and then refinance into a standard low-interest home loan.\n\n"
            f"💬 **Want to see loan-eligible properties?** Ask me *\"Show properties where loan is available\"* to filter our **{loan_avail_cnt} bank-finance eligible properties**."
        )
        skip_llm_override = True
        followups = [
            'Show properties where loan is available',
            'Explain the 24-hour 25% payment rule',
            'Properties between 20L and 50L'
        ]

    elif is_jantri_tax:
        reply = (
            "### 🏛️ Gujarat Stamp Duty, 1% TDS (Sec 194-IA) & Jantri Tax (Sec 56(2)(x)) Guide\n\n"
            "When calculating your **Net Landed Capital** for an Ahmedabad bank auction, account for these 3 statutory tax rules:\n\n"
            "| Tax / Statutory Levy | Rate & Legal Rule in Gujarat |\n"
            "| :--- | :--- |\n"
            "| **1. Gujarat Stamp Duty & Registration** | **4.9% Stamp Duty** + **1.0% Registration Fee** (= **5.9%** total for Male/Joint buyers). **Female Buyers in Gujarat enjoy 0% Registration Fee** (paying only **4.9%** total!). Calculated on the higher of Bid Price or Jantri Rate. |\n"
            "| **2. 1% TDS under Section 194-IA** | Mandatory if the winning bid is **₹50,00,000 (₹50 Lakhs) or above**. The buyer must deduct **1% TDS** from the payment (remitting 99% to the bank and 1% to the Income Tax Dept via **Form 26QB** using the Bank/Borrower PAN) and issue Form 16B. |\n"
            "| **3. Income Tax Section 56(2)(x) (Jantri Gap)** | If the Gujarat Government **Jantri Circle Rate** exceeds your auction purchase price by more than the **10% safe-harbor margin**, the differential can be scrutinized as *'Income from Other Sources'*—though statutory public bank e-auctions have strong appellate precedent as true Fair Market Value. |\n"
        )
        skip_llm_override = True
        followups = [
            'Show me properties with Physical Possession',
            'Explain the 24-hour payment rule',
            'Properties between 20L and 50L'
        ]

    elif is_encumbrance_dues:
        reply = (
            "### 🧾 Statutory Encumbrances: Society Dues, AMC Property Tax & Section 26E Priority\n\n"
            "Bank auctions are conducted on an *'As is where is, As is what is, Whatever there is'* basis under **SARFAESI Rule 8(6)(a)**:\n\n"
            "* **1. SARFAESI Section 26E (Secured Creditor Priority)**: Under Section 26E (registered with CERSAI), the lending bank's mortgage charge has statutory priority over subsequent government/tax claims. However, operational utilities often demand clearance before name transfer.\n"
            "* **2. Ahmedabad Municipal Corporation (AMC) Property Tax**: Always look up the property's **Tenement Number** on the AMC online portal before bidding. Unpaid municipal tax arrears attach to the premises.\n"
            "* **3. Co-operative Housing Society Maintenance Dues**: In Gujarat, societies frequently demand pending maintenance before issuing a Share Certificate transfer NOC. Factor ₹25,000–₹75,000 as a contingency buffer.\n"
            "* **4. Torrent Power Electricity Arrears**: Check the Service Number with Torrent Power Ahmedabad to verify whether the meter is active or disconnected for arrears."
        )
        skip_llm_override = True
        followups = [
            'Show 5-point SARFAESI due diligence checklist',
            'Show me properties with Physical Possession',
            'Explain Gujarat Jantri & 1% TDS rule'
        ]

    elif is_drt_or_due_diligence:
        reply = (
            "### 🛡️ DRT Section 17 Stay, Section 13(8) Redemption & 5-Point Due Diligence\n\n"
            "#### ⚖️ Can the Borrower Cancel the Auction or Reclaim the Property?\n"
            "* **Amended SARFAESI Section 13(8) (*Celir LLP vs. Bafna Motors*, Supreme Court)**: Once the bank publishes the **Statutory E-Auction Sale Notice**, the defaulting borrower's **Right of Redemption is legally extinguished**. The borrower cannot simply walk in after auction publication and pay dues to cancel your bid.\n"
            "* **DRT Section 17 Securitization Application (SA)**: A borrower can challenge procedural defects in the bank's notice before **DRT-I / DRT-II Ahmedabad** within 45 days. If a rare court stay sets aside a sale, the bank is legally bound to refund the auction purchaser's deposit with interest.\n\n"
            "#### ✅ 5-Point Pre-Bid Due Diligence Checklist\n"
            "1. **DRT Section 17 Stay Check**: Confirm in writing with the Authorized Officer that no interim stay order exists in DRT Ahmedabad.\n"
            "2. **Gujarat GARVI Index-II Search**: Pull the 30-year Index-II from GARVI to verify the mortgage chain.\n"
            "3. **AMC Tenement & Torrent Power Check**: Verify municipal tax and electricity arrears online.\n"
            "4. **Society Maintenance NOC**: Check pending society charges with the secretary.\n"
            "5. **Section 14 CMM Status**: Prefer **Physical Possession** if you want immediate keys with zero court wait."
        )
        skip_llm_override = True
        followups = [
            'Show me properties with Physical Possession',
            'Difference between Symbolic and Physical Possession',
            'Explain Gujarat Jantri & 1% TDS rule'
        ]

    elif is_bidding_procedure:
        reply = (
            "### 📋 Step-by-Step SARFAESI E-Auction & H1 Bidding Guide\n\n"
            "To participate and win a bank auction property in Ahmedabad, follow this 5-stage institutional process:\n\n"
            "1. **Portal Registration & KYC**: Register on the designated portal (**Baanknet / PSB Alliance / e-Bkray / C1 India**) and upload PAN, Aadhaar, and cancelled cheque.\n"
            "2. **10% EMD Remittance**: Transfer the 10% Earnest Money Deposit via NEFT/RTGS to the nodal account before the EMD cutoff date.\n"
            "3. **Live Dynamic E-Auction & 5-Min Auto-Extension**: Log in during the live bidding window. If any bidder places a bid in the final 5 minutes, the auction clock **automatically extends by 5 minutes** repeatedly until bidding stops.\n"
            "4. **H1 Declaration & 24-Hour 25% Deposit**: Once declared Highest Bidder (**H1**), remit an additional **15% within 24 hours** (completing 25% of the final bid under Rule 9(3)).\n"
            "5. **15-Day 75% Balance & Sale Certificate**: Pay the remaining **75% within 15 calendar days** (Rule 9(4)). The Authorized Officer issues the **Statutory Sale Certificate** and hands over keys (for Physical Possession assets)."
        )
        skip_llm_override = True
        followups = ['Explain the 24-hour payment rule', 'How do I submit the 10% EMD?', 'Show me properties with Physical Possession']

    elif is_payment_rule:
        calc_amt = None
        if budget and budget.get('max') and budget['max'] != float('inf'):
            calc_amt = float(budget['max'])
        elif budget and budget.get('min') and budget['min'] > 0:
            calc_amt = float(budget['min'])
        if calc_amt:
            reply = build_custom_capital_and_tax_calculator(calc_amt)
            thinking_steps.append(f'• Step 5 — Synthesis: Computed custom SARFAESI 24-hour payment & Gujarat stamp duty/TDS schedule for {format_inr(calc_amt)}.')
        else:
            reply = (
                "### ⏱️ The SARFAESI 24-Hour Capital Flow Rule (10% + 15% + 75%)\n\n"
                "Under **SARFAESI Security Interest (Enforcement) Rules 9(3) and 9(4)**, auction payments follow a strict statutory clock:\n\n"
                "| Timeline | Payment Slice | Statutory Rule & Consequence |\n"
                "| :--- | :--- | :--- |\n"
                "| **Pre-Auction Cutoff** | **10% EMD** | Remitted with tender form. 100% refunded within 3–7 days if you are not H1. |\n"
                "| **Within 24 Hours of Winning** | **+15% Top-Up** *(Total = 25%)* | Mandatory under **Rule 9(3)**. Failure to pay within 24 hours results in **immediate forfeiture of your 10% EMD**. |\n"
                "| **Within 15 Calendar Days** | **75% Balance** | Mandatory under **Rule 9(4)** (extendable up to 90 days only with written bank approval). Deduct **1% TDS (Sec 194-IA)** if bid ≥ ₹50 Lakhs. |\n"
            )
        skip_llm_override = True
        followups = ['Can I get a home loan on auction property?', 'Explain Gujarat Jantri & 1% TDS rule', 'Show me properties with Physical Possession']

    elif matching_props and not is_greeting:
        rows = []
        for p in matching_props:
            ocr = extract_notice_ocr_insights(p)
            roi = compute_roi_and_yield(p)
            pos_short = "🔑 Physical" if 'physical' in (p.possession_type or '').lower() else "📜 Symbolic"
            rows.append(
                f"| **#{p.auction_id}** | {p.title[:38]} | {p.bank[:22]} | **{p.price_text}** ({ocr['rate_per_sqft']}) | {ocr['area_str']} | {pos_short} | **{roi['instant_equity']}** ({roi['discount_pct']}) |"
            )
        comp_table = (
            "| ID | Property | Bank | Reserve Price | Area | Possession | Est. Equity Gain (Discount) |\n"
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n" +
            "\n".join(rows)
        )

        top = matching_props[0]
        roi = compute_roi_and_yield(top)
        ocr = extract_notice_ocr_insights(top)
        showing_note = f" (showing top **{len(matching_props)}** as requested)" if requested_count else ""

        is_hindi = bool(re.search(r'[\u0900-\u097F]', query))
        if is_hindi:
            header_title = "### 🎯 अहमदाबाद में आपकी पसंदीदा बैंक ऑक्शन संपत्तियां"
            intro_line = f"आपके चुने हुए फ़िल्टर के अनुसार अहमदाबाद में **{matched_count} सत्यापित संपत्तियां** मिली हैं:"
        elif wants_symbolic and not (detected_banks or detected_localities or budget or area_filter or detected_bhks):
            header_title = "### 📜 Verified Symbolic Possession Properties in Ahmedabad"
            intro_line = (
                f"Found **{matched_count} properties** under **Symbolic Possession**{showing_note} (Notice issued under SARFAESI Section 13(4)):\n\n"
                f"> 💡 **Investor Note on Symbolic Assets**: These properties carry **steeper distress discounts (typically 25% to 35% below market value)**, "
                f"but require Section 14 CMM magistrate key handover assistance after Sale Certificate issuance."
            )
        elif wants_physical and not (detected_banks or detected_localities or budget or area_filter or detected_bhks):
            header_title = "### 🔑 Verified Physical Possession Properties (Zero Eviction Risk)"
            intro_line = (
                f"Found **{matched_count} properties** with confirmed **Physical Possession** in Ahmedabad{showing_note}:\n\n"
                f"> 🛡️ **Zero Court Delay Guarantee**: Section 14 CMM / DM orders are already executed. Keys are in bank custody with **₹0 eviction cost**."
            )
        else:
            header_title = "### 🎯 Matching Auction Properties in Ahmedabad"
            intro_line = f"Found **{matched_count} strict property matches** in Ahmedabad satisfying your criteria{showing_note}:"

        narrowing_prompt = build_smart_narrowing_question(
            candidate_props, matching_props,
            wants_physical=wants_physical, wants_symbolic=wants_symbolic,
            detected_localities=detected_localities, budget=budget,
            wanted_categories=wanted_categories
        )

        wants_explicit_table = bool(re.search(r'\b(?:table|tabular|sheet|csv)\b', lower))
        table_section = f"\n\n{comp_table}\n" if wants_explicit_table else ""

        # NEVER attach top_highlight when cards are attached to avoid duplicate text output
        top_highlight = ""
        if (is_preference_conviction or requested_count == 1) and not should_attach_cards:
            top_highlight = (
                f"\n\n* **Top Recommendation**: **{top.title}** (Auction ID **#{top.auction_id}**)\n"
                f"  * **Lending Bank**: **{top.bank}** ({top.branch}) | **Bank Code**: `{getattr(top, 'bank_property_code', '') or 'Verified'}`\n"
                f"  * **Reserve Price**: **{top.price_text}** ({ocr['rate_per_sqft']}) | **10% EMD**: {top.emd_text}\n"
                f"  * **Est. Market Value**: {roi['est_market_val']} (**Instant Equity**: {roi['instant_equity']} / **{roi['discount_pct']} off** | **Est. Rent**: {roi['monthly_rent']})\n"
                f"  * **Possession Status**: **{top.possession_type}** | **Loan Eligible**: {'Yes (Up to 75% LTV)' if getattr(top, 'is_loan_available', False) else 'Own Funds'} | **AI Score**: **{top.investment_score}/10**"
            )

        reply = (
            f"{header_title}\n\n"
            f"{filter_banner}"
            f"{intro_line}"
            f"{table_section}"
            f"{top_highlight}"
            f"{relaxed_notice}"
            f"{narrowing_prompt}"
        )

        # Strictly skip LLM duplication so cards remain the clean, single primary display
        skip_llm_override = True

        thinking_steps.append(f'• Step 5 — Synthesis: Ranked {matched_count} candidates and returned {len(matching_props)} property card(s) with smart follow-up narrowing guidance.')
        if is_hindi:
            followups = [
                "पालड़ी में संपत्तियां दिखाएं",
                "सीधे भौतिक कब्जे वाली संपत्तियां",
                "कमर्शियल दुकानें दिखाएं",
                "अहमदाबाद में कौन से इलाके उपलब्ध हैं?"
            ]
        else:
            followups = [
                "Which property will you prefer? Give me one",
                f"Tell me more about #{top.auction_id}",
                f"Compare #{matching_props[0].auction_id} and #{matching_props[1].auction_id}" if len(matching_props) > 1 else "Show ROI and rental yield matrix",
                "In which area do you have properties?"
            ]

    else:
        total_cnt = Property.objects.count()
        phys_cnt = Property.objects.filter(possession_type__icontains='physical').count()
        sym_cnt = total_cnt - phys_cnt
        reply = (
            "### 🎯 Bank Auction & SARFAESI Legal Advisor\n\n"
            f"Welcome to **KP Auction Realty** (*Smart Bids. Better Investments.*)! I can search across all **{total_cnt} verified auction properties** in Ahmedabad (**{phys_cnt} Physical Possession** & **{sym_cnt} Symbolic Possession**).\n\n"
            "**How can I assist you?**\n"
            "• **Area & Bank Discovery**: *'In which area do you have properties?'* or *'Which banks do you have?'*\n"
            "• **Multi-Filter Search**: *'BoB or PNB physical properties in Paldi or Vatva under 1 Cr'*\n"
            "• **Exact Count & Conviction Pick**: *'Give me 2 physical properties'* or *'Which property will you prefer? Give me one'*\n"
            "• **Notice OCR & Dossier**: *'Tell me about #891198'* or *'Compare #891198 and #903008'*\n"
            "• **SARFAESI Legal & Tax**: Ask about *10% EMD, Home Loans on Auctions, 1% TDS (Sec 194-IA), Jantri Tax, or Sec 13(8) Redemption*"
        )
        should_attach_cards = False
        skip_llm_override = True
        thinking_steps.append('• Step 5 — Synthesis: Presented advisor welcome & capability guide (0 property cards attached).')
        followups = [
            'In which area do you have properties?',
            'Give me 2 Physical Possession properties',
            'Which property will you prefer? Give me one',
            'Can I get a home loan on auction property?'
        ]

    # 7. Deep RAG & Conversational Reasoning via Gemini 2.5 Flash (or Ollama Fallback)
    import sys
    is_running_unit_tests = 'test' in sys.argv
    if not is_running_unit_tests and any([is_avoid_or_risk_area_advisory, is_location_advisory, is_safety_risk_advisory, is_unfiltered_open_query, is_preference_conviction]):
        try:
            total_cnt_llm = Property.objects.count()
            phys_cnt_llm = Property.objects.filter(possession_type__icontains='physical').count()
            advisor_json = query_gemini_advisor_json(
                query=query,
                history=history,
                deterministic_reply=reply,
                candidate_props=matching_props or candidate_props,
                total_cnt=total_cnt_llm,
                phys_cnt=phys_cnt_llm
            )
            if advisor_json and advisor_json.get('reasoning_step'):
                r_step = str(advisor_json['reasoning_step']).strip()
                thinking_steps.append(f"• Gemini 2.5 Flash Reasoning: {r_step}")
        except Exception:
            pass
    elif not is_running_unit_tests and not skip_llm_override and should_attach_cards and (wants_symbolic or wants_physical or matching_props):
        try:
            dossiers = "\n".join([build_property_dossier_text(p) for p in matching_props])
            history_summary = "\n".join([
                f"{h.get('role', 'user').upper()}: {str(h.get('text', ''))[:200]}"
                for h in history[-4:] if isinstance(h, dict)
            ])
            system_prompt = (
                "You are KP Auction Realty AI Advisor Senior SARFAESI Legal & Proptech Valuation Advisor for Ahmedabad bank auctions. "
                "You are an expert in SARFAESI Act 2002, Section 13(4) (Symbolic possession / paper notice), Section 14 (CMM magistrate physical key handover), "
                "Rule 9(3)/9(4) 24-hour 25% deposit & 15-day 75% balance rules, Gujarat Jantri Section 56(2)(x) tax rules, and Ahmedabad micro-markets. "
                "RULES:\n"
                "1. Always ground your numbers, Auction IDs, Reserve Prices, ₹/sq.ft rates, Estimated Market Values, Rental Yields, and Possession Types strictly in the 'Matched Property Dossiers' provided.\n"
                "2. Never invent fake Auction IDs. If the user asked for Symbolic properties, ONLY discuss the Symbolic properties provided. If Physical, ONLY discuss Physical.\n"
                "3. Include exact rupee math (10% EMD, 25% Day-1 deposit, Instant Equity Gain, and Estimated Rent) when highlighting the top property.\n"
                "4. Format cleanly with Markdown headings, bullet points, and bold key figures. Keep response concise (under 220 words)."
            )
            user_prompt = (
                f"Recent Conversation History:\n{history_summary or 'None'}\n\n"
                f"Current User Query: '{query}'\n"
                f"Filter Summary:\n"
                f"- Active Constraints: {', '.join(active_filter_pills) if active_filter_pills else 'Open Search'}\n"
                f"- Strict Matches Found: {matched_count} properties\n"
                f"- Top Matched Property Dossiers:\n{dossiers}\n\n"
                f"Provide a structured, authoritative SARFAESI & Proptech valuation response directly answering the user's query and highlighting the top matched property."
            )
            narrowing_suffix = build_smart_narrowing_question(
                candidate_props, matching_props,
                wants_physical=wants_physical, wants_symbolic=wants_symbolic,
                detected_localities=detected_localities, budget=budget,
                wanted_categories=wanted_categories
            )
            llm_reply = query_gemini(user_prompt, system_prompt)
            if llm_reply and len(llm_reply) > 60:
                reply = (f"{filter_banner}{llm_reply}{relaxed_notice}{narrowing_suffix}").strip()
                thinking_steps.append("• Deep RAG Synthesis: Grounded valuation & legal response generated via Gemini 2.5 Flash.")
            else:
                ollama_reply = query_ollama(user_prompt, system_prompt)
                if ollama_reply and len(ollama_reply) > 60:
                    reply = (f"{filter_banner}{ollama_reply}{relaxed_notice}{narrowing_suffix}").strip()
                    thinking_steps.append("• Local LLM Synthesis: Generated response via local Ollama (Llama 3.2).")
        except Exception:
            pass

    serialized = PropertySerializer(matching_props, many=True).data if should_attach_cards else []

    structured_filters = {
        'categories': [c.lower() for c in (wanted_categories or [])],
        'possession': 'physical' if wants_physical else ('symbolic' if wants_symbolic else None),
        'minPrice': budget['min'] if (budget and budget.get('min') and budget['min'] > 0) else None,
        'maxPrice': budget['max'] if (budget and budget.get('max') and budget['max'] < float('inf')) else None,
        'auctionDays': auction_days,
        'cities': [l.title() for l in (detected_localities or [])],
        'banks': [b['label'] for b in (detected_banks or [])],
        'loan': bool(wants_loan_eligible_props),
        'reauction': bool(wants_re_auction),
        'query': query,
    }

    thinking_output = "\n".join(thinking_steps)

    return {
        'reply': reply,
        'thinking': thinking_output,
        'thought': thinking_output,
        'matchedCount': matched_count,
        'activeFilters': active_filter_pills,
        'structuredFilters': structured_filters,
        'isRelaxed': bool(relaxed_notice),
        'matchedProperties': serialized,
        'recommendedProperties': serialized,
        'suggestedFollowups': followups
    }


def _compare_fact_card(p: Property) -> dict:
    """Grounded compare facts only — never invent area, score, or discount."""
    dd = p.ai_due_diligence or {}
    ocr = extract_notice_ocr_insights(p)
    roi = compute_roi_and_yield(p)
    rp = float(p.reserve_price or 0)
    stored_disc = float(getattr(p, 'discount_pct', 0) or 0)
    verified_area = (getattr(p, 'verified_area', None) or '').strip()
    area_str = verified_area or (ocr.get('area_str') if not ocr.get('is_estimated_area') else '') or ''
    area_note = area_str if area_str else 'Not verified in dossier — confirm from sale notice OCR'
    score = getattr(p, 'investment_score', None)
    score_label = f"{score}/10" if score not in (None, '') else None
    possession = (p.possession_type or '').strip() or 'Unknown'
    is_phys = 'physical' in possession.lower()
    advantages = [str(a).strip() for a in (dd.get('advantages') or []) if str(a).strip()][:4]
    disadvantages = [str(d).strip() for d in (dd.get('disadvantages') or []) if str(d).strip()][:4]
    verdict = str(dd.get('verdict') or '').strip()
    return {
        'auctionId': str(p.auction_id),
        'title': p.title or f'Auction #{p.auction_id}',
        'bank': p.bank or 'Unknown bank',
        'branch': p.branch or '',
        'locality': getattr(p, 'locality', '') or getattr(p, 'sub_district', '') or '',
        'category': p.asset_category or p.property_type or '',
        'reservePrice': p.price_text or format_inr(rp),
        'reservePriceNum': rp,
        'emd': p.emd_text or (format_inr(rp * 0.10) if rp > 0 else '—'),
        'day1Outlay': format_inr(rp * 0.25) if rp > 0 else '—',
        'day1OutlayNum': rp * 0.25 if rp > 0 else None,
        'possession': possession,
        'isPhysical': is_phys,
        'verifiedArea': area_str,
        'areaNote': area_note,
        'areaVerified': bool(area_str),
        'discountPct': stored_disc if stored_disc > 0 else None,
        'discountLabel': f"{stored_disc:.1f}% below OMV" if stored_disc > 0 else None,
        'estimatedDiscountLabel': None if stored_disc > 0 else f"Analyst estimate ~{roi['discount_pct']} (not bank-stated)",
        'investmentScore': score_label,
        'loanAvailable': bool(getattr(p, 'is_loan_available', False)),
        'auctionDate': p.auction_date or '',
        'advantages': advantages,
        'disadvantages': disadvantages,
        'storedVerdict': verdict,
        'estMarketValue': roi['est_market_val'],
        'estMonthlyRent': roi['monthly_rent'],
        'estYield': roi['yield_pct'],
    }


def _deterministic_compare_comments(facts: list) -> dict:
    """Accurate template commentary grounded only in fact cards."""
    if not facts:
        return {
            'perProperty': [],
            'overall': {
                'verdict': 'Select 2–3 properties to generate a grounded comparison.',
                'preferredAuctionId': None,
                'rationale': '',
                'decisionGuide': '',
            },
        }

    priced = [f for f in facts if (f.get('reservePriceNum') or 0) > 0]
    min_price = min((f['reservePriceNum'] for f in priced), default=None)
    phys_ids = {f['auctionId'] for f in facts if f.get('isPhysical')}

    per_property = []
    for f in facts:
        strengths = list(f.get('advantages') or [])
        risks = list(f.get('disadvantages') or [])
        bits = []
        if f.get('isPhysical'):
            bits.append('Physical possession on record — keys/custody path is cleaner for move-in or rental start.')
            strengths = strengths or ['Physical / vacant-leaning possession status on dossier']
        else:
            bits.append('Symbolic possession on record — budget time and cost for Sec 14 CMM handover before yield.')
            risks = risks or ['Symbolic possession may require court-assisted handover']

        if f.get('areaVerified'):
            bits.append(f"Measured area on dossier: {f['verifiedArea']}.")
        else:
            bits.append('Carpet/plot area is not verified in the dossier — confirm from the statutory sale notice before bidding.')
            risks = (risks + ['Area not verified in dossier'])[:4]

        if f.get('discountLabel'):
            bits.append(f"Stored market discount on record: {f['discountLabel']}.")
        elif f.get('estimatedDiscountLabel'):
            bits.append(f"{f['estimatedDiscountLabel']}.")

        if min_price is not None and f.get('reservePriceNum') == min_price and len(priced) > 1:
            bits.append(f"Lowest reserve among this set at {f['reservePrice']} (Day-1 25% ≈ {f['day1Outlay']}).")
            strengths = (strengths + ['Lowest entry price in this comparison set'])[:4]

        if f.get('loanAvailable'):
            bits.append('Bank/auction finance flag is eligible on dossier (confirm LTV with the lending bank).')
        else:
            bits.append('Loan flag is not eligible on dossier — plan own funds / bridge for the 15-day balance.')

        if f.get('investmentScore'):
            bits.append(f"Stored AI due-diligence score: {f['investmentScore']}.")
        else:
            bits.append('No stored investment score on this dossier — do not assume a default rating.')

        if f.get('storedVerdict'):
            bits.append(f"Dossier verdict: {f['storedVerdict']}")

        headline = (
            f"#{f['auctionId']} — {f['possession']} · {f['reservePrice']}"
            + (f" · {f['investmentScore']}" if f.get('investmentScore') else '')
        )
        per_property.append({
            'auctionId': f['auctionId'],
            'headline': headline,
            'comment': ' '.join(bits),
            'strengths': strengths[:4],
            'risks': risks[:4],
            'scoreLabel': f.get('investmentScore'),
        })

    # Overall preference: physical first when prices are within 20%, else lowest day-1 among physical, else lowest price.
    preferred = None
    rationale_parts = []
    if len(facts) == 1:
        preferred = facts[0]['auctionId']
        rationale_parts.append('Only one asset selected — commentary is single-asset due diligence, not a head-to-head winner.')
    else:
        candidates = list(facts)
        if phys_ids and len(phys_ids) < len(facts):
            # Prefer physical if its price is not >20% above cheapest overall
            cheapest = min_price or 0
            phys_facts = [f for f in facts if f['auctionId'] in phys_ids and (f.get('reservePriceNum') or 0) > 0]
            if phys_facts:
                best_phys = min(phys_facts, key=lambda x: x['reservePriceNum'])
                if cheapest <= 0 or best_phys['reservePriceNum'] <= cheapest * 1.20:
                    preferred = best_phys['auctionId']
                    rationale_parts.append(
                        f"Prefer #{preferred} for physical possession while staying within ~20% of the lowest reserve in this set."
                    )
        if not preferred and priced:
            preferred = min(priced, key=lambda x: x['reservePriceNum'])['auctionId']
            rationale_parts.append(f"Prefer #{preferred} as the lowest verified reserve / Day-1 outlay in this set.")
        if not preferred:
            preferred = facts[0]['auctionId']

        if phys_ids and len(phys_ids) != len(facts):
            rationale_parts.append(
                'Possession mix differs — physical assets usually win on handover certainty; symbolic assets need a higher distress discount to compensate.'
            )
        unverified_area = [f['auctionId'] for f in facts if not f.get('areaVerified')]
        if unverified_area:
            rationale_parts.append(
                f"Area not verified for #{', #'.join(unverified_area)} — treat rate/sqft comparisons as provisional."
            )

    pref_fact = next((f for f in facts if f['auctionId'] == preferred), facts[0])
    decision = (
        f"If you need faster possession or rental start, lean #{preferred} ({pref_fact['possession']}). "
        f"If maximizing entry discount and you can wait on Sec 14, re-rank any symbolic assets only after confirming notice area, dues, and stay status."
    )
    verdict = (
        f"Grounded compare across {len(facts)} asset(s): "
        + '; '.join(
            f"#{f['auctionId']} {f['reservePrice']} / {f['possession']}"
            + (f" / score {f['investmentScore']}" if f.get('investmentScore') else '')
            for f in facts
        )
        + '.'
    )
    return {
        'perProperty': per_property,
        'overall': {
            'verdict': verdict,
            'preferredAuctionId': preferred,
            'rationale': ' '.join(rationale_parts),
            'decisionGuide': decision,
        },
    }


def _gemini_compare_overlay(facts: list, deterministic: dict):
    """Optional Gemini polish — strictly grounded in FACTS_JSON; returns None on failure."""
    system_prompt = (
        "You are a SARFAESI bank-auction investment analyst for Ahmedabad assets. "
        "Use ONLY the facts in FACTS_JSON. Never invent GPS, area, discount %, scores, bank names, "
        "possession status, or auction dates. If a field is missing, say it is not verified. "
        "Return ONLY valid JSON with keys: "
        "perProperty (array of {auctionId, headline, comment, strengths, risks}), "
        "overall ({verdict, preferredAuctionId, rationale, decisionGuide}). "
        "Comments must be specific, accurate, and decision-useful for a bidder."
    )
    prompt = (
        "FACTS_JSON:\n"
        f"{json.dumps(facts, ensure_ascii=False)}\n\n"
        "DETERMINISTIC_BASELINE_JSON (you may refine wording but must not add new numbers/facts):\n"
        f"{json.dumps(deterministic, ensure_ascii=False)}\n\n"
        "Produce the final grounded compare JSON now."
    )
    raw = query_gemini(prompt, system_prompt)
    if not raw:
        return None
    try:
        text = raw.strip()
        if text.startswith('```'):
            text = re.sub(r'^```(?:json)?\s*', '', text)
            text = re.sub(r'\s*```$', '', text)
        data = json.loads(text)
        if not isinstance(data, dict) or not isinstance(data.get('perProperty'), list):
            return None
        # Keep only auctionIds present in facts; drop hallucinated IDs.
        allowed = {f['auctionId'] for f in facts}
        cleaned = []
        for row in data.get('perProperty') or []:
            if not isinstance(row, dict):
                continue
            aid = str(row.get('auctionId') or '').strip()
            if aid not in allowed:
                continue
            cleaned.append({
                'auctionId': aid,
                'headline': str(row.get('headline') or '').strip() or f'#{aid}',
                'comment': str(row.get('comment') or '').strip(),
                'strengths': [str(x).strip() for x in (row.get('strengths') or []) if str(x).strip()][:4],
                'risks': [str(x).strip() for x in (row.get('risks') or []) if str(x).strip()][:4],
                'scoreLabel': next((f.get('investmentScore') for f in facts if f['auctionId'] == aid), None),
            })
        if len(cleaned) != len(facts):
            # Incomplete — fall back
            return None
        overall = data.get('overall') if isinstance(data.get('overall'), dict) else {}
        pref = str(overall.get('preferredAuctionId') or '').strip() or None
        if pref and pref not in allowed:
            pref = deterministic.get('overall', {}).get('preferredAuctionId')
        return {
            'perProperty': cleaned,
            'overall': {
                'verdict': str(overall.get('verdict') or deterministic['overall']['verdict']).strip(),
                'preferredAuctionId': pref or deterministic['overall'].get('preferredAuctionId'),
                'rationale': str(overall.get('rationale') or deterministic['overall'].get('rationale') or '').strip(),
                'decisionGuide': str(overall.get('decisionGuide') or deterministic['overall'].get('decisionGuide') or '').strip(),
            },
        }
    except Exception:
        return None


def _resolve_compare_property(pk_str: str):
    """Local resolve (avoids circular import with views.resolve_property_by_pk)."""
    from django.db.models import Q
    pk_str = str(pk_str or '').strip()
    if not pk_str:
        return None
    for cand in Property.objects.filter(ai_due_diligence__icontains=pk_str):
        dd = cand.ai_due_diligence or {}
        merged_ids = dd.get('mergedAuctionIds') or (dd.get('deepIntelligence') or {}).get('mergedAuctionIds') or []
        if pk_str in [str(x) for x in merged_ids] and str(cand.auction_id) != pk_str:
            return cand
    return Property.objects.filter(Q(auction_id=pk_str) | Q(property_id=pk_str)).first()


def build_compare_analysis(auction_ids) -> dict:
    """
    Dedicated compare-page briefing: full dossiers + per-property AI comments + overall verdict.
    Grounded in DB fields; Gemini optional polish only when available.
    """
    from .serializers import PropertySerializer

    raw_ids = []
    for x in (auction_ids or []):
        s = str(x or '').strip()
        if s and s not in raw_ids:
            raw_ids.append(s)
    raw_ids = raw_ids[:3]
    if not raw_ids:
        return {
            'success': False,
            'error': 'Provide 1–3 auction IDs to compare.',
            'properties': [],
            'facts': [],
            'perProperty': [],
            'overall': {
                'verdict': 'No properties selected.',
                'preferredAuctionId': None,
                'rationale': '',
                'decisionGuide': '',
            },
            'source': 'none',
        }

    props = []
    missing = []
    for aid in raw_ids:
        p = _resolve_compare_property(aid)
        if p:
            props.append(p)
        else:
            missing.append(aid)

    if not props:
        return {
            'success': False,
            'error': f"No properties found for IDs: {', '.join(raw_ids)}",
            'properties': [],
            'facts': [],
            'perProperty': [],
            'overall': {
                'verdict': 'Requested auction IDs were not found in the live catalog.',
                'preferredAuctionId': None,
                'rationale': '',
                'decisionGuide': '',
            },
            'source': 'none',
            'missingIds': missing,
        }

    facts = [_compare_fact_card(p) for p in props]
    deterministic = _deterministic_compare_comments(facts)
    gemini = _gemini_compare_overlay(facts, deterministic)
    chosen = gemini or deterministic
    source = 'gemini' if gemini else 'deterministic'

    return {
        'success': True,
        'properties': PropertySerializer(props, many=True).data,
        'facts': facts,
        'perProperty': chosen['perProperty'],
        'overall': chosen['overall'],
        'source': source,
        'missingIds': missing,
    }
