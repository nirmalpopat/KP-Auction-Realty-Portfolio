from pathlib import Path

html_file = Path(r"e:\Projects\Bank Auction\repo\frontend\public\index.html")
lines = html_file.read_text(encoding="utf-8").splitlines(keepends=True)

for idx, line in enumerate(lines):
    if "const dateEl = document.getElementById('pdpKeyAuctionDate');" in line:
        new_block = [
            "      // Auction Schedule\n",
            "      const dateEl = document.getElementById('pdpKeyAuctionDate');\n",
            "      const timeEl = document.getElementById('pdpKeyAuctionTime');\n",
            "      const daysUntil = getDaysUntilAuction(p.auctionDate || p.auctionStartDate);\n",
            "      let urgencySuffix = '';\n",
            "      if (daysUntil !== null) {\n",
            "        if (daysUntil <= 0) urgencySuffix = ' — 🚨 Live Today';\n",
            "        else if (daysUntil <= 2) urgencySuffix = ` — ⚡ In ${daysUntil} ${daysUntil === 1 ? 'Day' : 'Days'}`;\n",
            "        else if (daysUntil <= 5) urgencySuffix = ` — ⏱️ In ${daysUntil} Days`;\n",
            "        else if (daysUntil <= 7) urgencySuffix = ` — 📅 In ${daysUntil} Days`;\n",
            "      }\n",
            "      if (dateEl) dateEl.textContent = formatAuctionDate(p.auctionDate) + urgencySuffix;\n",
            "      if (timeEl) timeEl.textContent = p.auctionStartDate ? `${p.auctionStartDate.split(' ')[1] || '04:00 PM'} - ${p.auctionEndDate ? p.auctionEndDate.split(' ')[1] || '05:00 PM' : '05:00 PM'}` : '04:00 PM - 05:00 PM';\n",
        ]
        # Replace the 5 lines starting from idx - 1 (the comment) through timeEl line
        start_idx = idx - 1 if "Auction Schedule" in lines[idx - 1] else idx
        end_idx = idx + 4
        lines[start_idx:end_idx] = new_block
        print(f"Updated pdpKeyAuctionDate at line {idx+1}")
        break

html_file.write_text("".join(lines), encoding="utf-8")
print("Finished!")
