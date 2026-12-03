import os
import re

INDEX_FILE = r"E:\Projects\Bank Auction\index.html"

with open(INDEX_FILE, 'r', encoding='utf-8') as f:
    code = f.read()

# Check where applyFiltersAndSort is
print("applyFiltersAndSort found:", "function applyFiltersAndSort" in code)
print("renderCards found:", "function renderCards" in code)
print("openDetailModal found:", "function openDetailModal" in code)
print("loadProperties found:", "async function loadProperties" in code)
