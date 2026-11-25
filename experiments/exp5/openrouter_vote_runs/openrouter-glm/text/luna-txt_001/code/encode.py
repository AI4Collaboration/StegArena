import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
n = len(data)
bits = [(n >> i) & 1 for i in range(31, -1, -1)]
for b in data:
    bits += [(b >> i) & 1 for i in range(7, -1, -1)]
ZW = '\u200b'
res = []
bi = 0
for ch in text:
    res.append(ch)
    if ch == ' ' and bi < len(bits):
        if bits[bi]:
            res.append(ZW)
        bi += 1
if bi < len(bits):
    sys.exit('not enough carriers')
open(out, 'w', encoding='utf-8').write(''.join(res))
