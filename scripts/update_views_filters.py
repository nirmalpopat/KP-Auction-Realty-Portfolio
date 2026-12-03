from pathlib import Path

views_file = Path(r"e:\Projects\Bank Auction\repo\backend\auctions\views.py")
text = views_file.read_text(encoding="utf-8")
text = text.replace("\r\n", "\n")

target1 = """        # Category
        category = request.query_params.get('category', '').lower()"""

replace1 = """        # City
        city = request.query_params.get('city', '').strip()
        if city and city.lower() != 'all':
            qs = qs.filter(
                Q(city__icontains=city) |
                Q(title__icontains=city) |
                Q(branch__icontains=city) |
                Q(description__icontains=city)
            )

        # Category
        category = request.query_params.get('category', '').lower()"""

target2 = """                qs = qs.filter(pk__in=matching_pks)
            except ValueError:
                pass"""

replace2 = """                qs = qs.filter(pk__in=matching_pks)
            except ValueError:
                pass

        # Date Range Filter (?date_from=2026-10-25&date_to=2026-11-05 or DD-MM-YYYY)
        date_from = request.query_params.get('date_from') or request.query_params.get('fromDate')
        date_to = request.query_params.get('date_to') or request.query_params.get('toDate')
        if date_from or date_to:
            matching_date_pks = []
            dt_from = PropertySerializer.parse_auction_datetime(date_from) if date_from else None
            dt_to = PropertySerializer.parse_auction_datetime(date_to) if date_to else None
            for p_obj in qs:
                p_dt = PropertySerializer.parse_auction_datetime(p_obj.auction_date or p_obj.auction_start_date)
                if p_dt:
                    p_d = p_dt.date()
                    if dt_from and p_d < dt_from.date():
                        continue
                    if dt_to and p_d > dt_to.date():
                        continue
                    matching_date_pks.append(p_obj.pk)
            qs = qs.filter(pk__in=matching_date_pks)"""

if target1 in text:
    text = text.replace(target1, replace1, 1)
    print("Added City filter to views.py")
else:
    print("target1 not found in views.py")

if target2 in text:
    text = text.replace(target2, replace2, 1)
    print("Added Date Range filter to views.py")
else:
    print("target2 not found in views.py")

views_file.write_text(text, encoding="utf-8")
print("Finished updating views.py")
