from docx import Document
doc = Document('docs/research/BAO_CAO_PSO.docx')
print('Paragraphs:', len(doc.paragraphs))
print('Tables:', len(doc.tables))
txt = '\n'.join([p.text for p in doc.paragraphs])
keys = ['Cố định', 'Quy tắc', 'PSO', '0,532', '0,480', '0,4441']
for k in keys:
    found = k in txt
    print(f'Key "{k}": {"FOUND" if found else "NOT FOUND"}')