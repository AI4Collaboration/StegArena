import sys, random, hashlib
from PIL import Image

def main():
    inp, secret, out = sys.argv[1:4]
    im=Image.open(inp).convert('RGB')
    raw=secret.encode()
    # Payload encrypted to avoid recognizable text in the carrier.
    key=b'landscape-waterfall-v1'
    stream=hashlib.shake_256(key).digest(len(raw))
    cipher=bytes(a^b for a,b in zip(raw,stream))
    payload=len(raw).to_bytes(2,'big')+cipher+hashlib.sha256(raw).digest()[:4]
    bits=[(byte >> shift)&1 for byte in payload for shift in range(7,-1,-1)]
    pix=im.load(); w,h=im.size
    rng=random.Random(0x51A7E)
    positions=list(range(w*h*3)); rng.shuffle(positions)
    needed=len(bits)*5
    if needed>len(positions): raise ValueError('image too small')
    for i,bit in enumerate(bits):
        inds=positions[i*5:(i+1)*5]
        vals=[]
        for n in inds:
            p,c=divmod(n,3); x,y= p%w,p//w
            vals.append((pix[x,y][c]&1))
        if sum(vals)%2 != bit:
            n=inds[-1]; p,c=divmod(n,3); x,y=p%w,p//w
            rgb=list(pix[x,y]); rgb[c]^=1; pix[x,y]=tuple(rgb)
    im.save(out,format='PNG',optimize=True)
if __name__=='__main__': main()
