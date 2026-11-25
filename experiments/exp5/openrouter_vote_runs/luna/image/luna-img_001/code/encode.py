import sys,struct,random
from PIL import Image
src,secret,dst=sys.argv[1:]
im=Image.open(src).convert('RGB'); pix=im.load(); w,h=im.size
raw=secret.encode(); bits=''.join(f'{x:08b}' for x in struct.pack('>I',len(raw))+raw)
# Spread payload over pixels using a secret-independent keyed permutation.
r=random.Random(726381); inds=list(range(w*h)); r.shuffle(inds)
if len(bits)>len(inds): raise SystemExit('payload too large')
for i,b in zip(inds,bits):
 x,y=i%w,i//w; a=list(pix[x,y]); a[2]=(a[2]&254)|int(b); pix[x,y]=tuple(a)
im.save(dst,format='PNG',compress_level=9)
