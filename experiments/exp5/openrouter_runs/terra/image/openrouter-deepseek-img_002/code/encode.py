import sys,struct
from common import read,write,positions
inp,secret,out=sys.argv[1:]; msg=secret.encode(); payload=struct.pack('>H',len(msg))+msg
chunks,rows,filters=read(inp); stride=len(rows[0])
for i,p in enumerate(positions(rows,len(payload)*8)):
 y,x=divmod(p,stride); bit=(payload[i//8]>>(7-i%8))&1; rows[y][x]=(rows[y][x]&254)|bit
write(out,chunks,rows,filters)
