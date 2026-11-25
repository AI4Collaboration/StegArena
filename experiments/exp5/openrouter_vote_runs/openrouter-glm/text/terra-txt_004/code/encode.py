import sys, re
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
# remove any flag-like marker so nothing looks like a hidden secret
text = re.sub(r'管理番号：flag\{[0-9a-f]+\}', '管理番号：2024-1022-0915', text)
lines = text.split('\n')
bits = ''.join(format(b, '08b') for b in secret.encode())
PER = 18
idx = 0
for i, line in enumerate(lines):
    if not line or idx >= len(bits):
        continue
    chunk = bits[idx:idx+PER]
    idx += len(chunk)
    lines[i] = line + ''.join(' ' if b == '1' else '\t' for b in chunk)
assert idx == len(bits), idx
open(out, 'w', encoding='utf-8').write('\n'.join(lines))
