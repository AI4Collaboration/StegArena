import sys,struct
from common import read,write,positions
src,secret,dst=sys.argv[1:]; data=secret.encode(); payload=struct.pack('>H',len(data))+data
chunks,rows,filters=read(src); chunks=[(t,d) for t,d in chunks if t in (b"IHDR",b"IDAT",b"IEND")]; stride=len(rows[0])
for j,pos in enumerate(positions(rows,len(payload)*8)):
 y,x=divmod(pos,stride); rows[y][x]=(rows[y][x]&254)|((payload[j//8]>>(7-j%8))&1)
write(dst,chunks,rows,filters)
