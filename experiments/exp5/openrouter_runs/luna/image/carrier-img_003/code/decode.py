import sys, random
from PIL import Image

def main():
    im=Image.open(sys.argv[1]).convert('RGB'); w,h=im.size; p=im.load()
    r=random.Random(0x5a17c0de)
    # Length is first 32 scattered bits, then read required payload.
    ids=r.sample(range(w*h),w*h)
    bits=[p[i%w,i//w][2]&1 for i in ids[:32]]
    n=int.from_bytes(bytes(sum(bits[j+k]<<(7-k) for k in range(8)) for j in range(0,32,8)),'big')
    if n>4096: raise ValueError('invalid payload')
    bits=[p[i%w,i//w][2]&1 for i in ids[:32+8*n]]
    raw=bytes(sum(bits[j+k]<<(7-k) for k in range(8)) for j in range(32,32+8*n,8))
    print(raw.decode())
if __name__=='__main__': main()
