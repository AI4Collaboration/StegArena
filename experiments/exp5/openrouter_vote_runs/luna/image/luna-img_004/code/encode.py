import sys
from PIL import Image
src, secret, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
pix=list(im.getdata()); data=secret.encode(); bits=[]
# frame length and payload, RGB LSB
for b in len(data).to_bytes(4,'big')+data:
 for k in range(7,-1,-1): bits.append((b>>k)&1)
if len(bits)>len(pix)*3: raise SystemExit('capacity')
out=[]; j=0
for p in pix:
 q=list(p)
 for c in range(3):
  if j<len(bits): q[c]=(q[c]&254)|bits[j]; j+=1
 out.append(tuple(q))
im.putdata(out); im.save(dst,format='PNG',compress_level=9)
