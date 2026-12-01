import sys
try:
    with open('docs/research/BAO_CAO_PSO.md', 'r', encoding='utf-8') as f:
        s = f.read()
    idx = s.find('Kết luận chương 3')
    if idx >= 0:
        print('Found at position', idx)
        # Print the section
        section = s[idx:idx+2000]
        # Try to encode properly
        try:
            print(section.encode('utf-8').decode('utf-8')[:2000])
        except:
            print(section[:2000])
    else:
        print('Kết luận chương 3 not found')
        # Try to find related content
        idx2 = s.find('Kết luận')
        if idx2 >= 0:
            print('Found Kết luận at', idx2)
            print(s[idx2:idx2+500])
except Exception as e:
    print('Error:', e)
"