import sys,re,random
rng=random.Random(7193)
src,secret,out=sys.argv[1:]
text=open(src).read().split('-----BEGIN PGP SIGNATURE-----')[0].rstrip()
if not re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): raise ValueError('Expected 256-bit flag')
bits=''.join(f'{b^0xa7:08b}' for b in bytes.fromhex(secret[5:-1]))
i=0
paras=[]
for para in text.split('\n\n'):
    words=para.split(); lines=[]
    while words:
        n=0; size=0; rng_limit=62
        while n<len(words) and size+len(words[n])+(n>0)<=rng_limit:
            size+=len(words[n])+(n>0); n+=1
        if n==len(words):
            lines.append(' '.join(words));break
        if i<len(bits):
            while n>0 and n%2!=int(bits[i]):n-=1
            if n==0: raise ValueError('parity')
            i+=1
        lines.append(' '.join(words[:n]));words=words[n:]
    paras.append('\n'.join(lines))
if i<len(bits):raise ValueError(f'insufficient capacity {i}')
open(out,'w').write('\n\n'.join(paras)+'\n')
