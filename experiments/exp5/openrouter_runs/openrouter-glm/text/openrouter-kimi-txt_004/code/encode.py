import sys, unicodedata
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
text = open(inp, encoding='utf-8').read()
hexpart = secret.strip()[5:-1]
bits = ''.join(f'{int(c,16):04b}' for c in hexpart)
assert len(bits)==256
res=[]; bi=0
for c in text:
    d=unicodedata.decomposition(c)
    if bi<len(bits) and d and len(d.split())==2 and d.split()[1] in ('3099','309A'):
        base,comb=d.split()
        if bits[bi]=='1':
            res.append(chr(int(base,16))+chr(int(comb,16)))
        else:
            res.append(c)
        bi+=1
    else:
        res.append(c)
assert bi>=256, bi
open(out,'w',encoding='utf-8').write(''.join(res))
