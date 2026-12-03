with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if 'function openDetailModal' in line:
        print("".join(lines[i:i+60]))
        break
