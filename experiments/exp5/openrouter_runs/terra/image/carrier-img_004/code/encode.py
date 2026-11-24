import sys,struct
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; data=secret.encode(); assert len(data)<65536
payload=struct.pack('>H',len(data))+data
w,h,chunks,rows,fs=read(src)
for i,p in enumerate(positions(w,h,len(payload)*8)):
 y,x=divmod(p,w*3); rows[y][x]=(rows[y][x]&254)|((payload[i//8]>>(7-i%8))&1)
write(dst,w,h,chunks,rows,fs)
