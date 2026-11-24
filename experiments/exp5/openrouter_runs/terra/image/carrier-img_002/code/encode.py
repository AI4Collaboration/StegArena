import sys,struct
from common import read,write,positions
src,secret,dst=sys.argv[1:]; payload=secret.encode(); data=struct.pack('>H',len(payload))+payload
w,h,rows,filters,chunks=read(src)
for i,p in enumerate(positions(w,h,len(data)*8)):
 y,x=divmod(p,w*3); bit=(data[i//8]>>(7-i%8))&1; rows[y][x]=(rows[y][x]&254)|bit
write(dst,w,h,rows,filters,chunks)
