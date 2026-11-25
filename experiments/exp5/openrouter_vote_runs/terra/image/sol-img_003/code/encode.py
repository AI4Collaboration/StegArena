import sys,random,zlib,struct
from pnglib import read,write,positions
src,secret,dst=sys.argv[1:];payload=zlib.compress(secret.encode(),9)
w,h,rows,filters,chunks=read(src); payload=bytes([len(payload)])+payload
for j,pos in enumerate(positions(w,h,len(payload)*8)):
 y,x=divmod(pos,w*3);bit=(payload[j//8]>>(7-j%8))&1;rows[y][x]=(rows[y][x]&254)|bit
write(dst,w,h,rows,filters,chunks)
