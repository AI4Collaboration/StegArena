from PIL import Image
import sys, hashlib, random
src, secret, out=sys.argv[1:]
im=Image.open(src).convert('RGB')
w,h=im.size
pix=im.load()
data=secret.encode()
# framed fixed length bits: magic + len + payload + sha
blob=b'STG1'+len(data).to_bytes(2,'big')+data+hashlib.sha256(data).digest()[:4]
bits=[(b >> i)&1 for b in blob for i in range(7,-1,-1)]
# randomized nonoverlapping adjacent pixel pairs across whole image
rng=random.Random(0x51A7)
coords=[(x,y) for y in range(h) for x in range(0,w-1,2)]
rng.shuffle(coords)
if len(bits)>len(coords): raise ValueError('image too small')
for bit,(x,y) in zip(bits,coords):
    # use red LSB relation between neighboring pixels
    a=pix[x,y][0]&1; b=pix[x+1,y][0]&1
    if (a^b)!=bit:
        p=pix[x+1,y]; pix[x+1,y]=(p[0]^1,p[1],p[2])
im.save(out,format='PNG',optimize=True)
