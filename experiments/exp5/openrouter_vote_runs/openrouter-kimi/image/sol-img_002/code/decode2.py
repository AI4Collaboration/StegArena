import sys,struct,zlib
d=open(sys.argv[1],'rb').read();o=8;raw=b''
while o<len(d):
 n=struct.unpack('>I',d[o:o+4])[0];t=d[o+4:o+8];v=d[o+8:o+8+n];o+=n+12
 if t==b'IHDR':w,h=struct.unpack('>II',v[:8])
 elif t==b'IDAT':raw+=v
z=zlib.decompress(raw);stride=w*3;bits=[1 if z[y*(stride+1)]==1 else 0 for y in range(h)]
def get(n):
 out=bytearray()
 for j in range(n):
  v=0
  for k in range(8):v=(v<<1)|bits[j*8+k]
  out.append(v)
 return bytes(out)
n=struct.unpack('>I',get(4))[0];print(get(4+n)[4:].decode())
