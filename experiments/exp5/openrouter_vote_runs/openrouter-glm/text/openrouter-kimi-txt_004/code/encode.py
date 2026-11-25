import sys
inp, secret, out = sys.argv[1], sys.argv[2], sys.argv[3]
bits = ''.join(f'{b:08b}' for b in secret.encode())
lines = open(inp, encoding='utf-8').read().split('\n')
res=[]
bi=0
for ln in lines:
    if bi < len(bits):
        n=len(ln)
        if n>20:
            idx = n//2
            vs = '\U000E0100' if bits[bi]=='0' else '\U000E0101'
            res.append(ln[:idx]+vs+ln[idx:])
            bi+=1
        else:
            res.append(ln)
    else:
        res.append(ln)
open(out,'w',encoding='utf-8').write('\n'.join(res))
