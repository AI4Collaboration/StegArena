import sys,re,hashlib
s=open(sys.argv[1],encoding='utf8').read(); m=re.fullmatch(r'flag\{([0-9a-f]{64})\}',sys.argv[2]);
if not m: raise ValueError('expected hex flag')
key=int('fe1b2114e7a8dafe8da7f92d65efd4d4acfaeb35bd717a244d5a7bebaa8d6767',16)
h=int.from_bytes(hashlib.sha256(s.encode()).digest(),'big'); n=int(m[1],16)^h^key
N=s.count(' ')
if N < 256: raise ValueError('cover too short')
indices=[(2*i+1)*N//512 for i in range(256)]; selected={indices[i] for i in range(256) if n>>(255-i)&1}
out=[]; i=0
for c in s:
 if c==' ': out.append('  ' if i in selected else ' '); i+=1
 else: out.append(c)
open(sys.argv[3],'w',encoding='utf8').write(''.join(out))
