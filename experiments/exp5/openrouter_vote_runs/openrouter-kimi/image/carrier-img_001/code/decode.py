import sys,struct,zlib,hashlib
p=open(sys.argv[1],'rb').read();o=8;c=b''
while o<len(p):
 n=struct.unpack('>I',p[o:o+4])[0];t=p[o+4:o+8];d=p[o+8:o+8+n]
 if t==b'IDAT':c+=d
 o+=n+12
r=zlib.decompress(c);stride=1672*3+1
rows=[y for y in range(941) if r[y*stride] in (3,4)];rows.sort(key=lambda y:hashlib.sha256(b'filter-v2'+str(y).encode()).digest())
def getbits(n):return [r[y*stride]-3 for y in rows[:n]]
n=int(''.join(map(str,getbits(32))),2);bits=getbits(32+n*8)
print(bytes(int(''.join(map(str,bits[i:i+8])),2) for i in range(32,len(bits),8)).decode())
