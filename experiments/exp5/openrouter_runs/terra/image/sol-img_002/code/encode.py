import sys,struct,hashlib
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:]; payload=secret.encode(); data=struct.pack('>I',len(payload))+payload; mask=hashlib.shake_256(b'watercolor fjord 2025').digest(len(data)); data=bytes(a^b for a,b in zip(data,mask))
w,h,rows,filters,chunks=read(src); it=positions(w,h)
noise=hashlib.shake_256(b"image restoration noise").digest(72)
for j, byte in enumerate(noise):
 for bit in range(8):
  y,x=divmod(j*8+bit,w*3); rows[y][x]=(rows[y][x]&254)|((byte>>(7-bit))&1)
for byte in data:
 for bit in range(7,-1,-1):
  n=next(it); y,x=divmod(n,w*3); rows[y][x]=(rows[y][x]&254)|((byte>>bit)&1)
write(dst,w,h,rows,filters,chunks)
