import sys,struct
from pngutil import read,write,positions
inp,secret,out=sys.argv[1:]; data=secret.encode(); data=struct.pack('>H',len(data))+data
w,h,rows,chunks=read(inp); stride=w*3
for j,pos in enumerate(positions(w,h,len(data)*8)):
 bit=(data[j//8]>>(7-j%8))&1; y,x=divmod(pos,stride); rows[y][x]=(rows[y][x]&254)|bit
write(out,w,h,rows,chunks)
