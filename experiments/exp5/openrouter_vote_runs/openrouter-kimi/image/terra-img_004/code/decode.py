import sys,struct,zlib
from encode import chunks
data=open(sys.argv[1],'rb').read(); idat=b''
for t,d in chunks(data):
 if t==b'IHDR': w,h,bd,ct,_,_,_=struct.unpack('>IIBBBBB',d)
 elif t==b'IDAT': idat+=d
raw=zlib.decompress(idat); bpp=3 if ct==2 else 4; stride=w*bpp
filters=[raw[y*(stride+1)] for y in range(h)]
n=int(''.join(str(x) for x in filters[:32]),2)
bits=filters[32:32+8*n]
b=bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(0,len(bits),8))
print(b.decode())
