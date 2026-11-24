import sys,struct
from common import read,write,positions
src,secret,dest=sys.argv[1:]; data=secret.encode(); payload=struct.pack('>I',len(data))+data
w,h,rows,filters,chunks=read(src)
for k,pos in enumerate(positions(w,h,len(payload)*8)):
 y,x=divmod(pos,w*3); bit=(payload[k//8]>>(7-k%8))&1; rows[y][x]=(rows[y][x]&254)|bit
write(dest,w,h,rows,filters,chunks)
