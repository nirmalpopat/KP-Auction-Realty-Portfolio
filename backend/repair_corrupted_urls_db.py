import sqlite3
import json
import re

def repair_url(url, prop_id=None):
    if not url or not isinstance(url, str):
        return url
    u = url.strip()
    if 'official' not in u.lower() and 'portal' not in u.lower():
        return u
    # 1. CDN
    u = re.sub(r'https?://cdn\.official(?:\s+|%20)bank(?:\s+|%20)portal', 'https://cdn.eauctionsindia.com', u, flags=re.I)
    # 2. eauctionsindia.org
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal\.org/storage/', 'https://www.eauctionsindia.org/storage/', u, flags=re.I)
    # 3. auctiontiger details-page and .in
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/details-page/(\d+)', r'https://www.auctiontiger.in/details-page/\1', u, flags=re.I)
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal\.in', 'https://auctiontiger.in', u, flags=re.I)
    # 4. bankeauctions.com
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/public/uploads/', 'https://www.bankeauctions.com/public/uploads/', u, flags=re.I)
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/immovable-', 'https://www.bankeauctions.com/immovable-', u, flags=re.I)
    # 5. banksauctions.com
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/v1/media/', 'https://banksauctions.com/v1/media/', u, flags=re.I)
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/notice/', 'https://banksauctions.com/notice/', u, flags=re.I)
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/properties/(\d+.*)', r'https://banksauctions.com/properties/\1', u, flags=re.I)
    # 6. eauctionsindia /properties/\d+
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/properties/(\d+)', r'https://www.eauctionsindia.com/properties/\1', u, flags=re.I)
    # 7. bankauctiondeals: /properties/.*-[0-9a-f]{6}
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/properties/([a-zA-Z0-9-]+-[0-9a-f]{6})', r'https://bankauctiondeals.com/properties/\1', u, flags=re.I)
    # 8. foreclosureindia
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/auction/ahmedabad/(\d+)', r'https://foreclosureindia.com/auction/ahmedabad/\1', u, flags=re.I)
    # 9. hecta
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/property/([a-zA-Z0-9-]+)', r'https://hecta.co/property/\1', u, flags=re.I)
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/properties/([a-zA-Z0-9-]+)', r'https://hecta.co/property/\1', u, flags=re.I)
    # 10. findauction
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/auction/([a-zA-Z0-9-]+/[a-zA-Z0-9-]+)', r'https://findauction.in/auction/\1', u, flags=re.I)
    # 11. baanknet
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/property-detail/', 'https://baanknet.com/property-detail/', u, flags=re.I)
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/auction-detail/', 'https://baanknet.com/auction-detail/', u, flags=re.I)
    u = re.sub(r'https?://(?:www\.)?official(?:\s+|%20)bank(?:\s+|%20)portal/p/(\d+)', r'https://baanknet.com/p/\1', u, flags=re.I)
    return u

def infer_source_from_url_or_id(url, prop_id):
    u = str(url or '').lower()
    pid = str(prop_id or '').lower()
    if 'eauctionsindia' in u or (pid.startswith('eauc_') and not any(k in pid for k in ['_fci_', '_fa_', '_bad_', '_hecta_', '_atg_', '_ba_', '_bn_', '_bauct_', '_bea_'])):
        return 'eAuctionsIndia'
    if 'foreclosureindia.com' in u or '_fci_' in pid:
        return 'ForeclosureIndia'
    if 'findauction.in' in u or '_fa_' in pid or (pid.startswith('eauc_') and len(pid) == 12 and pid[5:].isdigit()):
        return 'FindAuction'
    if 'hecta.co' in u or '_hecta_' in pid or (pid.startswith('eauc_') and len(pid) <= 11 and pid[5:].isdigit()):
        return 'Hecta'
    if 'banksauctions.com' in u or '_ba_' in pid or '_bauct_' in pid:
        return 'BanksAuctions'
    if 'bankauctiondeals.com' in u or '_bad_' in pid:
        return 'BankAuctionDeals'
    if 'bankeauctions.com' in u or '_bea_' in pid:
        return 'BankEAuction'
    if 'auctiontiger' in u or '_atg_' in pid:
        return 'AuctionTiger'
    if 'baanknet.com' in u or '_bn_' in pid:
        return 'Baanknet'
    return 'Official Bank SARFAESI Portal'

def recursively_repair_node(obj, prop_id, det_url):
    changed = False
    if isinstance(obj, dict):
        if 'detailUrl' in obj:
            rep = repair_url(obj['detailUrl'], obj.get('propertyId') or prop_id)
            if rep != obj['detailUrl']:
                obj['detailUrl'] = rep
                changed = True
            curr_src = obj.get('source', '')
            if 'official bank portal' in str(curr_src).lower():
                obj['source'] = infer_source_from_url_or_id(obj['detailUrl'] or det_url, obj.get('propertyId') or prop_id)
                changed = True

        for k, v in list(obj.items()):
            new_v, v_changed = recursively_repair_node(v, prop_id, det_url)
            if v_changed:
                obj[k] = new_v
                changed = True
        return obj, changed
    elif isinstance(obj, list):
        new_list = []
        for item in obj:
            new_item, item_changed = recursively_repair_node(item, prop_id, det_url)
            if item_changed:
                changed = True
            new_list.append(new_item)
        return new_list, changed
    elif isinstance(obj, str):
        if 'official bank portal' in obj or 'official%20bank%20portal' in obj:
            if 'http' in obj:
                rep = repair_url(obj, prop_id)
                if rep != obj:
                    return rep, True
        return obj, False
    return obj, False

def repair_database(db_path='db.sqlite3'):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('SELECT id, property_id, source, service_provider, detail_url, ai_due_diligence FROM auctions_property')
    rows = c.fetchall()

    updated_ai = 0
    updated_sources = 0

    for r_id, prop_id, src, sp, det, ai_raw in rows:
        row_changed = False
        new_src = src
        new_sp = sp

        if 'official bank portal' in str(src).lower():
            new_src = infer_source_from_url_or_id(det, prop_id)
            row_changed = True

        if 'official bank portal' in str(sp).lower():
            if 'drt.official bank portal' in str(sp).lower():
                new_sp = 'drt.auctiontiger.net'
            elif str(sp).strip().lower() == 'official bank portal':
                new_sp = infer_source_from_url_or_id(det, prop_id)
            else:
                new_sp = re.sub(r'official\s+bank\s+portal', 'SARFAESI E-Auction Portal', sp, flags=re.I)
            row_changed = True

        if row_changed:
            c.execute('UPDATE auctions_property SET source = ?, service_provider = ? WHERE id = ?', (new_src, new_sp, r_id))
            updated_sources += 1

        if ai_raw and ('official' in ai_raw.lower() or 'portal' in ai_raw.lower()):
            try:
                dd = json.loads(ai_raw)
            except Exception:
                continue

            repaired_dd, dd_changed = recursively_repair_node(dd, prop_id, det)

            if dd_changed:
                c.execute('UPDATE auctions_property SET ai_due_diligence = ? WHERE id = ?', (json.dumps(repaired_dd), r_id))
                updated_ai += 1

    conn.commit()
    conn.close()
    print(f"Database repair complete! Updated {updated_sources} source/provider fields, and {updated_ai} ai_due_diligence records.")

if __name__ == '__main__':
    import os
    db_file = os.path.join(os.path.dirname(__file__), 'db.sqlite3')
    repair_database(db_file)
