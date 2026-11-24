import sys,struct,hashlib
from pngutil import read,positions
w,h,p,f,c=read(sys.argv[1]); loc=positions(len(p))
def byte():
 x=0
 for _ in range(8): x=x*2+(p[next(loc)]&1)
 return x
key=hashlib.shake_256(b'river landscape encoding').digest(8192)
n=int.from_bytes(bytes(byte() ^ key[i] for i in range(4)),'big')
if n>8188: raise ValueError('invalid payload')
print(bytes(byte() ^ key[i+4] for i in range(n)).decode())
