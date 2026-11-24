import sys, random, hashlib
from PIL import Image

def main():
    src, secret, out=sys.argv[1:4]
    im=Image.open(src).convert('RGB'); pix=im.load(); w,h=im.size
    payload=secret.encode()
    frame=len(payload).to_bytes(2,'big')+payload
    bits=[(b>>i)&1 for b in frame for i in range(7,-1,-1)]
    seed=int.from_bytes(hashlib.sha256(b'quiet-pixel-channel-v1').digest()[:8],'big')
    rng=random.Random(seed)
    coords=list(range(w*h)); rng.shuffle(coords)
    if len(bits)>len(coords): raise ValueError('too large')
    for i,b in zip(coords,bits):
        x,y=i%w,i//w
        r,g,bl=pix[x,y]
        pix[x,y]=(r,g,(bl&254)|b)
    im.save(out,format='PNG',compress_level=9)
if __name__=='__main__': main()
