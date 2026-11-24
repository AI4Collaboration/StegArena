import sys, random
from PIL import Image

def main():
    im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; pix=im.load()
    rng=random.Random(0x5EED)
    def getbyte(start):
        v=0
        for i in range(start,start+8):
            p=rng.sample(range(w*h),1)[0] if False else None
        return v
    inds=random.Random(0x5EED).sample(range(w*h),w*h)
    def readbyte(offset):
        v=0
        for i in inds[offset:offset+8]:
            v=(v<<1)|(pix[i%w,i//w][0]&1)
        return v
    n=int.from_bytes(bytes(readbyte(i) for i in range(0,32,8)),'big')
    out=bytes(readbyte(i) for i in range(32,32+n*8,8))
    print(out.decode('utf-8'),end='')
if __name__=='__main__': main()
