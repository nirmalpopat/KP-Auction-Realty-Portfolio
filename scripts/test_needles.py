with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

header_needle = 'toggleTheme()'
print('Header needle found:', header_needle in content)

filter_needle = "setFilter('all')"
print('Filter needle found:', filter_needle in content)

render_needle = 'function renderCards(props, isAppend = false) {'
print('Render needle found:', render_needle in content)

open_detail_needle = 'function openDetailModal(auctionId) {'
print('Open detail needle found:', open_detail_needle in content)
