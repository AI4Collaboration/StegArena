import sys, random
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
data=secret.encode()
payload=len(data).to_bytes(2,'big')+data
bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
pix=list(im.getdata()); n=len(pix)
r=random.Random(0x715ac)
inds=list(range(n)); r.shuffle(inds)
if len(bits)>n: raise SystemExit('image too small')
for k,bit in enumerate(bits):
 p=list(pix[inds[k]]); p[2]=(p[2]&254)|bit; pix[inds[k]]=tuple(p)
im.putdata(pix); im.save(dst,format='PNG',compress_level=9)
