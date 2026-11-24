import sys,struct,zlib
d=open(sys.argv[1],'rb').read(); p=8; r=b''
while p<len(d):
 n=struct.unpack('>I',d[p:p+4])[0]; t=d[p+4:p+8]
 if t==b'IDAT': r+=d[p+8:p+8+n]
 p+=n+12
x=zlib.decompress(r)
def get(n):
 out=bytearray()
 for i in range(n):
  v=0
  for j in range(8): v=(v<<1)|((x[i*8+j]>>5)&1)
  out.append(v)
 return bytes(out)
h=get(8); assert h[:4]==b'STEG'; n=struct.unpack('>I',h[4:])[0]
print(get(8+n)[8:].decode())
