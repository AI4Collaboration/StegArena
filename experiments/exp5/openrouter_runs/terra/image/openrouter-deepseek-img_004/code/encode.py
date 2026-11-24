import sys,struct
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; data=secret.encode(); assert len(data)<65536
payload=struct.pack('>H',len(data))+data
cs,rows,filters=read(src); width=len(rows[0])
for i,p in enumerate(positions(rows,len(payload)*8)):
 y,x=divmod(p,width); rows[y][x]=(rows[y][x]&254)|((payload[i//8]>>(7-i%8))&1)
write(dst,cs,rows,filters)
