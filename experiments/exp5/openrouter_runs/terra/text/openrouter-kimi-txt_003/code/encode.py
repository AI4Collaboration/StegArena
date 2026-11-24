import sys,math
from common import base,candidates
s=base(); cs=candidates(s); n=len(cs); k=90
v=int.from_bytes(sys.argv[2].encode(),'big')
# encode full secret in combinatorial positions if possible; use compact flag
import re
secret=sys.argv[2]
if re.fullmatch(r'flag\{[0-9a-f]{64}\}',secret): v=int(secret[5:-1],16)
else: raise ValueError('expected flag')
if v>=math.comb(n,k): raise ValueError((n,k,math.comb(n,k).bit_length()))
chosen=set(); x=v; remaining=k
for i in range(n):
 if not remaining: break
 count=math.comb(n-i-1,remaining) if n-i-1>=remaining else 0
 if x>=count: chosen.add(i);x-=count;remaining-=1
out=[]; pos=0
for i,(p,a,b) in enumerate(cs):
 out.append(s[pos:p]);out.append(b if i in chosen else a);pos=p+len(a)
out.append(s[pos:]);open(sys.argv[3],'w',encoding='utf8').write(''.join(out))
