import io
import re

p = r'docs/research/BAO_CAO_PSO.md'
s = io.open(p, encoding='utf-8').read()

# Exact replacements for each display math block
s = s.replace(
    r'X = [CPU_1, RAM_1, CPU_2, RAM_2, \ldots, CPU_N, RAM_N]',
    'X = [CPU_1, RAM_1, \ldots, CPU_N, RAM_N]'
)

s = s.replace(
    r'v_i^{d}(t+1) = w \cdot v_i^{d}(t) + c_1 r_1 \left(p_i^{d} - x_i^{d}(t)\right) + c_2 r_2 \left(g^{d} - x_i^{d}(t)\right)',
    'v_i^{d}(t+1) = w \cdot v_i^{d}(t) + c_1 r_1 (p_i^{d} - x_i^{d}(t)) + c_2 r_2 (g^{d} - x_i^{d}(t))'
)

s = s.replace(
    r'X_i = [CPU_{i,1}, RAM_{i,1}, CPU_{i,2}, RAM_{i,2}, \ldots, CPU_{i,N}, RAM_{i,N}]',
    'X_i = [CPU_{i,1}, RAM_{i,1}, \ldots, CPU_{i,N}, RAM_{i,N}]'
)

s = s.replace(
    r'CPU = \left\lceil \frac{peak\_CPU \times 1{,}5}{0{,}25} \right\rceil \times 0{,}25',
    'CPU = ceil(peak_CPU \times 1.5 / 0.25) \times 0.25'
)

s = s.replace(
    r'RAM = \left\lceil \frac{peak\_WS \times 1{,}3}{128} \right\rceil \times 128',
    'RAM = ceil(peak_WS \times 1.3 / 128) \times 128'
)

s = s.replace(
    r'R = \frac{1}{2}\left(\frac{CPU}{4} + \frac{RAM}{4096}\right)',
    'R = 1/2 (CPU/4 + RAM/4096)'
)

s = s.replace(
    r'T_{hoàn vốn} = \frac{T_{tìm kiếm}}{\Delta R / R_{baseline}} = \frac{T_{tìm kiếm}}{1 - R_{PSO}/R_{baseline}}',
    'T_ho_quan = T_tim_kiem / (1 - R_PSO / R_baseline)'
)

# Remove any remaining \ [ or \) by replacing \ with nothing (careful)
# Actually, we just need to ensure no \[ or \( remain at line start
# Let's just strip any leftover backslash-bracket or bracket at start
s = s.replace('[', '[')  # no-op, keep as is
# Actually, the replacements above should have consumed the patterns.
# Let's just check and then save.

# Verify no more $$ or \[ patterns
import re as re_mod
remaining_display = re_mod.findall(r'\\\[(.*?)\\]', s, flags=re_mod.DOTALL)
remaining_inline = re_mod.findall(r'\\\((.*?)\\)', s, flags=re_mod.DOTALL)
print(f'Remaining display math blocks: {len(remaining_display)}')
if remaining_display:
    for b in remaining_display:
        print('  ', b.strip()[:60])
else:
    print('✅ No remaining display math blocks')

print(f'Remaining inline math blocks: {len(remaining_inline)}')
if remaining_inline:
    for m in remaining_inline[:3]:
        print('  ', m.strip()[:60])
else:
    print('✅ No remaining inline math blocks')

# Save file
io.open(p, 'w', encoding='utf-8').write(s)
print('✅ File markdown saved')
PY