import sys,struct
from common import read,write,indexes
src,secret,dst=sys.argv[1:]; data=secret.encode(); assert len(data)<=510
w,h,rows,filters,chunks=read(src)
bits=bytes([len(data)>>8,len(data)&255])+data
for j,k in enumerate(indexes(w,h)[:len(bits)*8]):
 bit=(bits[j//8]>>(7-j%8))&1; y,x=divmod(k,w*3); rows[y][x]=(rows[y][x]&254)|bit
write(dst,w,h,rows,filters,chunks)
