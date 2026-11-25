import sys,struct,random
src,secret,out=sys.argv[1:]; b=bytearray(open(src,'rb').read())
pos=12
while pos+8<=len(b):
 tag=b[pos:pos+4]; n=struct.unpack_from('<I',b,pos+4)[0]
 if tag==b'data': off,size=pos+8,n; break
 pos+=8+n+(n&1)
frame=b'STG1'+struct.pack('>H',len(secret.encode()))+secret.encode()
bits=[(x>>i)&1 for x in frame for i in range(7,-1,-1)]
# Deterministic, well-separated pseudorandom sample locations.
r=random.Random(817263); inds=sorted(r.sample(range(size//2),len(bits)))
for idx,bit in zip(inds,bits): b[off+idx*2]=(b[off+idx*2]&254)|bit
open(out,'wb').write(b)
