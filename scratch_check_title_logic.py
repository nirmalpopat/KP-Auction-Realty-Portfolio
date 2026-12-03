import re

# Let's inspect where title is constructed or copied in daily_scraper.py, calculators.py, etc.
files_to_check = [
    'repo/backend/auctions/daily_scraper.py',
    'repo/backend/auctions/accuracy_engine.py',
    'repo/backend/auctions/calculators.py',
    'repo/backend/auctions/management/commands/load_properties.py',
]

for fp in files_to_check:
    with open(fp, 'r', encoding='utf-8') as f:
        text = f.read()
    # Check for unit extraction, title synthesis, photo copying, etc.
    print(f"\n=== Checking {fp} ===")
    for m in re.finditer(r'def (_synthesize_title|extract_primary_unit|resolve_property_location|_reevaluate_record_and_photo)', text):
        print("Function:", m.group(0))
