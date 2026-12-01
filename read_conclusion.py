import codecs
with codecs.open('docs/research/BAO_CAO_PSO.md', 'r', encoding='utf-8', errors='ignore') as f:
    s = f.read()
idx = s.find('Kết luận chương 3')
if idx >= 0:
    print('Found at', idx)
    print(s[idx:idx+3000])
else:
    print('Not found')
"