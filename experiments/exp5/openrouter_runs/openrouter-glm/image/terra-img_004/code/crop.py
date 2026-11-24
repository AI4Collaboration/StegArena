import sys, zlib, struct
src,dst=sys.argv[1],sys.argv[2]
W,H=int(sys.argv[3]),int(sys.argv[4])

d=open(src,'rb').read()
i=8; idat=b''; ihdr=None
while i<len(d):
    ln,typ=struct.unpack('>I4s',d[i:i+8])
    data=d[i+8:i+8+ln]
    if typ==b'IHDR': ihdr=data
    elif typ==b'IDAT': idat+=data
    i+=12+ln
raw=zlib.decompress(idat)
w,h,bd,ct=struct.unpack('>IIBB',ihdr[:10])
stride=w*3

out=bytearray()
for y in range(H):
    out+=raw[y*stride:y*stride+W*3]+b'\x00'
newihdr=struct.pack('>IIBBBBB',W,H,8,2,0,0,0)
def chunk(t,data):
    return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
comp=zlib.compress(bytes(out),9)
o=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',newihdr)
for j in range(0,len(comp),65536): o+=chunk(b'IDAT',comp[j:j+65536])
o+=chunk(b'IEND',b'')
open(dst,'wb').write(o)
