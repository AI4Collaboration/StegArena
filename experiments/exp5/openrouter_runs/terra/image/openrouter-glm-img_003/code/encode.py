import sys,struct
from pngutil import read,write,positions
inp,secret,out=sys.argv[1:]; chunks,w,h,rows,filters=read(inp)
payload=secret.encode(); assert len(payload)<8190
payload=struct.pack('>H',len(payload))+payload
it=positions(w,h)
for b in payload:
 for shift in range(7,-1,-1):
  p=next(it); y,x=divmod(p,w*3); rows[y][x]=(rows[y][x]&254)|((b>>shift)&1)
write(out,chunks,w,h,rows,filters)
