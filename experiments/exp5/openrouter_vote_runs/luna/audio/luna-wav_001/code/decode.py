import sys,struct,random
b=open(sys.argv[1],'rb').read(); p=12
while p+8<=len(b):
 tag=b[p:p+4]; n=struct.unpack_from('<I',b,p+4)[0]
 if tag==b'data': off,size=p+8,n; break
 p+=8+n+(n&1)
r=random.Random(817263); inds=sorted(r.sample(range(size//2), (6+len('flag{b1556bddf29caacfc003ab2288e3775bdc9ff1df4d2a24b6ea0f7f6f0169aaad}'))*8))
def byte(i):
 v=0
 for x in inds[i*8:(i+1)*8]: v=(v<<1)|(b[off+x*2]&1)
 return v
head=bytes(byte(i) for i in range(6))
if head[:4]!=b'STG1': raise SystemExit('missing')
n=struct.unpack('>H',head[4:])[0]
print(bytes(byte(i) for i in range(6,6+n)).decode(),end='')
