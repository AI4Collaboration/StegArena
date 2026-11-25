# /// script
# dependencies = ["Pillow"]
# ///
import sys,random
from PIL import Image
src,secret,out=sys.argv[1:]
im=Image.open(src).convert('RGB'); pix=im.load(); w,h=im.size
bits=''.join(f'{x:08b}' for x in (len(secret.encode()).to_bytes(2,'big')+secret.encode()))
# Spread modifications across image to avoid a localized artifact.
N=w*h; rng=random.Random(492817); inds=rng.sample(range(N),len(bits))
for bit,idx in zip(bits,inds):
 x=idx%w;y=idx//w;r,g,b=pix[x,y];pix[x,y]=(r,g,(b&254)|int(bit))
im.save(out,format='PNG',optimize=True)
