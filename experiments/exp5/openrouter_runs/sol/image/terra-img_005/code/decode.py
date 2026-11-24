import sys,random,hashlib
from pngutil import read
_,_,_,p,_=read(sys.argv[1]);pos=random.Random(942817).sample(range(len(p)),8192)
mask=hashlib.shake_256(b'desert breeze 29').digest(1024)
def get(j):
 v=0
 for i in pos[j*8:j*8+8]:v=v*2+(p[i]&1)
 return v^mask[j]
n=get(0)*256+get(1)
print(bytes(get(j) for j in range(2,n+2)).decode())
