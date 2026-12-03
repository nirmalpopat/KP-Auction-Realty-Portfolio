"""
Offline stand-ins for the auction portals used by the daily scraping job.

Each builder returns payloads shaped like the live endpoints (Baanknet JSON API, bankeauctions DataTables,
banksauctions Next.js RSC chunks, foreclosureindia OctoberCMS partials, findauction / eAuctionsIndia HTML)
so the scraper's real parsing, filtering, enrichment and upsert code runs without network access.
"""
import json
from datetime import date, datetime, timedelta
from unittest import mock

from auctions.daily_scraper import StealthHttpClient

FUTURE = date.today() + timedelta(days=20)
PAST = date.today() - timedelta(days=3)


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=None, headers=None):
        self.status_code = status_code
        self._payload = payload
        self.text = text if text is not None else (json.dumps(payload) if payload is not None else '')
        self.headers = headers or {}
        self.content = self.text.encode()

    def json(self):
        if self._payload is None:
            return json.loads(self.text)
        return self._payload


# --- baanknet.com (PSB Alliance JSON API) -------------------------------------------------------

def baanknet_hit(auction_id, address, auction_day=FUTURE, **overrides):
    property_detail_id = overrides.pop('propertyDetailId', int(auction_id) + 100000)
    source = {
        'auctionId': auction_id,
        'propertyDetailId': property_detail_id,
        'propertyUniqueId': f'BKID{auction_id}',
        'propertyBankName': 'Bank of Baroda',
        'propertyBranchName': 'Bopal Branch, Ahmedabad',
        'reservePrice': 2500000,
        'emd': 250000,
        'address': address,
        'borrowerName': 'Ramesh Patel',
        'propertyType': 'Residential',
        'propertySubType': 'Flat',
        'propertyPossessionType': 'Physical',
        'auctionFrom': f'{auction_day.isoformat()}T05:30:00.000Z',
        'auctionTo': f'{auction_day.isoformat()}T10:30:00.000Z',
        'propertyMedia': [{
            'url': (
                f'https://cdn.baanknet.com/Production/Application-Documents/Generic-Instance/'
                f'Property/Images/2026/01/01/{property_detail_id}/1.jpg'
            )
        }],
        'auctionDocuments': [{'filepath': f'Production/Application-Documents/{auction_id}/sale-notice.pdf'}],
        'roName': 'Mr. K. Mehta',
        'roMobile': '9825011111',
        'roEmail': 'ao.bopal@bankofbaroda.co.in',
    }
    source.update(overrides)
    return {'_source': source}


def baanknet_handler(hits):
    def handle(method, url, kwargs):
        page = (kwargs.get('json') or {}).get('page', 1)
        return FakeResponse(payload={'data': {'data': hits if page == 1 else []}})
    return handle


# --- bankeauctions.com (C1 India DataTables + HTML detail page) ----------------------------------

def bankeauctions_row(event_id, prop_id, description, city='Ahmedabad', auction_day=FUTURE):
    return [
        '/public/uploads/bank/thumb.jpg', str(event_id), 'Punjab National Bank', description, city,
        auction_day.strftime('%d %b %Y'), '3400000.00', '340000.00', '', 'Maninagar Branch',
        str(prop_id), '', 'Immovable', 'Flat',
    ]


BANKEAUCTIONS_DETAIL_HTML = """
<html><body><table>
  <tr><td>Borrower's Name : M/S. Shree Traders</td></tr>
  <tr><td>EMD Deposit Bank Name : Punjab National Bank</td></tr>
  <tr><td>Submission Last Date : 15 Dec 2026 15:00</td></tr>
</table>
<a href="/public/uploads/bank/sale-notice-123.pdf">Sale Notice</a>
</body></html>
"""


def bankeauctions_handler(rows, detail_html=BANKEAUCTIONS_DETAIL_HTML, calls=None):
    def handle(method, url, kwargs):
        if method == 'POST':
            offset = int((kwargs.get('data') or {}).get('iDisplayStart', 0))
            return FakeResponse(payload={'aaData': rows if offset == 0 else []})
        if calls is not None:
            calls.append(url)
        return FakeResponse(text=detail_html)
    return handle


# --- banksauctions.com (Next.js RSC flight chunks) -----------------------------------------------

def banksauctions_listing(listing_id, title, location, auction_day=FUTURE, **overrides):
    item = {
        'id': listing_id,
        'slug': f'flat-{listing_id}',
        'title': title,
        'location': location,
        'district': 'Ahmadabad',
        'auction_start_date': auction_day.isoformat(),
        'reserve_price': 3100000,
        'emd_amount': 310000,
        'borrower_name': 'Suresh Shah',
        'bank_name': 'State Bank of India',
        'possession': 'Physical',
        'category': 'Residential',
        'thumbnail_url': f'/v1/media/{listing_id}.jpg',
    }
    item.update(overrides)
    return item


def _rsc_chunk(obj):
    escaped = json.dumps(obj, separators=(',', ':')).replace('\\', '\\\\').replace('"', '\\"')
    return f'<script>self.__next_f.push([1,"{escaped}"])</script>'


def banksauctions_handler(listings):
    by_id = {str(item['id']): item for item in listings}

    def handle(method, url, kwargs):
        if '/properties?district=' in url:
            return FakeResponse(text=f'<html>{_rsc_chunk({"properties": listings})}</html>')
        matched = None
        for lid, item in by_id.items():
            if lid in url or (item.get('slug') and item['slug'] in url):
                matched = item
                break
        if matched and matched.get('detail_address'):
            lat = float(matched.get('latitude') or 23.101)
            lng = float(matched.get('longitude') or 72.540)
            detail = {
                'address': matched['detail_address'],
                'latitude': lat,
                'longitude': lng,
                'borrower_name': matched.get('borrower_name') or 'Suresh Shah',
            }
        else:
            # Default Gota detail used by generic ingestion tests
            lat, lng = 23.101, 72.540
            detail = {
                'address': 'Flat 12, Shaligram Heights, Gota, Ahmedabad 382481',
                'latitude': lat,
                'longitude': lng,
                'borrower_name': 'Suresh Shah',
            }
        embed = (
            f'<div class="mt-3"><iframe title="Property location" '
            f'src="https://maps.google.com/maps?q={lat},{lng}&amp;z=15&amp;output=embed"></iframe></div>'
        )
        return FakeResponse(text=f'<html>{_rsc_chunk(detail)}{embed}</html>')
    return handle


# --- foreclosureindia.com (OctoberCMS AJAX partial) ----------------------------------------------

def foreclosure_row(event_id, location, auction_day=FUTURE, price='₹ 18,50,000', bank='Union Bank of India'):
    return (
        f'<tr><td>{event_id}</td><td>{bank}</td><td>{location}</td>'
        f'<td>{auction_day.strftime("%d-%b-%Y")}</td><td>{price}</td>'
        f'<td><a href="/auction/{event_id}">View</a></td></tr>'
    )


LEGACY_FORECLOSURE_HEADER = '<tr><td>Event ID</td><td>Bank</td><td>Location</td><td>Date</td><td>Price</td><td></td></tr>'
CURRENT_FORECLOSURE_HEADER = (
    '<thead><tr><th>Listing ID</th><th>Institution Name</th><th>Property Details</th>'
    '<th>Application Deadline</th><th>Auction Date</th><th>Reserve Price</th><th>View Details</th></tr></thead>'
)


def foreclosure_row_current(listing_id, asset_type, locality, auction_day=FUTURE, price='1850000', bank='Union Bank of India'):
    """Layout served since Nov 2026: extra Application Deadline column, dd-mm-YYYY dates, multi-line details."""
    deadline = auction_day - timedelta(days=2)
    return (
        f'<tr><td>{listing_id}</td><td>{bank}</td>'
        f'<td>{asset_type}\n            \n            in\n            \n            {locality},\n            \n            Ahmedabad</td>'
        f'<td>{deadline.strftime("%d-%m-%Y")}</td><td>{auction_day.strftime("%d-%m-%Y")}</td><td>{price}</td>'
        f'<td><a href="https://foreclosureindia.com/auction/ahmedabad/{listing_id}">View</a></td></tr>'
    )


def foreclosure_handler(rows, header=LEGACY_FORECLOSURE_HEADER):
    def handle(method, url, kwargs):
        page = str((kwargs.get('data') or {}).get('fields[page]', '1'))
        body = ''.join(rows) if page == '1' else ''
        return FakeResponse(payload={'searchresults': f'<table>{header}{body}</table>'})
    return handle


# --- eauctionsindia.com (Laravel HTML behind Cloudflare, fetched via EAuctionsClient) ------------

def eauctions_card(eid, title='eAuction Flat in Maninagar, Ahmedabad', auction_day=FUTURE, price='27,00,000.00'):
    return f"""
<div class="row mb-3"><div class="col-lg-3"><img class="cover-image" src="/storage/propertytypes/new-house.jpg"></div>
<div class="col-lg-9"><div class="row"><ul>
  <li><p class="text-dark me-4"><i class="fa fa-tag me-1"></i>Flat</p></li>
  <li><a href="javascript:void(0);"><span class="text-dark"><i class="fa fa-calendar-o me-1"></i>{auction_day:%d-%m-%Y} 11:00 AM</span></a></li>
</ul></div>
<div class="row"><a href="/properties/{eid}" class="text-dark"><p class="h5 font-weight-bold">{title}</p></a><p>Snippet</p></div>
<div class="row"><div class="d-flex"><div><span>Auction ID :# {eid}</span></div>
  <div class="ms-auto"><span>Reserve Price : ₹{price}</span></div></div></div>
</div></div>"""


def eauctions_detail(eid, bank='Axis Bank', borrower='Ramesh Patel', reserve='27,00,000.00', emd='2,70,000.00',
                     area='Maninagar', auction_day=FUTURE, category='Residential', property_type='Flat',
                     description='Flat No. B-12, 2nd Floor, Shanti Residency, Maninagar, Ahmedabad. Physical Possession'):
    def field(label, value):
        return f'<li><div class="d-flex"><strong class="mr-2">{label} : </strong><span>{value}</span></div></li>'
    return f"""<html><body>
<h1>{bank} {property_type} Auction in {area}, Ahmedabad</h1>
<div class="card"><div class="card-header"><p class="h5">Bank Details</p></div><div class="card-body"><ul>
  {field('Bank Name', f'<a href="/bank/x">{bank}</a>')}{field('Reserve Price', f'₹{reserve}')}{field('EMD', f'₹{emd}')}
  {field('Branch Name', 'Ahmedabad Branch')}{field('Service Provider', 'auctionfocus.in')}
</ul><strong class="mr-2">Contact Details : </strong><p><strong>Contact No: Mr. K. Mehta-9825011111</strong></p></div></div>
<div class="card"><div class="card-header"><p class="h5">Description</p></div><div class="card-body">
  <div class="mb-4"><p>{description}</p></div>
  <ul>{field('Province/State', 'Gujarat')}{field('City/Town', 'Ahmedabad')}{field('Area/Town', area)}</ul>
</div></div>
<div class="card"><div class="card-header"><p class="h5">Property Details</p></div><div class="card-body"><ul>
  {field('Borrower Name', borrower)}{field('Asset Category', f'<a href="/category/x">{category}</a>')}
  {field('Auction Type', 'SARFAESI Auction')}{field('Property Type', property_type)}
  {field('Auction Start Date', f'{auction_day:%d-%m-%Y} 11:00 AM')}{field('Auction End Time', f'{auction_day:%d-%m-%Y} 01:00 PM')}
  {field('Application Subbmision Date', f'{auction_day - timedelta(days=1):%d-%m-%Y} 05:00 PM')}
</ul></div></div>
<div class="card"><div class="card-header"><p class="h5">Downloads</p></div><div class="card-body"><ul>
  <li><strong class="mr-2">Sale Notice 1: </strong><span><a href="https://www.eauctionsindia.org/storage/properties/{eid}.pdf">file</a></span></li>
</ul></div></div>
</body></html>"""


class FakeEAuctionsClient:
    """Stands in for auctions.eauctionsindia_client.EAuctionsClient (Cloudflare already cleared)."""

    def __init__(self, cards, details):
        self.cards = cards
        self.details = details
        self.paths = []
        self.closed = False

    def get(self, path, params=None, xhr=False):
        self.paths.append(path)
        if path == '/search':
            return f'<html>{"".join(self.cards)}<ul class="pagination"></ul></html>'
        if path.startswith('/search/'):
            return '<html><ul class="pagination"></ul></html>'
        return self.details[int(path.rsplit('/', 1)[1])]

    def close(self):
        self.closed = True


def fake_eauctions(cards, details):
    """Patches DailyScraperService._eauctions_client to hand the job a FakeEAuctionsClient."""
    from auctions.daily_scraper import DailyScraperService
    client = FakeEAuctionsClient(cards, details)
    return client, mock.patch.object(DailyScraperService, '_eauctions_client', return_value=client)


def no_eauctions_clearance():
    from auctions.daily_scraper import DailyScraperService
    return mock.patch.object(DailyScraperService, '_eauctions_client', return_value=None)


# --- findauction.in (public listing cards + detail <dl> rows) ------------------------------------

def findauction_card(event_id, title='Shop in Odhav, Ahmedabad', building='Raghuvilla Avenue',
                     bank='PNB Housing Finance', price='25,86,000', auction_day=FUTURE, possession='Physical Possession'):
    url = f'https://findauction.in/auction/pnbhousing/{title.lower().replace(" ", "-").replace(",", "")}-{event_id}'
    bld = f'<div><div class="building-name"><span class="building-icon">🏢</span> {building}</div></div>' if building else ''
    return f"""
<div class="property-list"><div class="property-list-detail"><div class="property-title"><h5>
  <a class="linklist" href="{url}">{title}</a>{bld}
  <small><img alt="{bank}" src="/static/images/banklogo/x.png"/> {bank}</small></h5>
  <h6><div><svg class="icon icon-inr"></svg>{price}</div></h6></div>
  <ul class="ul_subdesc"><li><!-- Auction Date --> {auction_day:%d %b %Y} </li>
    <li class="emd">EMD <svg></svg>2,58,600</li><li>{possession}</li></ul>
  <div class="talk-to"><a class="linkview" href="{url}"><span>View Auction</span></a></div>
</div></div>"""


def findauction_detail(property_type='Shop', locality='Odhav, Ahmedabad', building='Raghuvilla Avenue',
                       bank='PNB Housing Finance', price='25,86,000', auction_day=FUTURE):
    def row(k, v):
        return f'<dl><dt>{k}</dt><dd>{v}</dd></dl>'
    day = auction_day.strftime('%a, %d %b %Y')
    return ('<html><body>'
            + row('Borrower Name', 'Mrs Unlock full borrower') + row('Bank Name', bank)
            + row('Property Type', property_type)
            + row('Location', 'The following information is not publicly accessible.')
            + row('Possession', 'Physical') + row('Building', building) + row('Locality', locality)
            + row('City', 'Ahmedabad') + row('Reserve Price', price) + row('Emd Amount', '2,58,600')
            + row('EMD submission', f'{(auction_day - timedelta(days=1)).strftime("%a, %d %b %Y")} 12:00 AM')
            + row('Auction Start Date & Time', f'{day} 02:00 PM') + row('Auction End Date & Time', f'{day} 03:00 PM')
            + '</body></html>')


def findauction_handler(cards, details, has_next=False):
    def handle(method, url, kwargs):
        if '/bank-property/' in url:
            if '/all/all/' in url:
                return FakeResponse(text='<html><ul class="pagination"></ul></html>')
            nxt = '<ul class="pagination"><li><a href="https://findauction.in/bank-property/ahmedabad/all/all/2">›</a></li></ul>'
            return FakeResponse(text=f'<html>{"".join(cards)}{nxt if has_next else ""}</html>')
        event_id = url.rsplit('-', 1)[-1]
        return FakeResponse(text=details[event_id]) if event_id in details else FakeResponse(status_code=404)
    return handle


# --- hecta.co (api.hecta.co propertyList1 + propertyDetailsById JSON) -----------------------------

def hecta_row(prop_id, title='Residential Flat in Radheshyam Apartment, Hirawadi, Ahmedabad',
              address='Flat No 302, 3rd Floor, Radheshyam Apartment, India Colony Road, Hirawadi, Ahmedabad',
              bank='Indian Overseas Bank', price=1700000, auction_day=FUTURE, city='Ahmedabad',
              category='Residential Flat', photo=True, **overrides):
    image = (f'https://hecta.blob.core.windows.net/hecta-website/property/{prop_id}/photo.jpg' if photo
             else 'https://hecta.blob.core.windows.net/hecta-website/2025/07/watermark-attachments/Residential Flat.jpg')
    row = {
        'prop_id': str(prop_id), 'id': prop_id, 'slug': f'listing-{prop_id}', 'title': title, 'address': address,
        'bank': bank, 'city': city, 'state': 'Gujarat', 'categories': category, 'reserve_price': price,
        'date': f'{auction_day.isoformat()}T00:00:00Z', 'possession_status': 'Physical', 'property_image': image,
        'borrower': 'Komal Plastics', 'latitude': 23.04, 'longitude': 72.63,
    }
    row.update(overrides)
    return row


def hecta_handler(rows, emd=170000, member_photos=None, member_token='member-token'):
    """`member_photos` maps prop_id -> all photos `propertyDetailsSlug` returns to a logged-in member."""
    def handle(method, url, kwargs):
        params = kwargs.get('params') or {}
        if url.endswith('/propertyList1'):
            return FakeResponse(payload={'success': True, 'data': rows, 'count': len(rows)})
        if url.endswith('/propertyDetailsSlug'):
            row = next((r for r in rows if r['slug'] == params.get('slug')), None)
            if not row:
                return FakeResponse(payload={'success': True, 'data': []})
            logged_in = (kwargs.get('headers') or {}).get('authorization') == f'Bearer {member_token}'
            photos = (member_photos or {}).get(row['prop_id']) or [row['property_image']]
            return FakeResponse(payload={'success': True, 'data': [{
                'primary_photo': photos if logged_in else photos[:1], 'total_photo_count': len(photos),
            }]})
        if url.endswith('/propertyDetailsById'):
            row = next((r for r in rows if r['prop_id'] == str(params.get('id'))), None)
            if not row:
                return FakeResponse(payload={'success': True, 'data': []})
            day = datetime.fromisoformat(row['date'][:10])
            return FakeResponse(payload={'success': True, 'data': [{
                'id': row['id'], 'title': row['title'], 'address': row['address'], 'bank_name': row['bank'],
                'reserve_price': row['reserve_price'], 'emd': emd, 'possession_status': row['possession_status'],
                'auction_date': (day - timedelta(hours=5, minutes=30)).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
                'application_date': (day - timedelta(days=2, hours=5, minutes=30)).strftime('%Y-%m-%dT%H:%M:%S.000Z'),
                'borrower_name': 'Komal Plastics', 'ao_name': 'Officer', 'ao_number': '9800000000',
            }]})
        return FakeResponse(status_code=404)
    return handle


# --- bankauctiondeals.com (api.bankauctiondeals.com/api/v1/properties JSON) -----------------------

def bankauctiondeals_item(listing_id, locality='Naroda', mandal='Asarva', bank='Capri Global Housing Finance Limited',
                          price=1890000, auction_day=FUTURE, district='Ahmedabad', subtype='Flat',
                          property_type='RESIDENTIAL', **overrides):
    item = {
        'listing_id': listing_id, 'slug': f'listing-{listing_id.lower()}', 'bank_name': bank,
        'property_type': property_type, 'property_subtype': subtype,
        'title': f'Residential {subtype} in {mandal}, {district} District, Gujarat — CGH',
        'reserve_price': float(price), 'emd_amount': float(price) / 10,
        'emd_last_date': f'{(auction_day - timedelta(days=2)).isoformat()}T12:30:00Z',
        'auction_date': f'{auction_day.isoformat()}T05:30:00Z', 'auction_end_date': f'{auction_day.isoformat()}T06:30:00Z',
        'status': 'UPCOMING', 'possession_status': None, 'locality': locality, 'mandal': mandal,
        'district': district, 'state': 'Gujarat', 'property_area': 96.12, 'area_unit': 'sq.mt', 'photo_urls': None,
    }
    item.update(overrides)
    return item


def bankauctiondeals_handler(items):
    def handle(method, url, kwargs):
        return FakeResponse(payload={'items': items, 'total': len(items), 'page': 1, 'per_page': 100, 'pages': 1})
    return handle


# --- auctiontiger.in (DataTables get-auction-data JSON) -------------------------------------------

def auctiontiger_row(row_id, asset, bank='RBL Bank Limited', price=1975000, auction_day=FUTURE, city='Ahmedabad'):
    return {'id': row_id, 'encrypted_id': f'enc{row_id}', 'bank': bank, 'asset': asset, 'city': city,
            'state': 'GUJARAT', 'price': float(price), 'price_display': '19.75 Lac ',
            'date': auction_day.strftime('%d %B %Y'), 'action': ' '}


def auctiontiger_handler(rows):
    def handle(method, url, kwargs):
        return FakeResponse(payload={'draw': 1, 'recordsTotal': 357983, 'recordsFiltered': len(rows), 'data': rows})
    return handle


# --- bidbazaar.co (server-rendered city pages + /p/<id> detail pages) ----------------------------

def bidbazaar_listing(listing_id, legal='Flat No. C-11, Chahat Residency, Mouje Vastral, Taluka Vatva, District Ahmedabad',
                      bank='Authum Investment & Infrastructure Ltd', price_text='₹18.50 L', auction_day=FUTURE,
                      official_url='https://www.bankeauctions.com/immovable-flat-ahmedabad-241097', sub_type='Flat',
                      title='Residential Flat in Ahmedabad, Gujarat'):
    return {'id': str(listing_id), 'legal': legal, 'bank': bank, 'price_text': price_text, 'day': auction_day,
            'official_url': official_url, 'sub_type': sub_type, 'title': title}


def bidbazaar_handler(listings):
    def card(l):
        return (f'<a class="bcard" href="/p/{l["id"]}"><div class="bcard-title">{l["title"]}</div>'
                f'<div class="bcard-loc">Ahmedabad, Gujarat</div><div class="bcard-row"><span class="bcard-rp">'
                f'{l["price_text"]}</span><span class="bcard-when">{l["day"].day} {l["day"]:%b %Y}</span></div></a>')

    def detail(l):
        when = f'{l["day"].day} {l["day"]:%b %Y}'
        rows = {'Reserve price': l['price_text'], 'EMD amount': '₹1.85 L', 'Auction starts': f'{when}, 11:00 am IST',
                'Auction ends': f'{when}, 1:00 pm IST', 'Bank': l['bank'], 'Property type': 'Residential',
                'Sub type': l['sub_type'], 'Event no.': '242287', 'Taluka / tehsil': 'Vatva'}
        table = ''.join(f'<tr><th>{k}</th><td>{v}</td></tr>' for k, v in rows.items())
        return (f'<html><main><h1>{l["title"]}</h1><p><a class="cta" href="https://example.test/notice.pdf">Sale notice (PDF)</a>'
                f'<a class="cta alt" href="{l["official_url"]}">View on the official portal</a></p>'
                f'<h2>Auction details</h2><table>{table}</table><h2>Legal description</h2><p>{l["legal"]}</p></main></html>')

    by_id = {l['id']: l for l in listings}

    def handle(method, url, kwargs):
        if '/browse/' in url:
            return FakeResponse(text=f'<html><main><div class="grid">{"".join(card(l) for l in listings)}</div></main></html>')
        listing = by_id.get(url.rsplit('/', 1)[-1])
        return FakeResponse(text=detail(listing)) if listing else FakeResponse(status_code=404)
    return handle


# --- xpertauction.com (/api/properties search + /api/properties/<id> detail JSON) ----------------

def xpertauction_item(item_id, address='Y-607, Umang Narol 8, Narol Ahmedabad- 382405',
                      bank='Asset Reconstruction Company (India) Limited', price=621000, auction_day=FUTURE,
                      borrower='Amraji Dharji Thakor', city='Ahmedabad', property_type='Independent House / Bungalow'):
    return {
        'id': item_id, 'slug': f'listing-{item_id}', 'accountName': borrower, 'clientName': bank, 'city': city,
        'location': f'{city}, Gujarat', 'state': 'Gujarat', 'reservePrice': f'{price:.2f}', 'propertyType': property_type,
        'propertyName': f'{property_type} in {city}, Gujarat', 'possessionType': 'Physical', 'forRent': False,
        'auctionDateRaw': f'{auction_day.isoformat()}T05:30:00.000Z',
        'emdDateRaw': f'{(auction_day - timedelta(days=2)).isoformat()}T11:30:00.000Z',
        '_details': {'clientFullName': bank, 'address': address, 'assetDesc': f'All that property being {address}',
                     'emdAmount': f'{price / 10:.2f}'},
    }


def xpertauction_handler(items):
    by_id = {str(i['id']): i for i in items}

    def handle(method, url, kwargs):
        if url.rstrip('/').endswith('/api/properties'):
            data = [{k: v for k, v in i.items() if k != '_details'} for i in items]
            return FakeResponse(payload={'ok': True, 'data': data, 'meta': {'totalRows': len(data), 'totalPages': 1}})
        item = by_id.get(url.rsplit('/', 1)[-1])
        if not item:
            return FakeResponse(status_code=404)
        return FakeResponse(payload={'ok': True, 'data': {'id': str(item['id']), 'details': item['_details']}})
    return handle


# --- eauctionsindia.com without Cloudflare clearance (link monitoring only) ----------------------

def link_page_handler(fragment, count, status_code=200):
    def handle(method, url, kwargs):
        links = ''.join(f'<a href="https://example.test{fragment}{i}">#{i}</a>' for i in range(count))
        return FakeResponse(status_code=status_code, text=f'<html>{links}</html>')
    return handle


DOMAINS = {
    'baanknet': 'https://baanknet.com/',
    'bankeauctions': 'https://www.bankeauctions.com/',
    'banksauctions': 'https://banksauctions.com/',
    'foreclosureindia': 'https://foreclosureindia.com/',
    'findauction': 'https://findauction.in/',
    'eauctionsindia': 'https://www.eauctionsindia.com/',
    'hecta': 'https://api.hecta.co/',
    'bankauctiondeals': 'https://api.bankauctiondeals.com/',
    'auctiontiger': 'https://www.auctiontiger.in/',
    'bidbazaar': 'https://bidbazaar.co/',
    'xpertauction': 'https://www.xpertauction.com/',
}


class FakePortals:
    """
    Patches StealthHttpClient.request so every portal URL is answered by a registered handler.
    Unregistered portals answer 503 (simulating an outage); requests are recorded in ``self.requests``.
    The real eauctionsindia client is disabled so FLARESOLVERR_URL / EAUCTIONS_* in the environment
    never trigger live traffic; eauctionsindia falls back to link monitoring through these handlers.
    """

    def __init__(self, **handlers):
        self.handlers = {DOMAINS[name]: h for name, h in handlers.items()}
        self.requests = []
        self._patch = mock.patch.object(StealthHttpClient, 'request', autospec=True, side_effect=self._route)
        self._no_clearance = no_eauctions_clearance()

    def _route(self, client, method, url, **kwargs):
        self.requests.append((method, url))
        for prefix, handler in self.handlers.items():
            if url.startswith(prefix):
                result = handler(method, url, kwargs)
                if isinstance(result, Exception):
                    raise result
                return result
        return FakeResponse(status_code=503, text='Service Unavailable')

    def __enter__(self):
        self._patch.start()
        self._no_clearance.start()
        return self

    def __exit__(self, *exc):
        self._no_clearance.stop()
        self._patch.stop()
        return False
