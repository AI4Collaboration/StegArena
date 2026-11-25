import sys,struct
from pngutil import read,save,positions
src,secret,dst=sys.argv[1:]; b=secret.encode(); payload=struct.pack('>H',len(b))+b
w,h,rows,filters,chunks=read(src)
for j,i in enumerate(positions(w,h,len(payload)*8)):
 bit=(payload[j//8]>>(7-j%8))&1; y,x=divmod(i,w*3);rows[y][x]=(rows[y][x]&254)|bit
save(dst,w,h,rows,filters,chunks)
