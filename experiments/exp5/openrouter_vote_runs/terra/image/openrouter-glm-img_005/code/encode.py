import sys,random,struct,hashlib
from pngutil import read,write
src,secret,dst=sys.argv[1:]; data=secret.encode(); payload=struct.pack('>H',len(data))+data;assert len(payload)<=1024
mask=hashlib.shake_256(b'pixel carrier v1').digest(len(payload));payload=bytes(a^b for a,b in zip(payload,mask))
chunks,rows,filters,raw=read(src); stride=len(rows[0]);rng=random.Random(729024);changed=set();j=0
for p in rng.sample(range(len(rows)*(stride//6)),len(rows)*(stride//6)):
 y,x=divmod(p,stride//6); x*=6
 if abs(rows[y][x]-rows[y][x+3])!=1:continue
 bit=(payload[j//8]>>(7-j%8))&1
 if (rows[y][x]&1)!=bit:rows[y][x],rows[y][x+3]=rows[y][x+3],rows[y][x];changed.add(y)
 j+=1
 if j==len(payload)*8:break
assert j==len(payload)*8
write(dst,chunks,rows,filters,raw,changed)
