import sys,struct
from common import read,write,positions
src,secret,dst=sys.argv[1:]; data=secret.encode(); assert len(data)<=1022
chunks,w,h,rows,filters=read(src); payload=struct.pack('>H',len(data))+data
for i,pos in enumerate(positions(w,h)[:len(payload)*8]):
 bit=(payload[i//8]>>(7-i%8))&1; y,x=divmod(pos,w*3); rows[y][x]=(rows[y][x]&254)|bit
write(dst,chunks,w,h,rows,filters)
