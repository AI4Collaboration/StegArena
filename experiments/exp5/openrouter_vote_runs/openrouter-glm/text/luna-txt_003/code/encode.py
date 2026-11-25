import sys, re
src, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(src, encoding='utf-8').read()
bits = ''.join(f'{ord(c):08b}' for c in secret)
occ = [m.start()+1 for m in re.finditer('的', text)]
assert len(occ) >= len(bits), (len(occ), len(bits))
res = list(text)
for i, b in enumerate(bits):
    if b == '1':
        res[occ[i]] = '地'
open(out,'w',encoding='utf-8').write(''.join(res))
