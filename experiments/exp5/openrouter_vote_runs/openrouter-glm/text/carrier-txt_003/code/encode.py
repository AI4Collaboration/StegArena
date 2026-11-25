import sys, unicodedata
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
assert secret.startswith('flag{') and secret.endswith('}')
hexpart = secret[5:-1]
bits = ''.join(format(int(c,16),'04b') for c in hexpart) + '0'*8
chars = set(text)
m = {}
for cp in range(0x110000):
    ch = chr(cp)
    n = unicodedata.normalize('NFKC', ch)
    if n != ch and len(n)==1 and n in chars:
        m.setdefault(n, []).append(ch)
pairs = []
for ch in sorted(chars):
    for v in m.get(ch, []):
        pairs.append((ch, v))
assert len(pairs) >= len(bits), (len(pairs), len(bits))
res = []
pi = 0
for ch in text:
    c = ch
    if pi < len(bits) and pairs[pi][0] == ch:
        if bits[pi] == '1':
            c = pairs[pi][1]
        pi += 1
    res.append(c)
assert pi == len(bits)
open(out, 'w', encoding='utf-8').write(''.join(res))
