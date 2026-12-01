import io
import re

p = r'docs/research/BAO_CAO_PSO.md'
s = io.open(p, encoding='utf-8').read()

# Find and replace all display math blocks [content]
# We'll process each block and replace with plain text

# Block 1: X = [CPU_1, RAM_1, ..., CPU_N, RAM_N]
# After previous edits, this may already be fixed. Let's just replace if still present.
patterns = [
    (r'\\\[ X = \[CPU_1, RAM_1, .\., CPU_N, RAM_N\] \\]', 'X = [CPU_1, RAM_1, \ldots, CPU_N, RAM_N]'),
    (r'\\\[ v_i\\^{d}(t+1) = w \\\\cdot v_i\\^{d}(t) + c_1 r_1 \\\\left(p_i\\^{d} - x_i\\^{d}(t)\\\\) + c_2 r_2 \\\\left(g\\^{d} - x_i\\^{d}(t)\\\\) \\]', 
     'v_i^{d}(t+1) = w \\cdot v_i^{d}(t) + c_1 r_1 (p_i^{d} - x_i^{d}(t)) + c_2 r_2 (g^{d} - x_i^{d}(t))'),
    (r'\\\[ x_i\\^{d}(t+1) = x_i\\^{d}(t) + v_i\\^{d}(t+1)\\]', 'x_i^{d}(t+1) = x_i^{d}(t) + v_i^{d}(t+1)'),
    (r'\\\[ X_i = \\[CPU_{i,1}, RAM_{i,1}, CPU_{i,2}, RAM_{i,2}, .\., CPU_{i,N}, RAM_{i,N}\\] \\]', 
     'X_i = [CPU_{i,1}, RAM_{i,1}, \ldots, CPU_{i,N}, RAM_{i,N}]'),
    (r'\\\[ X_i = \\[CPU_{be}, RAM_{be}, CPU_{db}, RAM_{db}\\] \\]', 'X_i = [CPU_{be}, RAM_{be}, CPU_{db}, RAM_{db}]'),
    (r'\\\[ CPU = \\\\left\\\\lceil \\\\frac{peak\\\\_CPU \\\\times 1\\\\,15}{0\\\\,25} \\\\right\\\\rceil \\\\times 0\\\\,25\\\]', 
     'CPU = ceil(peak_CPU \times 1.5 / 0.25) \times 0.25'),
    (r'\\\[ RAM = \\\\left\\\\lceil \\\\frac{peak\\\\_WS \\\\times 1\\\\,3}{128} \\\\right\\\\rceil \\\\times 128\\]', 
     'RAM = ceil(peak_WS \times 1.3 / 128) \times 128'),
    (r'\\\[ R = \\\\frac{1}{2}\\\\left(\\\\frac{CPU}{4} + \\\\frac{RAM}{4096}\\\\right)\\]', 'R = 1/2 (CPU/4 + RAM/4096)'),
    (r'\\\[ T_{hoàn vốn} = \\\\frac{T_{tìm kiếm}}{\\\\Delta R / R_{baseline}}\\\\n= \\\\frac{T_{tìm kiếm}}{1 - R_{PSO}/R_{ba}} \\]', 
     'T_ho_quan = T_tim_kiem / (1 - R_PSO / R_baseline)'),
]

for pattern, replacement in patterns:
    # Count occurrences before
    cnt_before = len(re.findall(pattern, s, flags=re.DOTALL))
    s = re.sub(pattern, replacement, s, flags=re.DOTALL)
    cnt_after = len(re.findall(pattern, s, flags=re.DOTALL))
    print(f'Pattern: {pattern[:30]}... -> replaced {cnt_before} -> remaining {cnt_after}')

# Now remove any leftover \ [ or \) 
# Simple approach: just delete all \ characters that are part of math escaping
# But be careful not to delete legitimate backslashes in other contexts
# Let's just check for any remaining \[ and remove them
while '[' in s and s.count('[') > 0:
    # Just find and remove any [ that is preceded by \
    # Actually, let's just do a simple replace of \\[ with [
    s = s.replace('\\\\[', '[')
    s = s.replace('\\\\]', ']')
    s = s.replace('\\\\(', '(')
    s = s.replace('\\\\', ')')

# Save file
io.open(p, 'w', encoding='utf-8').write(s)
print('File saved')
print(f'Check remaining \lbrack: {s.count(chr(91))}')  # [
print(f'Check remaining \\(: {s.count(chr(40))}')  # (