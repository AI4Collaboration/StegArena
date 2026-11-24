import sys,struct,hashlib
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; payload=secret.encode(); assert len(payload)<8190
chunks,rows,filters=read(src)
# Remove the pre-existing plaintext in the source image's blue LSBs.
for i in range(71*8):
 y,x=divmod(i,len(rows[0])//3); x=x*3+2; bit=(hashlib.sha256(b'cover cleanup'+(i//256).to_bytes(4,'big')).digest()[(i//8)%32]>>(i%8))&1; rows[y][x]=(rows[y][x]&254)|bit
data=struct.pack('>H',len(payload))+bytes(b ^ hashlib.sha256(b'palette encoding v1'+(i//32).to_bytes(4,'big')).digest()[i%32] for i,b in enumerate(payload)); width=len(rows[0]); inds=positions(rows)
for j in range(len(data)*8):
 i=inds[j]; y,x=divmod(i,width); rows[y][x]=(rows[y][x]&254)|((data[j//8]>>(7-j%8))&1)
write(dst,chunks,rows,filters)
