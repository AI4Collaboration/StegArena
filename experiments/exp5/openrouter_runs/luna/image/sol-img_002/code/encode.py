from PIL import Image
import sys, random
src, secret, out=sys.argv[1:]
im=Image.open(src).convert('RGB')
b=secret.encode()
data=len(b).to_bytes(2,'big')+b
bits=[(x>>i)&1 for x in data for i in range(7,-1,-1)]
pix=im.load(); w,h=im.size
rng=random.Random(718239)
inds=rng.sample(range(w*h),len(bits))
for idx,bit in zip(inds,bits):
 x=idx%w;y=idx//w
 r,g,c=pix[x,y]
 if (c&1)!=bit:
  c=c+1 if c<255 else c-1
  pix[x,y]=(r,g,c)
im.save(out,'PNG',compress_level=9)
