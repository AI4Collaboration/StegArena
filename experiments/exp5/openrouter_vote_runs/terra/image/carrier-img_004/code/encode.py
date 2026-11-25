import sys,struct
from pngutil import read,write,positions
inp,secret,out=sys.argv[1:]; data=secret.encode(); assert len(data)<=510
payload=struct.pack('>H',len(data))+data
chunks,w,h,rows,filters=read(inp)
for i,pos in enumerate(positions(w,h)[:len(payload)*8]):
 bit=(payload[i//8]>>(7-i%8))&1; y,x=divmod(pos,w*3); rows[y][x]=(rows[y][x]&254)|bit
write(out,chunks,w,rows,filters)
