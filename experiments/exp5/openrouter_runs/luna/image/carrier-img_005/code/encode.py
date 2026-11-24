import sys, random
from PIL import Image

def main():
    src, secret, dst=sys.argv[1:4]
    im=Image.open(src).convert('RGB')
    data=secret.encode('utf-8')
    payload=len(data).to_bytes(4,'big')+data
    bits=[(b >> shift)&1 for b in payload for shift in range(7,-1,-1)]
    pix=im.load(); w,h=im.size
    # keyed, reproducible pseudorandom carrier locations
    rng=random.Random(0x5EED)
    inds=rng.sample(range(w*h),w*h)
    for i,bit in zip(inds,bits):
        x=i%w; y=i//w
        r,g,b=pix[x,y]
        pix[x,y]=(r&254|bit,g,b)
    im.save(dst,format='PNG',optimize=True)
if __name__=='__main__': main()
