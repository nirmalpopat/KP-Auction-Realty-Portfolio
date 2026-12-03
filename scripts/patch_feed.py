with open(r'e:\Projects\Bank Auction\repo\frontend\public\index.html', 'r', encoding='utf-8') as f:
    text = f.read()

target = """        renderCards(filteredProperties.slice(0, visibleCount), false);
        updateFeedStatus();
      } else if (propIndexInFiltered >= visibleCount) {
        // 3. Expand visibleCount to include this property in the DOM
        visibleCount = Math.min(filteredProperties.length, propIndexInFiltered + 6);
        renderCards(filteredProperties.slice(0, visibleCount), false);
        updateFeedStatus();
      }"""

replacement = """        renderCards(filteredProperties.slice(0, visibleCount), false);
        if (typeof updateFeedStatus === 'function') updateFeedStatus();
      } else if (propIndexInFiltered >= visibleCount) {
        // 3. Expand visibleCount to include this property in the DOM
        visibleCount = Math.min(filteredProperties.length, propIndexInFiltered + 6);
        renderCards(filteredProperties.slice(0, visibleCount), false);
        if (typeof updateFeedStatus === 'function') updateFeedStatus();
      }"""

norm_t = target.replace('\r\n', '\n')
norm_r = replacement.replace('\r\n', '\n')
norm_text = text.replace('\r\n', '\n')

if norm_t in norm_text:
    new_text = norm_text.replace(norm_t, norm_r)
    with open(r'e:\Projects\Bank Auction\repo\frontend\public\index.html', 'w', encoding='utf-8') as f:
        f.write(new_text)
    print("SUCCESS")
else:
    print("NOT FOUND")
