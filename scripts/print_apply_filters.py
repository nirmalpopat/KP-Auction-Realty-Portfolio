with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'function applyFiltersAndSort' in line:
        print("".join(lines[i:i+45]))
        break
