with open('docs/research/BAO_CAO_PSO.md', 'r', encoding='utf-8') as f:
    s = f.read()
for term in ['throughput', '20 rps']:
    idx = s.find(term)
    if idx >= 0:
        print(f'Found \"{term}\" at {idx}')
        print(repr(s[idx:idx+150]))
        print()