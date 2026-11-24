# /// script
# requires-python = ">=3.12"
# dependencies = ["pillow"]
# ///
import sys, random
from PIL import Image
src, msg, dst=sys.argv[1:]
im=Image.open(src).convert('RGB')
w,h=im.size
raw=msg.encode()
payload=len(raw).to_bytes(2,'big')+raw
bits=[(b>>i)&1 for b in payload for i in range(7,-1,-1)]
pix=im.load()
# Deterministic pseudo-random positions and color channels, spread over full image.
r=random.Random(712081)
coords=list(range(w*h)); r.shuffle(coords)
for idx, bit in zip(coords,bits):
 x,y=idx%w,idx//w
 c=(idx*1103515245+12345)%3; p=list(pix[x,y]); p[c]=(p[c]&254)|bit; pix[x,y]=tuple(p)
im.save(dst,format='PNG',optimize=True)
