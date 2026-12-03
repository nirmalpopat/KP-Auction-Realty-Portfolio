with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

start_idx = None
end_idx = None
for i, line in enumerate(lines):
    if 'function renderCards(' in line:
        start_idx = i
    if start_idx is not None and i > start_idx and 'function openDetailModal' in line:
        end_idx = i
        break

print(f"renderCards starts at line {start_idx+1}, openDetailModal starts at line {end_idx+1}")
print("Lines count:", end_idx - start_idx)
