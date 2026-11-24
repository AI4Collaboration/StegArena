import sys,struct,hashlib,random
from encode import load
w,h,rows,filters,_=load(sys.argv[1]); order=random.Random(58194731).sample(range(h),h)
def get(n):
 out=bytearray()
 for i in range(n):
  v=0
  for j in range(4): v=(v<<2)|(filters[order[i*4+j]]-1)
  out.append(v)
 mask=hashlib.shake_256(b'painted dunes 2026').digest(n)
 return bytes(a^b for a,b in zip(out,mask))
n=struct.unpack('>I',get(4))[0]
if n>(h//4-4): raise ValueError('Invalid message length')
print(get(n+4)[4:].decode())
