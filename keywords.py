with open('docs/research/BAO_CAO_PSO.md', 'r', encoding='utf-8', errors='replace') as f:
    s = f.read()
keywords = ['Kết luận', 'chương 3', ' kết luận', 'KHÁC LUẬT', 'mục', 'phương án', 'PSO', 'quy tắc', 'cố định']
for kw in keywords:
    count = s.count(kw)
    print(f'\"{kw}\": {count} lan xuat hien')