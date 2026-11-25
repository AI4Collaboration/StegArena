import sys,zlib,random
from encode import chunks
raw=zlib.decompress(b''.join(d for t,d in chunks(open(sys.argv[1],'rb').read()) if t==b'IDAT'))
def get(n):
 ps=random.Random(4927813).sample(range(len(raw)),n*8);out=bytearray()
 for i in range(0,len(ps),8):
  v=0
  for p in ps[i:i+8]:v=v*2+(raw[p]&1)
  out.append(v)
 return out
n=int.from_bytes(get(2),'big');print(get(n+2)[2:].decode())
