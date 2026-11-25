import sys,struct
from common import read,write,indexes
src,secret,dst=sys.argv[1:]; data=secret.encode(); assert len(data)<=510
w,h,rows,filters,chunks=read(src)
# Antialiased half-size rendition.
nw,nh=w//2,h//2
scaled=[]
for y in range(nh):
 a,b=rows[2*y],rows[2*y+1]
 scaled.append(bytearray((a[6*x+c]+a[6*x+3+c]+b[6*x+c]+b[6*x+3+c]+2)//4 for x in range(nw) for c in range(3)))
w,h,rows=nw,nh,scaled
filters=[1]*h
chunks[0]=(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))
bits=bytes([len(data)>>8,len(data)&255])+data
for j,k in enumerate(indexes(w,h)[:len(bits)*8]):
 bit=(bits[j//8]>>(7-j%8))&1; y,x=divmod(k,w*3); rows[y][x]=(rows[y][x]&254)|bit
write(dst,w,h,rows,filters,chunks)
