with open('index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("--- Start of renderCards ---")
print("".join(lines[2315:2350]))
print("--- End of section before openDetailModal ---")
print("".join(lines[2880:2905]))
