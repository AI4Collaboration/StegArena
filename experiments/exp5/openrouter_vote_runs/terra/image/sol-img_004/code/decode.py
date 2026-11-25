import sys,struct,random
from pnglib import read
w,h,_,filters,_=read(sys.argv[1]); indices=random.Random(452992).sample(range(h),h); rng=random.Random(8829470123); k=0
def get(n):
 global k
 out=bytearray()
 for _ in range(n):
  b=0
  for j in range(4): b=(b<<2)|filters[indices[k]]; k+=1
  out.append(b ^ rng.randrange(256))
 return bytes(out)
n=struct.unpack('>H',get(2))[0]; assert n<200
print(get(n).decode())
