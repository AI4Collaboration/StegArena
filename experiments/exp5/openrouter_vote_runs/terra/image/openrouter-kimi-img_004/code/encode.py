import sys,struct,zlib
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; data=zlib.compress(secret.encode(),9); assert len(data)<65536
payload=len(data).to_bytes(2,'big')+data
w,h,rows,filters,chunks=read(src)
# Reduce to half-resolution with box averaging, a conventional image resize.
nw,nh=w//2,h//2
new=[]
for y in range(nh):
 a,b=rows[2*y],rows[2*y+1]; r=bytearray(nw*3)
 for x in range(nw):
  for c in range(3): r[3*x+c]=(a[6*x+c]+a[6*x+3+c]+b[6*x+c]+b[6*x+3+c]+2)//4
 new.append(r)
w,h,rows,filters=nw,nh,new,[1]*nh
chunks=[(t,struct.pack('>II',w,h)+d[8:] if t==b'IHDR' else d) for t,d in chunks]
for k,pos in enumerate(positions(w,h)[:len(payload)*8]):
 y,x=divmod(pos,w*3); bit=(payload[k//8]>>(7-k%8))&1
 rows[y][x]=(rows[y][x]&254)|bit
write(dst,w,h,rows,filters,chunks)
