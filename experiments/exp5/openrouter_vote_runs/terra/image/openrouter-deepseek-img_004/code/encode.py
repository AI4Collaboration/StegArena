import sys,struct
from pngcodec import read,write,positions
_,src,secret,dst=sys.argv
payload=secret.encode(); assert len(payload)<=510
bits=struct.pack('>H',len(payload))+payload
chunks,w,h,pix,filters=read(src)
nw,nh=w//2,h//2
pix=bytearray(sum(pix[((2*y+dy)*w+2*x+dx)*3+c] for dy in range(2) for dx in range(2))//4 for y in range(nh) for x in range(nw) for c in range(3))
w,h=nw,nh
chunks=[(t, struct.pack('>IIBBBBB',w,h,8,2,0,0,0) if t==b'IHDR' else v) for t,v in chunks]
filters=[0]*h
for i,pos in enumerate(positions(len(pix))[:len(bits)*8]):
 bit=(bits[i//8]>>(7-i%8))&1;pix[pos]=(pix[pos]&254)|bit
write(dst,chunks,w,h,pix,filters)
