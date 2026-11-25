import sys, re
src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
data = open(src, encoding='utf-8').read()
bits = ''.join(format(b,'08b') for b in secret.encode('utf-8'))
pat = re.compile(r'(?=(die|der|und|ein|ich|den))')
positions = [m.start(1) for m in pat.finditer(data)]
assert len(positions) >= len(bits), (len(positions), len(bits))
res = list(data)
for i, p in enumerate(positions[:len(bits)]):
    if bits[i]=='1':
        res[p] = res[p].upper()
open(out,'w',encoding='utf-8').write(''.join(res))
