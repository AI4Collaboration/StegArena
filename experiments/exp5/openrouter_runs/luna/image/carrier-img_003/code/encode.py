import sys, random
from PIL import Image

def main():
    src, secret, dst=sys.argv[1:4]
    im=Image.open(src).convert('RGB')
    pix=im.load(); w,h=im.size
    data=secret.encode()
    payload=len(data).to_bytes(4,'big')+data
    bits=[(b>>(7-i))&1 for b in payload for i in range(8)]
    # A fixed pseudorandom scattering minimizes visible and statistical impact.
    r=random.Random(0x5a17c0de)
    ids=r.sample(range(w*h),w*h)
    for idx,bit in zip(ids,bits):
        x,y=idx%w,idx//w
        R,G,B=pix[x,y]; pix[x,y]=(R,G,(B&254)|bit)
    im.save(dst,format='PNG', optimize=True)
if __name__=='__main__': main()
