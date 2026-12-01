import re
with open('docs/research/BAO_CAO_PSO.md', 'r', encoding='utf-8', errors='replace') as f:
    s = f.read()
for pattern in ['0,532', '0,480', '0,4441', '0.532', '0.480', '0.4441']:
    matches = re.findall(pattern, s)
    print(f'Pattern \"{pattern}\": {matches}')