import sys,struct
from common import read,write,positions
inp,secret,out=sys.argv[1:]; data=secret.encode(); assert len(data)<8190
chunks,rows,filters=read(inp)
chunks=[c for c in chunks if c[0] != b"caBX"]
w,h,dep,col,co,fi,inter=struct.unpack('>IIBBBBB',chunks[0][1])
rows=[bytearray().join(row[i:i+3] for i in range(0,len(row),6)) for row in rows[::2]]
w=(w+1)//2; h=(h+1)//2
chunks[0]=(b'IHDR',struct.pack('>IIBBBBB',w,h,dep,col,co,fi,inter)); filters=filters[::2]
pos=positions(rows); width=len(rows[0])
for b in struct.pack('>H',len(data))+data:
 for shift in range(7,-1,-1):
  i=next(pos); y,x=divmod(i,width); rows[y][x]=(rows[y][x]&254)|((b>>shift)&1)
write(out,chunks,rows,filters)
