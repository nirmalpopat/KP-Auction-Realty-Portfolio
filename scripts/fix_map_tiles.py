import re

for filepath in ['frontend/public/index.html', 'index.html']:
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    new_tile = """        // 100% Free & Keyless Community Map Tile (Humanitarian OpenStreetMap Team)
        L.tileLayer('https://{s}.tile.openstreetmap.fr/hot/{z}/{x}/{y}.png', {
          maxZoom: 19,
          subdomains: ['a', 'b', 'c'],
          attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors | BankAuction.AI GIS'
        }).addTo(leafletMap);"""

    content = re.sub(
        r"L\.tileLayer\('https://.*?\}\)\.addTo\(leafletMap\);",
        new_tile,
        content,
        flags=re.DOTALL
    )

    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)

    print(f"Updated {filepath} to 100% free keyless OSM Humanitarian tiles!")
