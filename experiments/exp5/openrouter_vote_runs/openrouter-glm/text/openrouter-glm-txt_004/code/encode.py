import sys, zlib, base64
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(inp, encoding='utf-8').read().split('\n')
raw = zlib.compress(secret.encode(), 9)[2:-4]
h = base64.b16encode(raw).decode()
bits = ''.join('01'[int(c,16)>>3] + '01'[int(c,16)&1] for c in h) + '00'
res = []
bi = 0
for line in lines:
    if bi < len(bits) and line.strip():
        b = bits[bi:bi+4].ljust(4,'0'); bi += 4
        res.append(line + ''.join('\t' if c=='1' else ' ' for c in b))
    else:
        res.append(line)
assert bi >= len(bits), (bi, len(bits))
open(out,'w',encoding='utf-8').write('\n'.join(res))
