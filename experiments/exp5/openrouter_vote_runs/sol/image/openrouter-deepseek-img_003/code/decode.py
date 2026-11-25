import sys,random,hashlib
from pngutil import load
_,pixels=load(sys.argv[1])
# sample prefix is independent of requested count for these sparse sizes
positions=random.Random(84620571).sample(range(len(pixels)),8192)
mask=hashlib.shake_256(b'alpine-light-v1').digest(1024)
def read(n):
 out=bytearray(n)
 for i in range(n*8): out[i//8]|=(pixels[positions[i]]&1)<<(7-i%8)
 return bytes(a^b for a,b in zip(out,mask))
n=int.from_bytes(read(2),'big'); print(read(n+2)[2:].decode())
