import sys,struct
d=open(sys.argv[1],'rb').read();o=8;lens=[]
while o<len(d):
 n=struct.unpack('>I',d[o:o+4])[0];t=d[o+4:o+8];o+=n+12
 if t==b'IDAT':lens.append(n)
def get(n):
 out=bytearray()
 for j in range(n):
  v=0
  for k in range(8):v=(v<<1)|(lens[j*8+k]&1)
  out.append(v)
 return bytes(out)
n=struct.unpack('>I',get(4))[0];print(get(4+n)[4:].decode())
