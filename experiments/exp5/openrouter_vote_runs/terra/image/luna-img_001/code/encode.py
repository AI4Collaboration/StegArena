import sys,struct,random
from common import load,save,positions
inp,secret,out=sys.argv[1:]; payload=secret.encode(); data=struct.pack('>H',len(payload))+payload
w,h,rows,filters,chunks=load(inp)
rng=random.Random(190275)
for row in rows:
 for i,x in enumerate(row):
  delta=rng.randrange(3)-1
  row[i]=max(0,min(255,x+delta))
for j,pos in enumerate(positions(w,h,len(data)*8)):
 y,x=divmod(pos,w*3); rows[y][x]=(rows[y][x]&254)|((data[j//8]>>(7-j%8))&1)
save(out,w,h,rows,filters,[(t,d) for t,d in chunks if t != b"caBX"])
