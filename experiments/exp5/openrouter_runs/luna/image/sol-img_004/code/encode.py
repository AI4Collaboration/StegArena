import sys, random
from PIL import Image
src, secret, out=sys.argv[1:]
im=Image.open(src).convert('RGB')
# Spread payload over the complete image in a deterministic pseudorandom order.
rng=random.Random(0x51A7E)
idx=list(range(im.width*im.height*3)); rng.shuffle(idx)
payload=secret.encode()
bits=f'{len(payload):016b}'+''.join(f'{b:08b}' for b in payload)
p=im.load()
for k,b in zip(idx,bits):
    px, rem=divmod(k,3); x,y=px%im.width,px//im.width
    rgb=list(p[x,y]); rgb[rem]=(rgb[rem]&254)|int(b); p[x,y]=tuple(rgb)
im.save(out,format='PNG',optimize=True)
