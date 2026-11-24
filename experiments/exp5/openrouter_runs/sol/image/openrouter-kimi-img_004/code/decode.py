import sys,random
from pngio import load
_,rows,_,_=load(sys.argv[1]); width=len(rows[0]); rng=random.Random(9147823)
# sample length independence requires full permutation prefix
positions=rng.sample(range(len(rows)*width),8192)
def extract(ps):
 out=bytearray()
 for i in range(0,len(ps),8):
  v=0
  for p in ps[i:i+8]:
   y,x=divmod(p,width);v=(v<<1)|(rows[y][x]&1)
  out.append(v)
 return bytes(out)
n=int.from_bytes(extract(positions[:16]),'big')
print(extract(positions[16:16+8*n]).decode())
