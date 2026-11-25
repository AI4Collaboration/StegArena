import sys,hashlib
from encode import load,locations
_,pixels,_,_=load(sys.argv[1])
def extract(n):
    data=bytearray(n)
    for i,p in enumerate(locations(len(pixels),n*8)):
        data[i//8]|=(pixels[p]&1)<<(7-i%8)
    mask=hashlib.shake_256(b'landscape-v1').digest(n)
    return bytes(a^b for a,b in zip(data,mask))
n=int.from_bytes(extract(2),'big')
print(extract(n+2)[2:].decode())
