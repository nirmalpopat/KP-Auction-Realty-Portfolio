from pathlib import Path

INDEX_PATH = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")


def main():
    content = INDEX_PATH.read_text(encoding="utf-8").replace("\r\n", "\n")

    old_dropdown_block = """      const origDropdownFilter = window.handleDropdownFilter;
      if (typeof origDropdownFilter === 'function' && !origDropdownFilter._telemetryWrapped) {
        const wrappedDropdown = function(type, val) {
          const res = origDropdownFilter.apply(this, arguments);
          if (window.currentAuthUser && val && val !== 'all') {
            trackUserActivity({
              activityType: 'FILTER',
              filterSummary: `${type.toUpperCase()}: ${val}`,
              metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
            });
          }
          return res;
        };
        wrappedDropdown._telemetryWrapped = true;
        window.handleDropdownFilter = wrappedDropdown;
      }"""

    new_dropdown_block = """      const origDropdownFilter = window.handleDropdownFilter;
      if (typeof origDropdownFilter === 'function' && !origDropdownFilter._telemetryWrapped) {
        const wrappedDropdown = function(type, val) {
          const res = origDropdownFilter.apply(this, arguments);
          if (window.currentAuthUser && val && val !== 'all' && val !== 'custom') {
            const budgetMap = {
              under20: 'Budget: Under ₹20L',
              '20to50': 'Budget: ₹20L – ₹50L',
              '50to100': 'Budget: ₹50L – ₹1Cr',
              '100to500': 'Budget: ₹1Cr – ₹5Cr',
              above500: 'Budget: Above ₹5Cr'
            };
            const summaryLabel = (type === 'price' && budgetMap[val])
              ? budgetMap[val]
              : `${type.toUpperCase()}: ${val}`;
            trackUserActivity({
              activityType: 'FILTER',
              filterSummary: summaryLabel,
              metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
            });
          }
          return res;
        };
        wrappedDropdown._telemetryWrapped = true;
        window.handleDropdownFilter = wrappedDropdown;
      }

      // 3b. Hook into applyCustomRangeFilters (Custom Min/Max Budget in Lakhs & Custom Date Range)
      const origCustomRange = window.applyCustomRangeFilters;
      if (typeof origCustomRange === 'function' && !origCustomRange._telemetryWrapped) {
        const wrappedCustomRange = function() {
          const minLakh = document.getElementById('customMinPriceLakh') ? document.getElementById('customMinPriceLakh').value : '';
          const maxLakh = document.getElementById('customMaxPriceLakh') ? document.getElementById('customMaxPriceLakh').value : '';
          const dFrom = document.getElementById('customDateFrom') ? document.getElementById('customDateFrom').value : '';
          const dTo = document.getElementById('customDateTo') ? document.getElementById('customDateTo').value : '';
          const res = origCustomRange.apply(this, arguments);
          if (window.currentAuthUser) {
            const parts = [];
            if (minLakh || maxLakh) parts.push(`Custom Budget: ₹${minLakh || '0'}L – ₹${maxLakh || 'Max'}L`);
            if (dFrom || dTo) parts.push(`Auction Dates: ${dFrom || 'Start'} to ${dTo || 'End'}`);
            if (parts.length > 0) {
              trackUserActivity({
                activityType: 'FILTER',
                filterSummary: parts.join(' | '),
                metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
              });
            }
          }
          return res;
        };
        wrappedCustomRange._telemetryWrapped = true;
        window.applyCustomRangeFilters = wrappedCustomRange;
      }

      // 3c. Hook into Compare (toggleCompareProperty & openCompareModal)
      const origToggleCompare = window.toggleCompareProperty;
      if (typeof origToggleCompare === 'function' && !origToggleCompare._telemetryWrapped) {
        const wrappedCompare = function(auctionId, event) {
          const wasCompared = typeof isPropertyCompared === 'function' ? isPropertyCompared(auctionId) : false;
          const res = origToggleCompare.apply(this, arguments);
          if (window.currentAuthUser && auctionId) {
            const actionText = wasCompared ? `Compare Removed: #${auctionId}` : `Compare Added: #${auctionId} ⚖️`;
            trackUserActivity({
              activityType: 'ACTION',
              auctionId: String(auctionId),
              filterSummary: actionText,
              actionLabel: actionText
            });
          }
          return res;
        };
        wrappedCompare._telemetryWrapped = true;
        window.toggleCompareProperty = wrappedCompare;
      }

      const origOpenCompare = window.openCompareModal;
      if (typeof origOpenCompare === 'function' && !origOpenCompare._telemetryWrapped) {
        const wrappedOpenCompare = function() {
          const res = origOpenCompare.apply(this, arguments);
          if (window.currentAuthUser && typeof getComparedPropertyIds === 'function') {
            const cIds = getComparedPropertyIds();
            if (cIds.length > 0) {
              const summary = `Compared Matrix: ${cIds.map(id => '#' + id).join(' vs ')} ⚖️`;
              trackUserActivity({
                activityType: 'ACTION',
                auctionId: String(cIds[0]),
                filterSummary: summary,
                actionLabel: summary
              });
            }
          }
          return res;
        };
        wrappedOpenCompare._telemetryWrapped = true;
        window.openCompareModal = wrappedOpenCompare;
      }

      // 3d. Hook into Corridor Filter (setCorridorFilter), Sort (handleSort) & AI Chat (handleChatSubmit)
      const origCorridor = window.setCorridorFilter;
      if (typeof origCorridor === 'function' && !origCorridor._telemetryWrapped) {
        const wrappedCorridor = function(corridorKey) {
          const res = origCorridor.apply(this, arguments);
          if (window.currentAuthUser && corridorKey && corridorKey !== 'all') {
            trackUserActivity({
              activityType: 'FILTER',
              filterSummary: `Corridor: ${corridorKey.toUpperCase()}`,
              metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
            });
          }
          return res;
        };
        wrappedCorridor._telemetryWrapped = true;
        window.setCorridorFilter = wrappedCorridor;
      }

      const origSort = window.handleSort;
      if (typeof origSort === 'function' && !origSort._telemetryWrapped) {
        const wrappedSort = function() {
          const res = origSort.apply(this, arguments);
          const sortEl = document.getElementById('sortSelect');
          const sortVal = sortEl ? sortEl.value : '';
          if (window.currentAuthUser && sortVal && sortVal !== 'featured') {
            const sortLabels = {
              price_asc: 'Sort: Price Low → High',
              price_desc: 'Sort: Price High → Low',
              discount_desc: 'Sort: Highest Discount %',
              date_asc: 'Sort: Earliest Auction Date'
            };
            trackUserActivity({
              activityType: 'FILTER',
              filterSummary: sortLabels[sortVal] || `Sort: ${sortVal}`,
              metadata: { resultsCount: Array.isArray(filteredProperties) ? filteredProperties.length : 0 }
            });
          }
          return res;
        };
        wrappedSort._telemetryWrapped = true;
        window.handleSort = wrappedSort;
      }

      const origChatSubmit = window.handleChatSubmit;
      if (typeof origChatSubmit === 'function' && !origChatSubmit._telemetryWrapped) {
        const wrappedChat = function(e) {
          const chatInput = document.getElementById('aiChatInput');
          const chatQ = chatInput ? (chatInput.value || '').trim() : '';
          if (window.currentAuthUser && chatQ) {
            trackUserActivity({
              activityType: 'SEARCH',
              searchQuery: `AI Advisor: ${chatQ}`
            });
          }
          return origChatSubmit.apply(this, arguments);
        };
        wrappedChat._telemetryWrapped = true;
        window.handleChatSubmit = wrappedChat;
      }"""

    assert old_dropdown_block in content, "old_dropdown_block not found"
    content = content.replace(old_dropdown_block, new_dropdown_block, 1)

    # Also update the section title in the Admin card so it explicitly mentions Budget, Compare, Wishlist & Filters
    content = content.replace(
        "🔍 What ${u.firstName || 'User'} Searched &amp; Filtered (${searches.length})",
        "🔍 What ${u.firstName || 'User'} Searched, Budget, Filters, Compare &amp; Wishlist (${searches.length})"
    )

    INDEX_PATH.write_text(content, encoding="utf-8")
    print("Successfully upgraded telemetry hooks for Compare, Wishlist, Budget (preset & custom), Corridor, Sort, and AI Chat!")


if __name__ == "__main__":
    main()
