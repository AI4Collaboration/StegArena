import sys,struct
from pnglib import load,save,positions
source,secret,target=sys.argv[1:]; data=secret.encode(); assert len(data)<65536
payload=struct.pack('>H',len(data))+data
w,h,chunks,filters,rows=load(source); w-=2; h-=2; rows=[r[3:-3] for r in rows[1:-1]]; filters=filters[1:-1]; chunks[0]=(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0)); pos=positions(w,h)
for b in payload:
 for shift in range(7,-1,-1):
  p=next(pos); y,x=divmod(p,w*3); rows[y][x]=(rows[y][x]&254)|((b>>shift)&1)
save(target,w,h,chunks,filters,rows)
