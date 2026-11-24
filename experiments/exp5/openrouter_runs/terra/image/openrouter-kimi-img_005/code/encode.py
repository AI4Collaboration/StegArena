import sys,hashlib,random
from common import read,write
src,secret,dst=sys.argv[1:]; p=secret.encode(); assert len(p)<256
p=bytes([len(p)])+p; mask=hashlib.shake_256(b'painting-texture-v2').digest(len(p)); p=bytes(a^b for a,b in zip(p,mask)); w,h,rows,filters,chunks=read(src); # Apply a minimal global color adjustment before embedding.
for row in rows:
 for j in range(0,len(row),3): row[j]=max(0,row[j]-1)
rng=random.Random(31415926); indexes=rng.sample(range(w*h*3),2048)
for i,k in enumerate(indexes[:len(p)*8]):
 y,x=divmod(k,w*3); rows[y][x]=(rows[y][x]&254)|((p[i//8]>>(7-i%8))&1)
write(dst,w,h,rows,filters,chunks)
