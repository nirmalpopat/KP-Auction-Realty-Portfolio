import re
from typing import Dict, Any

from auctions.accuracy_engine import GENUINE_AHMEDABAD_AUDA_TOKENS
from auctions.instagram.creative_generator import clean_title_tokens


def extract_rich_deal_metadata(prop) -> Dict[str, Any]:
    """
    Extracts deep, authentic real estate metadata from Property model:
    - Eliminates low-information generic titles like 'Ahmedabad Luxury Asset'.
    - Resolves real society / project / building name from description (e.g. 'Aum Orbit', 'Paradise Park').
    - Resolves exact unit / flat / shop / plot identifier (e.g. 'Flat 201', 'Shop 45').
    - Resolves exact TP Scheme or landmark (e.g. 'TP 127', 'Near Deepak Petrol').
    - Resolves exact micro-market locality (e.g. 'Vinzol', 'Paldi', 'Vatva', 'Kotarpur', 'Bavla').
    - Formulates detailed full address string for the poster pin line:
      e.g. 'Flat 201, Aum Orbit, TP 127, Vinzol, Ahmedabad'.
    - Returns high-utility metadata for 4:5 posters and Instagram captions.
    """
    raw_title = (prop.title or "").strip()
    desc = (prop.description or "").strip()
    combined = f"{raw_title} {desc}".strip()
    city = (prop.city or "Ahmedabad").strip().capitalize()
    sub_district = (prop.sub_district or "").strip()

    # 1. Extract Unit identifier (e.g. "Flat 201", "Shop 45", "Plot 49", "Flat B/4-14", "House 335")
    unit_str = ""
    for m_unit in re.finditer(
        r'(?:flat|shop|office|plot|unit|tenement|tenament|bungalow|house|godown|shed|block)\s*(?:no\.?|paikee|#)?\s*[:\-\s]?\s*([A-Za-z0-9\/\-]+(?:\s*of\s*[A-Za-z0-9\/\-]+)?)',
        combined,
        re.I
    ):
        u_cand = m_unit.group(0).strip()
        u_cand = re.sub(r'[:\s]+', ' ', u_cand)
        # Normalize e.g. "Shop No: 309" -> "Shop 309", "Flat No. 201" -> "Flat 201", "House No. 335" -> "House 335"
        u_cand = re.sub(r'^(flat|shop|office|plot|unit|block|tenement|tenament|bungalow|house|godown|shed)\s*(?:no\.?|#)?\s*', r'\1 ', u_cand, flags=re.I).strip()
        words = u_cand.split()
        if len(words) > 1:
            val_part = words[1].lower()
            if val_part not in ['in', 'of', 'at', 'the', 'property', 'asset', 'land', 'society'] and any(c.isdigit() for c in val_part):
                unit_str = u_cand.title()
                break

    if not unit_str:
        m_paikee_floor = re.search(r'paikee\s+([A-Za-z0-9\s]+?floor)', combined, re.I)
        if m_paikee_floor:
            unit_str = m_paikee_floor.group(1).strip().title()
        else:
            m_floor = re.search(r'(?:ground|1st|2nd|3rd|4th|5th|first|second|third|fourth|fifth)\s+floor', combined, re.I)
            if m_floor:
                unit_str = m_floor.group(0).title()

    # 2. Extract Locality from sub_district or description
    locality = ""
    if sub_district:
        sub_clean = re.sub(r'\b(ahmedabad|gandhinagar|gujarat|district|taluka)\b', '', sub_district, flags=re.I).strip(" ,-")
        if sub_clean:
            locality = sub_clean.title()

    if not locality and desc:
        # Check (LOCALITY) right after scheme e.g. DEVASHRAY CITY (RAMOL)
        paren_m = re.search(r'(?:scheme\s*known\s*as|known\s*as)\s+[A-Za-z0-9\s\-&]+\s*\(\s*([A-Za-z0-9\s\-]+)\s*\)', desc, re.I)
        if paren_m:
            cand_loc = paren_m.group(1).strip().title()
            if any(tok.lower() == cand_loc.lower() for tok in GENUINE_AHMEDABAD_AUDA_TOKENS):
                locality = cand_loc

    if not locality and desc:
        for tok in GENUINE_AHMEDABAD_AUDA_TOKENS:
            if len(tok) >= 4 and re.search(rf"\b{re.escape(tok)}\b", combined, re.I):
                locality = tok.title()
                break

    # 3. Deeply extract Scheme / Building / Project from description or title
    scheme = ""

    # Check verified intelligence / accuracy metadata first
    dd = getattr(prop, 'ai_due_diligence', None) or {}
    di = dd.get('deepIntelligence') or {}
    acc = dd.get('imageAccuracy') or {}
    v_sch = di.get('projectName') or acc.get('schemeName') or ''
    if v_sch and v_sch.lower() not in [raw_title.lower(), 'flat in vastral, ahmedabad']:
        scheme = v_sch.title()

    # A. Check smart quotes or standard quotes: "PARADISE PARK", “Umang Vatva”, “Anand Cloth Market”
    if not scheme:
        m_quoted = re.search(r'[\"\'“”]([A-Za-z0-9\s\-&./]{2,40}?)[\"\'“”]', combined)
        if m_quoted:
            cand = m_quoted.group(1).strip()
            if not any(w in cand.lower() for w in ["all that", "freehold", "immovable", "revenue", "survey", "plot no", "as is", "where is"]):
                scheme = cand.title()

    # B. Scheme known as / namely / in the scheme of
    if not scheme:
        m_sch = re.search(
            r'(?:scheme\s*(?:known\s*as|namely|of)?|known\s*as|project\s*(?:known\s*as|named)?|society\s*(?:named|known\s*as|[:\-]))'
            r'\s*([A-Za-z0-9][A-Za-z0-9\s\-&./]{2,38}?)'
            r'(?:[\(,\.]|\s+situated|\s+lying|\s+constructed|\s+on|\s+admeasuring|\s+bearing|\s+at\b|$)',
            combined,
            re.I
        )
        if m_sch:
            cand = m_sch.group(1).strip()
            cand = re.sub(r'^(?:scheme\s+(?:known\s+as|namely)|known\s+as|the\s+scheme\s+of)\s*', '', cand, flags=re.I).strip()
            cand = re.sub(r'\s+(?:situated|constructed|on|near|opp|bearing|lying)$', '', cand, flags=re.I).strip()
            if 3 <= len(cand) <= 40 and not any(w in cand.lower() for w in ["all that", "freehold", "immovable", "revenue", "survey", "plot no"]):
                scheme = cand.title()

    # C. "land in Aum Orbit on the survey" / "in <Project Name> on the survey"
    if not scheme and desc:
        m_in = re.search(
            r'(?:land\s+in|property\s+in|in|at)\s+([A-Z][A-Za-z0-9\s\-&]{2,32}?)\s+(?:on\s+(?:the\s+)?survey|survey\s+no|block\s+no|tp\s+scheme)',
            desc,
            re.I
        )
        if m_in:
            cand = m_in.group(1).strip()
            if not any(w in cand.lower() for w in ['undivided', 'share', 'piece', 'parcel', 'the']):
                scheme = cand.title()

    # D. Pole / Township / Society / Market / Square / Residency / Heights in combined text
    if not scheme:
        m_pole = re.search(
            r'\b([A-Za-z0-9\s\-&]{3,28}?\s+(?:ni\s+pole|pole|township|society|market|apartments?|residency|heights|square|arcade|plaza|enclave|supreme|supremus|city|vihar|park|palace|villas?|complex|infra|serenity|centrum|exotica|sharan))\b',
            combined,
            re.I
        )
        if m_pole:
            cand = m_pole.group(1).strip().title()
            if not any(w in cand.lower() for w in ["mouje", "taluka", "district", "final plot"]):
                scheme = cand

    if scheme:
        scheme = re.sub(r'^(?:residential\s+flat\s+in|commercial\s+shop\s+in|flat\s+in|shop\s+in|plot\s+in|inside|near|opp|in)\s+', '', scheme, flags=re.I).strip()

    # 4. Extract Landmark / TP Scheme
    landmark = ""
    m_lm = re.search(
        r'(?:near|opp\.?|opposite|behind|adj\.?|adjacent to)\s+([A-Za-z0-9\s\-&]{3,35}?(?:road|market|petrol|circle|cross\s*road|station|bridge|temple|garden|school|hospital|depot))',
        desc,
        re.I
    )
    if m_lm:
        landmark = m_lm.group(0).strip().title()
    else:
        m_tp = re.search(r'(?:t\.?p\.?\s*(?:scheme)?\s*(?:no\.?)?\s*(\d+))', desc, re.I)
        if m_tp:
            landmark = f"TP {m_tp.group(1)}"

    # 5. Check if raw_title already has a rich building/project name
    t_clean = re.sub(
        r'^(?:flat|shop|office|plot|house|unit|godown|shed|tenement|bungalow)\s*(?:no\.?)?\s*[-a-z0-9/]+,\s*',
        '',
        raw_title,
        flags=re.I
    ).strip()

    boilerplate_in_title = any(bp in t_clean.lower() for bp in [
        "undivided", "ided share", "share in", "land of the society",
        "piece and parcel", "immovable property", "city survey", "paikee", "survey no"
    ])

    is_title_shallow = (
        not t_clean
        or boilerplate_in_title
        or t_clean.lower() in [city.lower(), "ahmedabad", "gandhinagar", "gujarat", "property", "asset"]
        or len(t_clean.split()) <= 1
    )

    # 6. Build L1, L2 for Two-Tone Headline
    if scheme:
        words = scheme.split()
        if len(words) >= 4:
            mid = len(words) // 2
            l1 = " ".join(words[:mid])
            l2 = " ".join(words[mid:])
        elif len(words) == 3:
            l1 = " ".join(words[:2])
            l2 = words[2]
        elif len(words) == 2:
            l1, l2 = words[0], words[1]
        else:
            l1 = words[0]
            l2 = locality or "Project"
    elif not is_title_shallow:
        l1, l2, _ = clean_title_tokens(raw_title, city)
    elif locality:
        prop_cat = (prop.property_type or "Property").split()[0]
        l1 = locality
        l2 = prop_cat if prop_cat.lower() != "property" else "Asset"
    else:
        l1 = city
        l2 = "Property"

    # 7. Formulate Detailed Address Line for Poster Pin
    addr_parts = []
    if unit_str:
        addr_parts.append(unit_str)
    if scheme and (not unit_str or scheme.lower() not in unit_str.lower()):
        addr_parts.append(scheme)
    if landmark and (not scheme or landmark.lower() not in scheme.lower()):
        addr_parts.append(landmark)
    if locality and (not scheme or locality.lower() not in scheme.lower()):
        addr_parts.append(locality)
    if city and city.lower() not in (locality.lower() if locality else ""):
        addr_parts.append(city)

    detailed_address = ", ".join(addr_parts)
    if not detailed_address:
        detailed_address = f"{locality or city}, {city}, Gujarat"

    # 8. Build Caption Location & Asset Title
    caption_loc = detailed_address

    if unit_str and scheme:
        asset_title = f"{unit_str}, {scheme}"
    elif scheme:
        asset_title = f"{scheme} ({unit_str or prop.property_type or 'Property'})"
    elif unit_str and locality:
        asset_title = f"{unit_str}, {locality}"
    else:
        asset_title = f"{l1} {l2}"

    # Determine genuine real estate property category (NEVER a specific unit number like 'Shop 309' or 'Flat 101')
    comb_lower = f"{raw_title} {desc} {unit_str} {prop.property_type or ''}".lower()
    if any(k in comb_lower for k in ["shop", "showroom", "retail"]):
        category = "Commercial Shop"
    elif any(k in comb_lower for k in ["office", "commercial unit", "business"]):
        category = "Commercial Office"
    elif any(k in comb_lower for k in ["flat", "apartment", "bhk", "penthouse"]):
        category = "Residential Flat"
    elif any(k in comb_lower for k in ["bungalow", "tenement", "villa", "row house", "house"]):
        category = "Residential Villa"
    elif any(k in comb_lower for k in ["industrial", "godown", "warehouse", "shed", "factory"]):
        category = "Industrial Warehouse"
    elif any(k in comb_lower for k in ["plot", "land", "survey no", "fp no"]):
        category = "Commercial / Resi Plot"
    else:
        raw_cat = prop.property_type or "Residential Property"
        cleaned_cat = re.sub(r"\b(?:no\.?|flat|shop|plot|unit|floor)?\s*\d+[-a-z0-9/]*\b", "", raw_cat, flags=re.I).strip()
        category = cleaned_cat if len(cleaned_cat) >= 3 else ("Commercial Property" if "commercial" in comb_lower else "Residential Property")

    return {
        'l1': l1,
        'l2': l2,
        'scheme': scheme,
        'unit': unit_str,
        'locality': locality,
        'location_str': detailed_address,
        'caption_location': caption_loc,
        'asset_title': asset_title,
        'subtype': category,
        'category': category,
        'property_type': category,
    }
