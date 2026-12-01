with open('docs/research/BAO_CAO_PSO.md', 'r', encoding='utf-8', errors='ignore') as f:
    s = f.read()
checks = [
    'Kết luận dựa trên thực nghiệm pilot 24 eval PSO',
    'P95 median',
    '151,43 ms',
    '1792 MB',
    '0,4441',
]
for kw in checks:
    found = kw in s
    print(f'\"{kw}\": {\"FOUND\" if found else \"NOT FOUND\"}')
"