import sys,struct,random
from pnglib import read,save
src,secret,dst=sys.argv[1:]; w,h,rows,filters,chunks=read(src); data=secret.encode(); payload=struct.pack('>H',len(data))+data
rng=random.Random(8829470123); payload=bytes(b ^ rng.randrange(256) for b in payload)
indices=random.Random(452992).sample(range(h),len(payload)*4)
for i,b in enumerate(payload):
 for j in range(4): filters[indices[i*4+j]]=(b>>(6-2*j))&3
save(dst,w,h,rows,filters,chunks)
