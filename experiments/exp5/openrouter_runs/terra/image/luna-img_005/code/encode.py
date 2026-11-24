import sys,random,struct
from pngutil import read,write
_,src,secret,dst=sys.argv
chunks,w,h,rows,filters=read(src)
chunks=[(t,d) for t,d in chunks if t not in (b'tEXt', b'zTXt', b'iTXt')]
b=secret.encode(); assert len(b)<=8190
payload=struct.pack('>H',len(b))+b
rng=random.Random(0x521e08d31)
positions=rng.sample(range(w*h*3),65536)[:len(payload)*8]
for i,p in enumerate(positions):
 y,x=divmod(p,w*3); bit=(payload[i//8]>>(7-i%8))&1;rows[y][x]=(rows[y][x]&254)|bit
write(dst,chunks,w,h,rows,filters)
