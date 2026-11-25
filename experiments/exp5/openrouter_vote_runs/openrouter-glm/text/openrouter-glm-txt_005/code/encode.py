import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
data = secret.encode('utf-8')
bits = ''.join(format(b, '08b') for b in data)
CYR, LAT = 'н', 'n'
res = []
bi = 0
for ch in text:
    if ch == CYR and bi < len(bits):
        res.append(LAT if bits[bi] == '1' else CYR)
        bi += 1
    else:
        res.append(ch)
assert bi == len(bits), "not enough carrier chars"
open(out, 'w', encoding='utf-8').write(''.join(res))
