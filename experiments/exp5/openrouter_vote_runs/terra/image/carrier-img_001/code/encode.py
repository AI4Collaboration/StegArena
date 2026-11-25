import sys,struct
from common import *
source,secret,dest=sys.argv[1:]; payload=secret.encode(); chunks,w,h,raw=read(source); stride=w*3
msg=struct.pack('>H',len(payload))+payload; bits=[(b>>i)&1 for b in msg for i in range(7,-1,-1)]; assert len(bits)<=h
filters=[raw[y*(stride+1)] for y in range(h)]
rows=random.Random(574932).sample(range(h),len(bits))
for y,bit in zip(rows,bits):
 if filters[y]%2!=bit:
  filters[y]=1 if bit else 4
pixels=transform(raw,w,h); write(dest,chunks,transform(pixels,w,h,True,filters))
