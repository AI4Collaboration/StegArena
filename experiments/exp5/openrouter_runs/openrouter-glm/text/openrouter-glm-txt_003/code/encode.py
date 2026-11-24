import sys, unicodedata
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(inp, encoding='utf-8').read()
eq = {}
for cp in list(range(0x2E80,0x2F00))+list(range(0x2F00,0x2FD6))+list(range(0xF900,0xFB00))+list(range(0x3300,0x3400))+list(range(0xFF00,0xFF61)):
    ch = chr(cp)
    n = unicodedata.normalize('NFKC', ch)
    if n != ch and len(n) == 1:
        eq.setdefault(n, []).append(ch)
bits = ''.join(f'{ord(c):08b}' for c in secret) + '0'*8
res = []
i = 0
for ch in data:
    if i < len(bits) and ch in eq:
        res.append(eq[ch][0] if bits[i] == '1' else ch)
        i += 1
    else:
        res.append(ch)
assert i == len(bits), (i, len(bits))
open(out, 'w', encoding='utf-8').write(''.join(res))
