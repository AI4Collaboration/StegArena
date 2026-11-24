import sys,hashlib,random
from pngutil import read,write,positions
src,secret,dst=sys.argv[1:];chunks,w,h,filters,pix=read(src)
rng=random.Random(77283)
for i in range(len(pix)):pix[i]=(pix[i]&254)|rng.randrange(2)
s=secret.encode(); payload=len(s).to_bytes(2,'big')+s
payload=bytes(a^b for a,b in zip(payload,hashlib.shake_256(b'dune-light-v2').digest(len(payload))))
bits=[(b>>k)&1 for b in payload for k in range(7,-1,-1)]
for pos,bit in zip(positions(len(pix)),bits):pix[pos]=(pix[pos]&254)|bit
write(dst,chunks,w,h,filters,pix)
